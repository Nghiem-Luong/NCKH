import pyodbc
import traceback

class Database:
    def __init__(self):
        self.conn = None
        self.connect()

    def connect(self):
        conn_str = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=LAPTOP-UQ14R35K\\SQLEXPRESS;"  
            "DATABASE=NDKMTEST;"
            "UID=sa;"
            "PWD=123456;"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        )
        try:
            self.conn = pyodbc.connect(conn_str, autocommit=False)
            print("[INFO] Kết nối DB thành công")
            return self.conn
        except Exception as e:
            print("[DB ERROR] Kết nối thất bại:", e)
            traceback.print_exc()
            return None

    def fetch_all(self, query, params=()):
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            cols = [col[0] for col in cursor.description]
            cursor.close()
            return rows, cols
        except Exception as e:
            print(f"[DB ERROR] fetch_all: {e}")
            traceback.print_exc()
            return [], []

    def fetch_one(self, query, params=()):
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            cols = [col[0] for col in cursor.description]
            cursor.close()
            return row, cols
        except Exception as e:
            print(f"[DB ERROR] fetch_one: {e}")
            traceback.print_exc()
            return None, []

    def execute(self, query, params=()):
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"[DB ERROR] execute: {e}")
            traceback.print_exc()
            return False

    def execute_and_get_id(self, query, params=()):
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params)

            # Đổi sang result set tiếp theo (nếu có)
            if cursor.nextset():
                row = cursor.fetchone()
                new_id = row[0] if row else None
            else:
                new_id = None

            self.conn.commit()
            cursor.close()
            return int(new_id) if new_id is not None else None
        except Exception as e:
            print(f"[DB ERROR] execute_and_get_id: {e}")
            traceback.print_exc()
            return None

    def close(self):
        if self.conn:
            self.conn.close()
            print("[INFO] Đã đóng kết nối DB")
