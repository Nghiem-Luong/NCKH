import datetime
import numpy as np

class AttendanceModel:
    def __init__(self, db):
        self.db = db
        self.conn = db.conn

    def row_to_dict(self, cursor, row):
        return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}

    def get_sessions(self):
        query = """
            SELECT 
                lh.ID_BuoiHoc, 
                lh.Ngay, 
                lh.GioBatDau, 
                lh.GioKetThuc,
                l.TenLop,
                mh.TenMonHoc,
                gv.TenGiangVien
            FROM LichHoc lh
            JOIN LopHoc l ON lh.ID_Lop = l.ID_Lop
            JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
            JOIN GiangVien gv ON lh.ID_GiangVien = gv.ID_GiangVien
            ORDER BY lh.Ngay DESC, lh.GioBatDau
        """
        try:
            rows, cols = self.db.fetch_all(query)
            sessions = []
            for row in rows:
                row_dict = dict(zip(cols, row))
                sessions.append({
                    "id": row_dict["ID_BuoiHoc"],
                    "date": row_dict["Ngay"],
                    "start_time": row_dict["GioBatDau"],
                    "end_time": row_dict["GioKetThuc"],
                    "class_name": row_dict["TenLop"],
                    "subject_name": row_dict["TenMonHoc"],
                    "teacher_name": row_dict["TenGiangVien"],
                    "name": f"{row_dict['Ngay']} - {row_dict['TenLop']} - {row_dict['TenMonHoc']} - {row_dict['GioBatDau']}-{row_dict['GioKetThuc']}"
                })
            return sessions
        except Exception as e:
            print("[DB ERROR] get_sessions:", e)
            return []

    def get_attendance_by_session(self, session_id):
        query = """
            SELECT dd.ID, sv.MSSV, sv.TenSinhVien, dd.ThoiGian, dd.TrangThai
            FROM DiemDanh dd
            JOIN SinhVien sv ON dd.MSSV = sv.MSSV
            WHERE dd.ID_BuoiHoc = ?
            ORDER BY dd.ThoiGian
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, (session_id,))
            rows = cursor.fetchall()
            attendance = []
            for row in rows:
                row_dict = self.row_to_dict(cursor, row)
                attendance.append({
                    "attendance_id": row_dict["ID"],
                    "student_code": row_dict["MSSV"],
                    "student_name": row_dict["TenSinhVien"],
                    "time": row_dict["ThoiGian"],
                    "status": row_dict["TrangThai"]
                })
            cursor.close()
            return attendance
        except Exception as e:
            print("[DB ERROR] get_attendance_by_session:", e)
            return []

    def get_attendance_history(self, mssv):
        query = """
                SELECT dd.BuoiHocID, mh.TenMonHoc, dd.Ngay, dd.GioBatDau, dd.GioKetThuc,
                       dd.TrangThai, sv.MSSV, sv.TenSinhVien, mh.LopTinChi,
                       gv.TenGiangVien, lh.TenLop
                FROM DiemDanh dd
                JOIN SinhVien sv ON dd.MSSV = sv.MSSV
                JOIN MonHoc mh ON dd.MonHocID = mh.ID
                JOIN GiangVien gv ON mh.GiangVienID = gv.ID
                JOIN LopHoc lh ON mh.LopHocID = lh.ID
                WHERE dd.MSSV = ?
                ORDER BY dd.Ngay DESC, dd.GioBatDau DESC
                """
        cursor = self.conn.cursor()
        cursor.execute(query, (mssv,))
        return cursor.fetchall()

    def mark_attendance(self, mssv, session_id):
        cursor = self.conn.cursor()
        print(f"[DEBUG] Gọi mark_attendance với MSSV = {mssv}, session_id = {session_id}")

        # Kiểm tra MSSV tồn tại
        cursor.execute("SELECT MSSV FROM SinhVien WHERE MSSV = ?", (mssv,))
        result = cursor.fetchone()
        if result is None:
            print("[ERROR] MSSV không tồn tại trong bảng SinhVien")
            cursor.close()
            return False, "MSSV không tồn tại."

        # Kiểm tra session tồn tại
        cursor.execute("SELECT COUNT(*) FROM LichHoc WHERE ID_BuoiHoc = ?", (session_id,))
        count = cursor.fetchone()[0]
        if count == 0:
            print("[ERROR] session_id không tồn tại trong bảng LichHoc")
            cursor.close()
            return False, "Session ID không tồn tại."

        # Kiểm tra sinh viên đã điểm danh chưa
        cursor.execute(
            "SELECT COUNT(*) FROM DiemDanh WHERE MSSV = ? AND ID_BuoiHoc = ?",
            (mssv, session_id)
        )
        if cursor.fetchone()[0] > 0:
            print("[WARNING] Sinh viên đã được điểm danh trước đó.")
            cursor.close()
            return False, "Sinh viên đã điểm danh cho buổi học này."

        status = "Có mặt"  # hoặc "Đi trễ" tùy logic bạn xử lý

        try:
            cursor.execute(
                "INSERT INTO DiemDanh (MSSV, ID_BuoiHoc, TrangThai, ThoiGian) VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
                (mssv, session_id, status)
            )
            self.conn.commit()

            cursor.execute(
                "SELECT ThoiGian FROM DiemDanh WHERE MSSV = ? AND ID_BuoiHoc = ?",
                (mssv, session_id)
            )
            time = cursor.fetchone()[0]

            print(f"[SUCCESS] Điểm danh thành công lúc {time}")
            cursor.close()
            return True, time
        except Exception as e:
            print(f"[DB ERROR] Ghi điểm danh thất bại: {e}")
            cursor.close()
            return False, str(e)

    def get_session_detail(self, session_id):
        query = """
            SELECT 
                lh.ID_BuoiHoc,
                l.TenLop,
                mh.TenMonHoc,
                lh.Ngay,
                lh.GioBatDau,
                lh.GioKetThuc
            FROM LichHoc lh
            JOIN LopHoc l ON lh.ID_Lop = l.ID_Lop
            JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
            WHERE lh.ID_BuoiHoc = ?
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (session_id,))
        row = cursor.fetchone()
        if row:
            row_dict = self.row_to_dict(cursor, row)
            cursor.close()
            return {
                "id": row_dict["ID_BuoiHoc"],
                "class_name": row_dict["TenLop"],
                "subject_name": row_dict["TenMonHoc"],
                "date": row_dict["Ngay"],
                "start_time": row_dict["GioBatDau"],
                "end_time": row_dict["GioKetThuc"],
                "name": f"{row_dict['Ngay']} - {row_dict['TenLop']} - {row_dict['TenMonHoc']} - {row_dict['GioBatDau']}-{row_dict['GioKetThuc']}"
            }
        cursor.close()
        return None

    def get_student_id_by_mssv(self, mssv):
        cursor = self.conn.cursor()
        cursor.execute("SELECT ID_SinhVien FROM SinhVien WHERE MSSV = ?", (mssv,))
        result = cursor.fetchone()
        if result:
            row_dict = self.row_to_dict(cursor, result)
            cursor.close()
            return row_dict["ID_SinhVien"]
        cursor.close()
        return None

    def get_chi_tiet_diem_danh(self, mssv, session_id):
        cursor = self.conn.cursor()
        cursor.execute(""" 
            SELECT dd.ID, dd.ID_SinhVien, sv.MSSV, dd.ID_BuoiHoc, dd.ThoiGian, dd.TrangThai
            FROM DiemDanh dd
            JOIN SinhVien sv ON dd.ID_SinhVien = sv.ID_SinhVien
            WHERE sv.MSSV = ? AND dd.ID_BuoiHoc = ?
        """, (mssv, session_id))
        row = cursor.fetchone()
        if row:
            row_dict = self.row_to_dict(cursor, row)
            cursor.close()
            return {
                "attendance_id": row_dict["ID"],
                "student_id": row_dict["ID_SinhVien"],
                "mssv": row_dict["MSSV"],
                "session_id": row_dict["ID_BuoiHoc"],
                "time": row_dict["ThoiGian"],
                "status": row_dict["TrangThai"]
            }
        cursor.close()
        return None

    # 🔹 THÊM PHẦN NÀY —> LẤY EMBEDDING TỪ SQL SERVER CHO NHẬN DIỆN KHUÔN MẶT
    def get_all_face_embeddings(self):
        """
        Lấy tất cả embeddings của sinh viên từ bảng FaceData trong SQL Server.
        Trả về dạng dictionary: { 'MSSV1': np.array([...]), 'MSSV2': np.array([...]) }
        """
        query = "SELECT MSSV, Embedding FROM FaceData"
        try:
            rows, _ = self.db.fetch_all(query)
            face_data = {}

            for mssv, emb_str in rows:
                emb = np.array(list(map(float, emb_str.split(','))))
                if mssv not in face_data:
                    face_data[mssv] = []
                face_data[mssv].append(emb)

            # Gom các embeddings của cùng MSSV vào 1 numpy array
            face_data = {mssv: np.vstack(embs) for mssv, embs in face_data.items()}

            print(f"[INFO] Loaded {len(face_data)} sinh viên có dữ liệu khuôn mặt từ DB.")
            return face_data
        except Exception as e:
            print(f"[DB ERROR] get_all_face_embeddings: {e}")
            return {}
