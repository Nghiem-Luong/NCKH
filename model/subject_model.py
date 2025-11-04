from db import Database

class SubjectModel:
    def __init__(self):
        self.db = Database()

    def get_all_subjects(self):
        query = "SELECT ID_MonHoc, TenMonHoc, LopTinChi FROM MonHoc"
        rows, columns = self.db.fetch_all(query)
        if not rows or not columns:
            return []
        columns = list(columns)
        subjects = [dict(zip(columns, row)) for row in rows]
        return subjects

    def add_subject(self, data):
        try:
            query = "INSERT INTO MonHoc (TenMonHoc, LopTinChi) VALUES (?, ?)"
            self.db.execute(query, (data["TenMonHoc"], data["LopTinChi"]))
        except Exception as e:
            print(f"Lỗi khi thêm môn học: {e}")

    def update_subject(self, subject_id, data):
        query = "UPDATE MonHoc SET TenMonHoc = ?, LopTinChi = ? WHERE ID_MonHoc = ?"
        self.db.execute(query, (data["TenMonHoc"], data["LopTinChi"], subject_id))

    def delete_subject(self, subject_id):
        query = "DELETE FROM MonHoc WHERE ID_MonHoc = ?"
        self.db.execute(query, (subject_id,))

    def get_subjects_by_giangvien_with_name(self, id_gv):
        query = """
        SELECT mh.ID_MonHoc, mh.TenMonHoc, mh.LopTinChi, gv.TenGiangVien
        FROM MonHoc mh
        JOIN MonHoc_GiangVien mhgv ON mh.ID_MonHoc = mhgv.ID_MonHoc
        JOIN GiangVien gv ON mhgv.ID_GiangVien = gv.ID_GiangVien
        WHERE gv.ID_GiangVien = ?
        """
        rows, columns = self.db.fetch_all(query, (id_gv,))
        print("DEBUG - rows:", rows)  # In ra kết quả trả về từ database
        print("DEBUG - columns:", columns)  # In ra tên cột
        if not rows or not columns:
            return []
        columns = list(columns)
        return [dict(zip(columns, row)) for row in rows]

    def assign_subject_to_giangvien(self, id_gv, id_monhoc):
        if self.is_subject_assigned_to_giangvien(id_gv, id_monhoc):
            print(f"Giảng viên {id_gv} đã được gán môn học {id_monhoc}.")
            return
        try:
            query = "INSERT INTO MonHoc_GiangVien (ID_GiangVien, ID_MonHoc) VALUES (?, ?)"
            self.db.execute(query, (id_gv, id_monhoc))
            print(f"Gán môn học {id_monhoc} cho giảng viên {id_gv} thành công.")
        except Exception as e:
            print(f"Lỗi khi gán môn học: {e}")

    def is_subject_assigned_to_giangvien(self, id_gv, id_monhoc):
        query = "SELECT 1 FROM MonHoc_GiangVien WHERE ID_GiangVien = ? AND ID_MonHoc = ?"
        rows, _ = self.db.fetch_all(query, (id_gv, id_monhoc))
        return bool(rows)

    def get_subjects_by_sinhvien(self, id_sv):
        query = """
        SELECT mh.ID_MonHoc, mh.TenMonHoc, mh.LopTinChi
        FROM MonHoc mh
        JOIN MonHoc_SinhVien mhsv ON mh.ID_MonHoc = mhsv.ID_MonHoc
        WHERE mhsv.ID_SinhVien = ?
        """
        rows, columns = self.db.fetch_all(query, (id_sv,))
        if not rows or not columns:
            return []
        columns = list(columns)
        return [dict(zip(columns, row)) for row in rows]

    def assign_subject_to_sinhvien(self, id_sv, id_monhoc):
        if self.is_subject_assigned_to_sinhvien(id_sv, id_monhoc):
            print(f"[DEBUG] Sinh viên {id_sv} đã có môn {id_monhoc}")
            return
        query = "INSERT INTO MonHoc_SinhVien (ID_SinhVien, ID_MonHoc) VALUES (?, ?)"
        ok = self.db.execute(query, (id_sv, id_monhoc))
        print(f"[DEBUG] Đăng ký SV {id_sv} vào MH {id_monhoc} -> {ok}")

    def is_subject_assigned_to_sinhvien(self, id_sv, id_monhoc):
        query = "SELECT 1 FROM MonHoc_SinhVien WHERE ID_SinhVien = ? AND ID_MonHoc = ?"
        rows, _ = self.db.fetch_all(query, (id_sv, id_monhoc))
        return bool(rows)

    def subject_exists(self, id_monhoc):
        query = "SELECT 1 FROM MonHoc WHERE ID_MonHoc = ?"
        rows, _ = self.db.fetch_all(query, (id_monhoc,))
        return bool(rows)

    def student_exists(self, id_sv):
        query = "SELECT 1 FROM SinhVien WHERE ID_SinhVien = ?"
        rows, _ = self.db.fetch_all(query, (id_sv,))
        return bool(rows)

    def get_all_students(self):
        query = "SELECT ID_SinhVien, TenSinhVien FROM SinhVien"
        rows, columns = self.db.fetch_all(query)
        if not rows or not columns:
            return []
        columns = list(columns)
        return [dict(zip(columns, row)) for row in rows]

    def get_students_by_subject(self, id_monhoc):
        query = """
        SELECT sv.MSSV, sv.TenSinhVien, lh.TenLop
        FROM SinhVien sv
        JOIN LopHoc lh ON sv.ID_Lop = lh.ID_Lop
        JOIN MonHoc_SinhVien mhsv ON sv.ID_SinhVien = mhsv.ID_SinhVien
        WHERE mhsv.ID_MonHoc = ?
        """
        rows, columns = self.db.fetch_all(query, (id_monhoc,))

        print("DEBUG rows:", rows)
        print("DEBUG columns:", columns)

        if not rows or not columns:
            return []
        columns = list(columns)
        return [dict(zip(columns, row)) for row in rows]

    def get_all_subjects_giangvien(self):
        query = """
            SELECT mh.ID_MonHoc, mh.TenMonHoc, mh.LopTinChi, gv.TenGiangVien
            FROM MonHoc mh
            LEFT JOIN MonHoc_GiangVien mhgv ON mh.ID_MonHoc = mhgv.ID_MonHoc
            LEFT JOIN GiangVien gv ON mhgv.ID_GiangVien = gv.ID_GiangVien
        """
        rows, columns = self.db.fetch_all(query)
        if not rows or not columns:
            return []
        columns = list(columns)
        subjects = [dict(zip(columns, row)) for row in rows]
        return subjects

