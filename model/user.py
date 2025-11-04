from typing import Optional, Dict, Any
from db import Database

class UserModel:
    def __init__(self):
        self.db = Database()

    def find_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        try:
            row = self.db.fetch_one("""
                SELECT ID, Username, Password, Role, ID_SinhVien 
                FROM Users WHERE Username=?
            """, (username,))
            if row:
                return {
                    'ID': row[0],
                    'Username': row[1],
                    'Password': row[2],
                    'Role': row[3].lower(),
                    'ID_SinhVien': row[4]
                }
        except Exception as e:
            print(f"Error in find_by_username: {e}")
        return None

    def create_user(self, username: str, password: str, role: str, id_sinhvien: Optional[int] = None) -> bool:
        try:
            self.db.execute("""
                INSERT INTO Users (Username, Password, Role, ID_SinhVien) 
                VALUES (?, ?, ?, ?)
            """, (username, password, role, id_sinhvien))
            return True
        except Exception as e:
            print(f"Error in create_user: {e}")
            return False
