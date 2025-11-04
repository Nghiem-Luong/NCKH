class LichHocModel:
    def __init__(self, conn):
        self.conn = conn

    def get_all_buoi_hoc(self):
        query = """
        SELECT lh.ID_BuoiHoc, lh.Ngay, lh.GioBatDau, lh.GioKetThuc,
               mh.LopTinChi, mh.TenMonHoc, gv.TenGiangVien
        FROM LichHoc lh
        JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
        JOIN GiangVien gv ON lh.ID_GiangVien = gv.ID_GiangVien
        ORDER BY lh.Ngay, lh.GioBatDau
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print("[DB ERROR] get_all_buoi_hoc:", e)
            return []

    def get_all_monhoc(self):
        query = "SELECT ID_MonHoc, TenMonHoc, LopTinChi FROM MonHoc"
        cursor = self.conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    def get_all_giangvien(self):
        query = "SELECT ID_GiangVien, TenGiangVien FROM GiangVien"
        cursor = self.conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    def add_buoi_hoc(self, data):
        query = """
            INSERT INTO LichHoc (Ngay, GioBatDau, GioKetThuc, ID_MonHoc, ID_GiangVien)
            VALUES (?, ?, ?, ?, ?)
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(query, (
                data["Ngay"],
                data["GioBatDau"],
                data["GioKetThuc"],
                data["ID_MonHoc"],
                data["ID_GiangVien"]
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print("[DB ERROR] add_buoi_hoc:", e)
            return False

    def update_buoi_hoc(self, id_buoi, data):
        query = """
            UPDATE LichHoc
            SET Ngay=?, GioBatDau=?, GioKetThuc=?, ID_MonHoc=?, ID_GiangVien=?
            WHERE ID_BuoiHoc=?
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(query, (
                data["Ngay"],
                data["GioBatDau"],
                data["GioKetThuc"],
                data["ID_MonHoc"],
                data["ID_GiangVien"],
                id_buoi
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print("[DB ERROR] update_buoi_hoc:", e)
            return False

    def delete_buoi_hoc(self, id_buoi):
        query = "DELETE FROM LichHoc WHERE ID_BuoiHoc=?"
        cursor = self.conn.cursor()
        try:
            cursor.execute(query, (id_buoi,))
            self.conn.commit()
            return True
        except Exception as e:
            print("[DB ERROR] delete_buoi_hoc:", e)
            return False
