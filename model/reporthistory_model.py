class ReportModel:
    def __init__(self, conn):
        self.conn = conn

    def get_attendance_history(self, mssv):
        query = """
        SELECT
            ID_Report,
            MSSV,
            TenSinhVien,
            TenGiangVien,
            TenMonHoc,
            LopTinChi,
            TrangThai,
            TenLop,
            ID_BuoiHoc,
            NgayBuoiHoc,
            NgayBaoCao
        FROM Report
        WHERE MSSV = ?
        ORDER BY NgayBuoiHoc DESC, NgayBaoCao DESC;
        """
        cursor = None
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, (mssv,))
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            # Chuyển mỗi hàng thành dict (tuỳ bạn có cần hay không)
            result = [dict(zip(columns, row)) for row in rows]
            return result
        except Exception as e:
            print(f"[DB ERROR] get_attendance_history: {e}")
            return []
        finally:
            if cursor:
                cursor.close()
