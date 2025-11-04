import os
import numpy as np

def convert_embedding_to_string(embedding):
    """
    Chuyển numpy array embedding thành chuỗi số, cách nhau dấu phẩy,
    để lưu vào cột NVARCHAR(MAX).
    """
    return ','.join(map(str, embedding.tolist()))

def import_faces_to_db(db, faces_folder='faces', max_embeddings=5):
    """
    Duyệt từng MSSV trong folder, lấy ảnh và embedding,
    lưu vào bảng FaceData (MSSV, FaceImage, Embedding).
    Giới hạn tối đa max_embeddings bản ghi cho mỗi MSSV.
    """
    for mssv in os.listdir(faces_folder):
        mssv_path = os.path.join(faces_folder, mssv)
        if not os.path.isdir(mssv_path):
            continue

        print(f"Processing MSSV: {mssv}")

        embedding_path = os.path.join(mssv_path, 'embeddings.npy')
        if not os.path.exists(embedding_path):
            print(f"  No embeddings.npy for MSSV {mssv}, skip")
            continue

        embeddings = np.load(embedding_path)
        image_files = sorted([f for f in os.listdir(mssv_path) if f.lower().endswith(('.png','.jpg','.jpeg'))])

        if len(image_files) != len(embeddings):
            print(f"  Number of images and embeddings mismatch for MSSV {mssv}, skip")
            continue

        # Lấy số lượng embeddings hiện có trong DB của MSSV này
        query_count = "SELECT COUNT(*) FROM FaceData WHERE MSSV = ?"
        row, _ = db.fetch_one(query_count, (mssv,))
        current_count = row[0] if row else 0

        for i, image_file in enumerate(image_files):
            if current_count >= max_embeddings:
                print(f"  MSSV {mssv} đã có đủ {max_embeddings} embeddings, bỏ qua các ảnh còn lại.")
                break

            image_path = os.path.join(mssv_path, image_file)
            with open(image_path, 'rb') as f:
                image_data = f.read()  # bytes

            embedding_str = convert_embedding_to_string(embeddings[i])

            query = """
            INSERT INTO FaceData (MSSV, FaceImage, Embedding)
            VALUES (?, ?, ?)
            """

            success = db.execute(query, (mssv, image_data, embedding_str))
            if success:
                current_count += 1
                print(f"  Inserted {image_file} for MSSV {mssv} successfully.")
            else:
                print(f"  Failed to insert {image_file} for MSSV {mssv}.")

