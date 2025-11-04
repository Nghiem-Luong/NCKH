import pyodbc
from PIL import Image
from io import BytesIO

def main():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=LAPTOP-UQ14R35K\\SQLEXPRESS;"
        "DATABASE=NDKMTEST;"
        "UID=sa;"
        "PWD=123456;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    cursor = conn.cursor()

    while True:
        face_id = input("Nhập FaceID để kiểm tra ảnh: ")
        query = "SELECT FaceImage FROM FaceData WHERE FaceID = ?"
        cursor.execute(query, (face_id,))
        row = cursor.fetchone()

        if row and row.FaceImage:
            try:
                image_data = row.FaceImage
                image = Image.open(BytesIO(image_data))
                image.show()
            except Exception as e:
                print("Lỗi khi hiển thị ảnh:", e)
        else:
            print(f"Không tìm thấy ảnh với FaceID = {face_id}")

        cont = input("Bạn có muốn tiếp tục kiểm tra FaceID khác không? (y/n): ").strip().lower()
        if cont != 'y':
            print("Kết thúc chương trình kiểm tra.")
            break

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
