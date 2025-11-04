from db import Database

class StudentModel:
    def __init__(self, db: Database = None):
        # Nếu controller không truyền db, tự tạo mới
        if isinstance(db, Database):
            self.db = db
        else:
            self.db = Database()

    def get_student_info(self, mssv):
        """Lấy MSSV và Tên Sinh Viên từ bảng SinhVien theo MSSV"""
        query = "SELECT MSSV, TenSinhVien FROM SinhVien WHERE MSSV = ?"
        row, _ = self.db.fetch_one(query, (mssv,))
        print("DEBUG row:", row)
        if row and len(row) >= 2:
            return row[0], row[1]
        else:
            return None, None

    def get_student_info_difficult(self, mssv):
        query = "SELECT * FROM SinhVien WHERE MSSV = ?"
        row, cols = self.db.fetch_one(query, (mssv,))
        if row:
            return dict(zip(cols, row))
        return None

    def get_all_students(self):
        """Lấy tất cả sinh viên từ DB"""
        query = """
        SELECT s.ID_SinhVien, s.MSSV, s.TenSinhVien, s.ID_Lop,
               l.TenLop,
               s.CMND, s.GioiTinh, s.NgaySinh, s.Email, s.SDT, s.DiaChi, s.CoAnh
        FROM SinhVien s
        LEFT JOIN LopHoc l ON s.ID_Lop = l.ID_Lop
        """
        try:
            rows, _ = self.db.fetch_all(query)
            return [self.row_to_dict(row) for row in rows]
        except Exception as e:
            print(f"[ERROR] Lỗi khi lấy danh sách sinh viên: {e}")
            return []

    def add_student(self, data):
        """Thêm một sinh viên mới vào DB"""
        query = """
        INSERT INTO SinhVien (MSSV, TenSinhVien, ID_Lop, CMND, GioiTinh, NgaySinh, Email, SDT, DiaChi, CoAnh)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            data["MSSV"], data["TenSinhVien"], data["ID_Lop"],
            data["CMND"], data["GioiTinh"], data["NgaySinh"],
            data["Email"], data["SDT"], data["DiaChi"], data["CoAnh"]
        )
        try:
            self.db.execute(query, params)
        except Exception as e:
            print(f"[ERROR] Lỗi khi thêm sinh viên: {e}")

    def update_student(self, student_id, data):
        """Cập nhật thông tin sinh viên"""
        query = """
        UPDATE SinhVien
        SET MSSV=?, TenSinhVien=?, ID_Lop=?, CMND=?, GioiTinh=?, NgaySinh=?, Email=?, SDT=?, DiaChi=?, CoAnh=?
        WHERE ID_SinhVien=?
        """
        params = (
            data["MSSV"], data["TenSinhVien"], data["ID_Lop"],
            data["CMND"], data["GioiTinh"], data["NgaySinh"],
            data["Email"], data["SDT"], data["DiaChi"], data["CoAnh"], student_id
        )
        try:
            self.db.execute(query, params)
        except Exception as e:
            print(f"[ERROR] Lỗi khi cập nhật sinh viên: {e}")

    def delete_student(self, student_id):
        """Xoá một sinh viên khỏi DB"""
        query = "DELETE FROM SinhVien WHERE ID_SinhVien=?"
        try:
            self.db.execute(query, (student_id,))
        except Exception as e:
            print(f"[ERROR] Lỗi khi xóa sinh viên: {e}")

    def search_students(self, field, keyword):
        """Tìm kiếm sinh viên theo trường và từ khóa"""
        valid_fields = {"MSSV": "s.MSSV", "TenSinhVien": "s.TenSinhVien"}
        if field not in valid_fields:
            print(f"[WARN] Trường tìm kiếm không hợp lệ: {field}")
            return []
        col = valid_fields[field]
        query = f"""
        SELECT s.ID_SinhVien, s.MSSV, s.TenSinhVien, s.ID_Lop,
               l.TenLop,
               s.CMND, s.GioiTinh, s.NgaySinh, s.Email, s.SDT, s.DiaChi, s.CoAnh
        FROM SinhVien s
        LEFT JOIN LopHoc l ON s.ID_Lop = l.ID_Lop
        WHERE {col} LIKE ?
        """
        param = ('%' + keyword + '%',)
        try:
            rows, _ = self.db.fetch_all(query, param)
            return [self.row_to_dict(row) for row in rows]
        except Exception as e:
            print(f"[ERROR] Lỗi khi tìm kiếm sinh viên: {e}")
            return []

    def get_attendance_history(self, mssv):
        query = """
        SELECT DD.ThoiGian, LH.TenBuoiHoc, DD.TrangThai
        FROM DiemDanh DD
        JOIN LichHoc LH ON DD.ID_BuoiHoc = LH.ID_BuoiHoc
        WHERE DD.MSSV = ?
        ORDER BY DD.ThoiGian DESC
        """
        rows, cols = self.db.fetch_all(query, (mssv,))
        # chuyển đổi row thành dict hoặc list tùy view cần
        attendance_list = [dict(zip(cols, row)) for row in rows]
        return attendance_list

    def row_to_dict(self, row):
        """Chuyển dữ liệu từ tuple thành dictionary"""
        return {
            "ID_SinhVien": row[0],
            "MSSV": row[1],
            "TenSinhVien": row[2],
            "ID_Lop": row[3],
            "TenLop": row[4],
            "CMND": row[5],
            "GioiTinh": row[6],
            "NgaySinh": row[7],
            "Email": row[8],
            "SDT": row[9],
            "DiaChi": row[10],
            "CoAnh": row[11]
        }

    def get_student_by_mssv(self, mssv):
        """Lấy toàn bộ thông tin chi tiết của sinh viên theo MSSV"""
        query = """
        SELECT s.ID_SinhVien, s.MSSV, s.TenSinhVien, s.ID_Lop,
               l.TenLop,
               s.CMND, s.GioiTinh, s.NgaySinh, s.Email, s.SDT, s.DiaChi, s.CoAnh
        FROM SinhVien s
        LEFT JOIN LopHoc l ON s.ID_Lop = l.ID_Lop
        WHERE s.MSSV = ?
        """
        try:
            row, cols = self.db.fetch_one(query, (mssv,))
            if row:
                return dict(zip(cols, row))
            return None
        except Exception as e:
            print(f"[ERROR] Lỗi khi lấy thông tin sinh viên theo MSSV: {e}")
            return None
