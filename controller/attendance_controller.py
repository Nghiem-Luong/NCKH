import datetime
from model.lichhoc_model import LichHocModel
from view.attendance_view import AttendanceView
from view.AttendanceDetailView import AttendanceDetailView
from face_recognition.liveness_detector import verify_liveness_dlib


class AttendanceController:
    def __init__(self, face_model, attendance_model, parent_frame):
        self.face_model = face_model
        self.attendance_model = attendance_model
        self.conn = attendance_model.conn
        self.current_session_id = None
        self.attendance_logged = set()
        self.parent_frame = parent_frame
        self.is_attendance_running = False

        self.lichhoc_model = LichHocModel(self.conn)

        print("[DEBUG] Initializing AttendanceController...")

        self.view = AttendanceView(parent_frame, self, face_model)
        try:
            print("[DEBUG] Creating detail_view...")
            self.detail_view = AttendanceDetailView(parent_frame, self)
            print("[DEBUG] detail_view created successfully.")
        except Exception as e:
            print("[ERROR] Failed to create detail_view:", e)
            self.detail_view = None

        # Nếu self.detail_view chưa được tạo, bỏ qua gọi grid để tránh lỗi
        if self.detail_view:
            self.detail_view.grid(row=0, column=0, sticky="nsew")

        self.view.grid(row=0, column=0, sticky="nsew")

        print("[DEBUG] Calling init_sessions() in AttendanceView...")
        self.view.init_sessions()

        print("[DEBUG] Showing AttendanceView...")
        self.show_attendance_face()


    def load_sessions(self):
        print("[DEBUG] Loading sessions from LichHocModel...")
        raw_sessions = self.lichhoc_model.get_all_buoi_hoc()
        sessions = []

        for row in raw_sessions:
            id_buoi, ngay, gio_bd, gio_kt, ten_lop, ten_mon, ten_gv = row

            if isinstance(ngay, str):
                ngay = datetime.datetime.strptime(ngay, "%Y-%m-%d").date()
            if isinstance(gio_bd, str):
                gio_bd = datetime.datetime.strptime(gio_bd, "%H:%M:%S").time()
            if isinstance(gio_kt, str):
                gio_kt = datetime.datetime.strptime(gio_kt, "%H:%M:%S").time()

            name = f"{ngay} - {ten_lop} - {ten_mon} - {gio_bd.strftime('%H:%M')}-{gio_kt.strftime('%H:%M')}"

            sessions.append({
                "id": id_buoi,
                "date": ngay,
                "start_time": gio_bd,
                "end_time": gio_kt,
                "class_name": ten_lop,
                "subject_name": ten_mon,
                "teacher_name": ten_gv,
                "name": name
            })

        print(f"[DEBUG] Sessions loaded ({len(sessions)}):")
        for s in sessions:
            print(f"   - {s['name']} (ID: {s['id']})")

        return sessions

    def mark_attendance(self, mssv, session_id):
        print(f"[DEBUG] mark_attendance called with MSSV={mssv}, session_id={session_id}")
        cursor = self.conn.cursor()

        cursor.execute("SELECT MSSV FROM SinhVien WHERE MSSV = ?", (mssv,))
        if not cursor.fetchone():
            print("[ERROR] MSSV không tồn tại:", mssv)
            return False, "MSSV không tồn tại."

        cursor.execute("SELECT Ngay, GioBatDau, GioKetThuc FROM LichHoc WHERE ID_BuoiHoc = ?", (session_id,))
        session_info = cursor.fetchone()
        if not session_info:
            print("[ERROR] Session ID không tồn tại:", session_id)
            return False, "Buổi học không tồn tại."

        ngay, gio_bd, gio_kt = session_info
        if isinstance(ngay, str):
            ngay = datetime.datetime.strptime(ngay, "%Y-%m-%d").date()
        if isinstance(gio_bd, str):
            gio_bd = datetime.datetime.strptime(gio_bd, "%H:%M:%S").time()
        if isinstance(gio_kt, str):
            gio_kt = datetime.datetime.strptime(gio_kt, "%H:%M:%S").time()

        now = datetime.datetime.now()
        session_start = datetime.datetime.combine(ngay, gio_bd)
        session_end = datetime.datetime.combine(ngay, gio_kt)

        if now > session_end:
            print("[WARNING] Buổi học đã kết thúc.")
            return False, "Buổi học đã kết thúc."
        if now < session_start - datetime.timedelta(minutes=5):
            print("[WARNING] Chưa đến giờ điểm danh.")
            return False, "Chưa đến giờ điểm danh."

        diff_minutes = (now - session_start).total_seconds() / 60
        status = "P" if diff_minutes <= 5 else "L"
        print(f"[DEBUG] Status = {status}, Time diff = {diff_minutes:.2f} phút")

        cursor.execute(
            "SELECT COUNT(*) FROM DiemDanh WHERE MSSV = ? AND ID_BuoiHoc = ?",
            (mssv, session_id)
        )
        if cursor.fetchone()[0] > 0:
            print("[INFO] Sinh viên đã điểm danh trước đó.")
            return False, "Sinh viên đã điểm danh trước đó."

        try:
            cursor.execute(
                "INSERT INTO DiemDanh (MSSV, ID_BuoiHoc, TrangThai, ThoiGian) VALUES (?, ?, ?, ?)",
                (mssv, session_id, status, now)
            )
            self.conn.commit()
            self.attendance_logged.add(mssv)
            print(f"[SUCCESS] Điểm danh MSSV={mssv} lúc {now.strftime('%H:%M:%S')}")
            return True, now
        except Exception as e:
            print("[DB ERROR] Ghi điểm danh thất bại:", e)
            return False, str(e)

    def run_liveness_and_recognition(self):
        print("[INFO] Bắt đầu xác thực người thật...")

        is_real = verify_liveness_dlib()
        if not is_real:
            print("[WARNING] Không phát hiện người thật. Dừng điểm danh.")
            self.view.show_message("Không xác thực được người thật. Vui lòng thử lại.")
            return

        print("[INFO] Người thật xác thực thành công. Đang nhận diện khuôn mặt...")

        mssv = self.face_model.identify_student()  # Gọi hàm nhận diện mặt trong face_model

        if not mssv:
            print("[WARNING] Không nhận diện được khuôn mặt.")
            self.view.show_message("Không nhận diện được khuôn mặt. Vui lòng thử lại.")
            return

        print(f"[INFO] Nhận diện thành công MSSV={mssv}. Tiến hành điểm danh...")

        if self.current_session_id is None:
            print("[ERROR] Chưa chọn buổi học.")
            self.view.show_message("Chưa chọn buổi học.")
            return

        success, result = self.mark_attendance_by_student_id(mssv, self.current_session_id)
        if success:
            self.view.load_attendance_list()
            self.view.show_message(f"✅ Điểm danh thành công lúc {result.strftime('%H:%M:%S')}")
        else:
            self.view.show_message(f"❌ Điểm danh thất bại: {result}")

    def mark_attendance_by_student_id(self, student_id, session_id):
        return self.mark_attendance(student_id, session_id)

    def get_attendance_detail_by_mssv(self, mssv, session_id):
        print(f"[DEBUG] get_attendance_detail_by_mssv | MSSV={mssv}, session_id={session_id}")
        cursor = self.conn.cursor()
        query = """
        SELECT sv.MSSV, sv.TenSinhVien, mh.TenMonHoc, gv.TenGiangVien
        FROM DiemDanh dd
        JOIN SinhVien sv ON dd.MSSV = sv.MSSV
        JOIN LichHoc lh ON dd.ID_BuoiHoc = lh.ID_BuoiHoc
        JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
        JOIN GiangVien gv ON lh.ID_GiangVien = gv.ID_GiangVien
        WHERE sv.MSSV = ? AND dd.ID_BuoiHoc = ?
        """
        cursor.execute(query, (mssv, session_id))
        result = cursor.fetchone()
        print(f"[DEBUG] Attendance detail fetched: {result}")
        return result

    def show_attendance_detail(self, detail_data):
        print("[DEBUG] Showing attendance detail...")
        self.detail_view.set_detail_data(detail_data)
        self.detail_view.tkraise()

    def show_attendance_face(self):
        print("[DEBUG] Showing attendance face view...")
        self.view.load_attendance_list()
        self.view.tkraise()

    def select_session(self, session_id):
        print(f"[DEBUG] Session selected: {session_id}")
        self.current_session_id = session_id
        self.attendance_logged.clear()
        self.view.load_attendance_list()

    def start_attendance(self):
        if self.current_session_id is None:
            print("[ERROR] Chưa chọn buổi học.")
            self.view.show_message("Vui lòng chọn buổi học trước khi bắt đầu điểm danh.")
            return

        if self.is_attendance_running:
            print("[INFO] Điểm danh đang chạy rồi.")
            self.view.show_message("Điểm danh đang chạy.")
            return

        print("[INFO] Bắt đầu điểm danh...")
        self.is_attendance_running = True
        self.view.update_start_stop_button(is_running=True)

        # Bắt đầu loop điểm danh (có thể chạy trong thread hoặc gọi lại đệ quy)
        self.attendance_loop()

    def attendance_loop(self):
        if not self.is_attendance_running:
            print("[INFO] Điểm danh đã bị dừng.")
            return

        # Thực hiện điểm danh
        self.run_liveness_and_recognition()

        # Sau một khoảng delay, tiếp tục vòng điểm danh
        # Giả sử delay 3s giữa mỗi lần nhận diện (có thể tùy chỉnh)
        self.view.after(3000, self.attendance_loop)

    def stop_attendance(self):
        if not self.is_attendance_running:
            print("[INFO] Điểm danh chưa chạy.")
            self.view.show_message("Điểm danh chưa bắt đầu.")
            return

        print("[INFO] Dừng điểm danh...")
        self.is_attendance_running = False
        self.view.update_start_stop_button(is_running=False)
        self.view.show_message("Đã dừng điểm danh. Bạn có thể chọn buổi học khác.")

    def select_session(self, session_id):
        print(f"[DEBUG] Session selected: {session_id}")
        self.current_session_id = session_id
        self.attendance_logged.clear()
        self.view.load_attendance_list()

        # Khi chọn buổi học mới thì dừng điểm danh nếu đang chạy
        if self.is_attendance_running:
            self.stop_attendance()

        # Cập nhật giao diện nút điểm danh (bật nút Start điểm danh)
        self.view.update_start_stop_button(is_running=False)
