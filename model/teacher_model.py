from db import Database

class GiangVienModel:
    def __init__(self):
        self.db = Database()

    def get_all_giangvien(self):
        rows, desc = self.db.fetch_all("SELECT * FROM GiangVien")
        return [
            {
                "ID_GiangVien": row.ID_GiangVien,
                "TenGiangVien": row.TenGiangVien,
                "Email": row.Email,
                "SDT": row.SDT
            } for row in rows
        ]

    def add_giangvien(self, data):
        query = "INSERT INTO GiangVien (TenGiangVien, Email, SDT) VALUES (?, ?, ?)"
        params = (data["TenGiangVien"], data["Email"], data["SDT"])
        self.db.execute(query, params)

    def update_giangvien(self, id_gv, data):
        query = """
            UPDATE GiangVien
            SET TenGiangVien = ?, Email = ?, SDT = ?
            WHERE ID_GiangVien = ?
        """
        params = (data["TenGiangVien"], data["Email"], data["SDT"], id_gv)
        self.db.execute(query, params)

    def delete_giangvien(self, id_gv):
        self.db.execute("DELETE FROM GiangVien WHERE ID_GiangVien = ?", (id_gv,))
