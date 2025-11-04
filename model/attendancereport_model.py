class AttendanceReportModel:
    def __init__(self, db):
        self.db = db

    # === Lấy dữ liệu điểm danh có thể lọc ===
    def get_filtered_attendance(self, id_lop=None, id_monhoc=None, trang_thai=None):
        query = """
        SELECT 
            sv.MSSV, 
            sv.TenSinhVien, 
            gv.TenGiangVien, 
            mh.TenMonHoc,
            COALESCE(dd.TrangThai, 'A') AS TrangThai,
            lh.ID_BuoiHoc,
            lh.Ngay
        FROM DiemDanh dd
        JOIN SinhVien sv ON dd.MSSV = sv.MSSV
        JOIN LichHoc lh ON dd.ID_BuoiHoc = lh.ID_BuoiHoc
        JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
        JOIN GiangVien gv ON lh.ID_GiangVien = gv.ID_GiangVien
        WHERE 1=1
        """
        params = []

        if id_lop:
            query += " AND sv.ID_Lop = ?"
            params.append(id_lop)

        if id_monhoc:
            query += " AND lh.ID_MonHoc = ?"
            params.append(id_monhoc)

        if trang_thai:
            query += " AND dd.TrangThai = ?"
            params.append(trang_thai)

        query += " ORDER BY sv.TenSinhVien"
        rows, _ = self.db.fetch_all(query, params)
        return rows

    def save_filtered_attendance(self, id_lop=None, id_monhoc=None, trang_thai=None):
        records = self.get_filtered_attendance(id_lop, id_monhoc, trang_thai)
        if not records:
            return 0

        insert_query = """
        INSERT INTO Report (
            MSSV, TenSinhVien, TenGiangVien, TenMonHoc, TrangThai,
            ID_BuoiHoc, NgayBuoiHoc
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        for r in records:
            # r = (MSSV, TenSinhVien, TenGiangVien, TenMonHoc, TrangThai, ID_BuoiHoc, NgayBuoiHoc)
            self.db.execute_query(insert_query, r)

        return len(records)

    def get_all_reports(self):
        query = """
        SELECT ID_Report, MSSV, TenSinhVien, TenGiangVien, TenMonHoc, TrangThai, NgayBaoCao
        FROM Report
        ORDER BY NgayBaoCao DESC
        """
        rows, _ = self.db.fetch_all(query)
        return rows

    # === Danh sách lớp học ===
    def get_all_lops(self):
        query = "SELECT ID_Lop, TenLop FROM LopHoc"
        rows, _ = self.db.fetch_all(query)
        return rows

    # === Danh sách môn học ===
    def get_all_monhocs(self):
        query = "SELECT ID_MonHoc, TenMonHoc FROM MonHoc"
        rows, _ = self.db.fetch_all(query)
        return rows

    # === Điểm danh theo buổi học ===
    def get_attendance_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT 
            sv.MSSV,
            sv.TenSinhVien,
            COALESCE(dd.TrangThai, 'A') AS TrangThai
        FROM SinhVien sv
        LEFT JOIN DiemDanh dd ON sv.MSSV = dd.MSSV AND dd.ID_BuoiHoc = ?
        ORDER BY sv.TenSinhVien
        """
        rows, _ = self.db.fetch_all(query, (id_buoihoc,))
        return rows

    # === Tổng hợp điểm danh theo buổi ===
    def get_attendance_summary_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT dd.TrangThai, COUNT(*) as SoLuong
        FROM DiemDanh dd
        WHERE dd.ID_BuoiHoc = ?
        GROUP BY dd.TrangThai
        """
        rows, _ = self.db.fetch_all(query, (id_buoihoc,))
        summary = {row[0]: row[1] for row in rows}
        return summary

    # === Điểm danh theo môn học ===
    def get_attendance_by_monhoc(self, id_monhoc):
        query = """
        SELECT 
            sv.MSSV,
            sv.TenSinhVien,
            COALESCE(dd.TrangThai, 'A') AS TrangThai, 
            lh.ID_BuoiHoc, 
            lh.Ngay
        FROM SinhVien sv
        LEFT JOIN DiemDanh dd ON sv.MSSV = dd.MSSV
        LEFT JOIN LichHoc lh ON dd.ID_BuoiHoc = lh.ID_BuoiHoc
        WHERE lh.ID_MonHoc = ?
        ORDER BY lh.Ngay, sv.TenSinhVien
        """
        rows, _ = self.db.fetch_all(query, (id_monhoc,))
        return rows

    # === Tổng hợp điểm danh theo lớp học ===
    def get_attendance_summary_by_lophoc(self, id_lop):
        query = """
        SELECT dd.TrangThai, COUNT(*) as SoLuong
        FROM DiemDanh dd
        JOIN SinhVien sv ON dd.MSSV = sv.MSSV
        WHERE sv.ID_Lop = ?
        GROUP BY dd.TrangThai
        """
        rows, _ = self.db.fetch_all(query, (id_lop,))
        summary = {row[0]: row[1] for row in rows}
        return summary

    # === Đếm số đi muộn, vắng, có mặt ===
    def get_late_count_by_buoihoc(self, id_buoihoc):
        query = "SELECT COUNT(*) FROM DiemDanh WHERE ID_BuoiHoc = ? AND TrangThai = 'L'"
        row, _ = self.db.fetch_one(query, (id_buoihoc,))
        return row[0] if row else 0

    def get_absent_count_by_buoihoc(self, id_buoihoc):
        query = "SELECT COUNT(*) FROM DiemDanh WHERE ID_BuoiHoc = ? AND TrangThai = 'A'"
        row, _ = self.db.fetch_one(query, (id_buoihoc,))
        return row[0] if row else 0

    def get_present_count_by_buoihoc(self, id_buoihoc):
        query = "SELECT COUNT(*) FROM DiemDanh WHERE ID_BuoiHoc = ? AND TrangThai = 'P'"
        row, _ = self.db.fetch_one(query, (id_buoihoc,))
        return row[0] if row else 0

    # === Danh sách buổi học ===
    def get_buoi_hoc_list(self):
        query = """
        SELECT 
            ID_BuoiHoc, 
            CONVERT(varchar, Ngay, 23) + ' ' + CAST(GioBatDau AS varchar) + '-' + CAST(GioKetThuc AS varchar)
            AS TenBuoiHoc
        FROM LichHoc
        ORDER BY Ngay DESC
        """
        rows, _ = self.db.fetch_all(query)
        return rows
