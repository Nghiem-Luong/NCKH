import os
import numpy as np
import json
import pyodbc

def backup_faces_to_db(faces_dir, conn_str):
    try:
        # Kết nối tới database SQL Server thông qua chuỗi kết nối
        conn = pyodbc.connect(conn_str)
    except Exception as e:
        print("Lỗi kết nối DB:", e)
        return

    cursor = conn.cursor()

    # Hàm phụ để đọc file ảnh dưới dạng nhị phân (bytes)
    def read_image_bytes(path):
        try:
            with open(path, 'rb') as f:
                return f.read()
        except Exception as e:
            print(f"Lỗi đọc ảnh {path}: {e}")
            return None

    # Duyệt từng thư mục con trong thư mục faces_dir
    # Mỗi thư mục con ứng với một sinh viên, tên thư mục chính là MSSV
    for mssv_folder in os.listdir(faces_dir):
        mssv_path = os.path.join(faces_dir, mssv_folder)

        # Bỏ qua nếu không phải thư mục
        if not os.path.isdir(mssv_path):
            continue

        # Đường dẫn tới file embeddings.npy chứa vector khuôn mặt
        embedding_path = os.path.join(mssv_path, 'embeddings.npy')

        # Kiểm tra nếu file embedding không tồn tại thì bỏ qua sinh viên đó
        if not os.path.exists(embedding_path):
            print(f"Chưa có file embedding cho MSSV {mssv_folder}, bỏ qua")
            continue

        # Load mảng embedding từ file .npy
        try:
            embeddings = np.load(embedding_path)
        except Exception as e:
            print(f"Lỗi load embedding cho MSSV {mssv_folder}: {e}")
            continue

        # Lấy danh sách file ảnh trong thư mục MSSV
        images = [f for f in os.listdir(mssv_path) if f.endswith('.jpg') or f.endswith('.png')]
        # Sắp xếp ảnh theo tên file (giả định tên file là số thứ tự)
        images.sort(key=lambda x: int(os.path.splitext(x)[0]))

        # Kiểm tra số lượng ảnh và số vector embedding có bằng nhau không
        if len(images) != embeddings.shape[0]:
            print(f"Số ảnh và embedding không khớp cho MSSV {mssv_folder}")
            continue

        # Lặp qua từng ảnh và embedding tương ứng
        for idx, image_file in enumerate(images):
            image_path = os.path.join(mssv_path, image_file)

            # Đọc ảnh dưới dạng bytes để lưu vào DB
            image_bytes = read_image_bytes(image_path)
            if image_bytes is None:
                # Nếu lỗi đọc ảnh, bỏ qua ảnh đó
                continue

            # Lấy vector embedding tương ứng, chuyển thành list Python để dễ serialize
            embedding_vector = embeddings[idx].tolist()

            # Chuyển vector embedding thành chuỗi JSON để lưu vào DB
            embedding_str = json.dumps(embedding_vector)

            # Thực hiện câu lệnh INSERT dữ liệu vào bảng FaceData
            try:
                cursor.execute('''
                    INSERT INTO FaceData (MSSV, FaceImage, Embedding)
                    VALUES (?, ?, ?)
                ''', (mssv_folder, image_bytes, embedding_str))
            except Exception as e:
                print(f"Lỗi insert MSSV {mssv_folder} ảnh {image_file}: {e}")
                continue

    # Commit tất cả thay đổi sau khi đã chèn xong dữ liệu
    conn.commit()

    # Đóng kết nối database
    conn.close()

    print("Backup hoàn tất!")

if __name__ == '__main__':
    # Đường dẫn thư mục chứa folder MSSV với ảnh và embedding
    faces_directory = r'D:\Hoc\PythonProjects\NDKM1\faces'

    # Chuỗi kết nối SQL Server (bạn có thể thay đổi cho phù hợp)
    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=LAPTOP-UQ14R35K\\SQLEXPRESS;"  
        "DATABASE=NDKMTEST;"
        "UID=sa;"
        "PWD=123456;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )

    # Gọi hàm backup dữ liệu khuôn mặt vào DB
    backup_faces_to_db(faces_directory, connection_string)
