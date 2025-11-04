import tkinter as tk
from db import Database

from view.login_view import LoginView
from view.register_view import RegisterView
from view.home_view import HomeView
from view.student_view import StudentView
from view.subject_view import SubjectView
from view.class_view import LopHocView
from view.teacher_view import GiangVienView
from view.lichhoc_view import LichHocView
from view.attendancereport_view import AttendanceReportView
from view.StudentInfoView import StudentInfoView
from view.HistoryAttendance_View import HistoryAttendanceView

from model.attendance_model import AttendanceModel
from importSQL import import_faces_to_db

from controller.login_controller import LoginController
from controller.register_controller import RegisterController
from controller.home_controller import HomeController
from controller.student_controller import StudentController
from controller.subject_controller import SubjectController
from controller.class_controller import LopHocController
from controller.teacher_controller import GiangVienController
from controller.studentinfo_controller import StudentInfoController
from controller.lichhoc_controller import LichHocController
from controller.HistoryAttendance_controller import HistoryAttendanceController

class ViewManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.history_attendance_view = None
        self.db = Database()
        self.conn = self.db.conn
        self.class_controller = LopHocController(None)
        self.attendance_model = AttendanceModel(self.db)
        self.title("NDKM - Hệ thống điểm danh")
        self.geometry("1000x600")
        self.resizable(True, True)

        self.user_info = None  # Lưu thông tin user khi đăng nhập thành công

        # --- Tạo container chia layout ---
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(1, weight=1)

        # Khung bên trái chứa menu
        self.left_frame = tk.Frame(self.container, width=200, bg="#f0f0f0")
        self.left_frame.grid(row=0, column=0, sticky="ns")

        # Khung bên phải chứa view chính
        self.right_frame = tk.Frame(self.container, bg="#fff")
        self.right_frame.grid(row=0, column=1, sticky="nsew")
        self.right_frame.grid_rowconfigure(0, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        self.menu_buttons = []  # List lưu các nút menu

        # --- Khởi tạo các controller và view đăng nhập, đăng ký ---
        self.login_controller = LoginController(self)
        self.register_controller = RegisterController(self)

        self.login_view = LoginView(self.right_frame, self.login_controller, self)
        self.register_view = RegisterView(self.right_frame, self.register_controller, self)

        self.login_controller.set_view(self.login_view)
        self.register_controller.set_view(self.register_view)

        self.login_view.grid(row=0, column=0, sticky="nsew")
        self.register_view.grid(row=0, column=0, sticky="nsew")

        self.left_frame.grid_remove()  # Ẩn menu trái lúc đăng nhập

        # Các view và controller khác khởi tạo khi đăng nhập thành công
        self.home_view = None
        self.home_controller = None

        self.student_view = None
        self.student_controller = None

        self.subject_view = None
        self.subject_controller = None

        self.class_view = None
        self.class_controller = None

        self.teacher_view = None
        self.teacher_controller = None

        self.lichhoc_view = None
        self.lichhoc_controller = None

        self.registerface_view = None
        self.registerface_controller = None

        self.attendance_view = None
        self.attendance_controller = None

        # Hiển thị màn hình login lúc đầu
        self.show_login_view()

    def create_menu_buttons(self):
        """Tạo menu dựa trên role của user"""
        for widget in self.left_frame.winfo_children():
            widget.destroy()
        self.menu_buttons.clear()

        role = self.user_info.get("Role") if self.user_info else None

        buttons = [("Trang chủ", self.show_home_view_from_menu)]
        if role == "admin":
            buttons += [
                ("Quản lý sinh viên", self.show_student_management),
                ("Quản lý môn học", self.show_subject_management),
                ("Quản lý lớp học", self.show_class_management),
                ("Quản lý giảng viên", self.show_giangvien_management),
                ("Quản lý buổi học", self.show_buoi_hoc_management),
                ("Đăng ký khuôn mặt", self.show_register_face),
                ("Thống kê điểm danh", self.show_attendance_report),
                ("Điểm danh",self.show_attendance_face)
            ]
        elif role == "giangvien":
            buttons += [
                ("Quản lý môn học", self.show_subject_management),
                ("Quản lý lớp học", self.show_class_management),
                ("Thống kê điểm danh", self.show_attendance_report),
            ]
        elif role == "sinhvien":
            buttons += [
                ("Điểm danh khuôn mặt", self.show_attendance_face),
            ]

        buttons.append(("Đăng xuất", self.logout))

        for (text, cmd) in buttons:
            btn = tk.Button(self.left_frame, text=text, command=cmd)
            btn.pack(pady=10, fill="x")
            self.menu_buttons.append(btn)

    def clear_right_frame(self):
        """Ẩn tất cả widget trong khung bên phải"""
        for widget in self.right_frame.winfo_children():
            widget.grid_remove()

    # --- Các hàm hiển thị view ---
    def show_login_view(self):
        self.user_info = None
        self.left_frame.grid_remove()  # Ẩn menu trái
        self.clear_right_frame()
        self.login_view.grid()
        self.login_controller.set_view(self.login_view)

    def show_register_view(self):
        self.left_frame.grid_remove()
        self.clear_right_frame()
        self.register_view.grid()
        self.register_controller.set_view(self.register_view)

    def show_home_view(self, user_info):
        print("DEBUG user_info:", user_info)
        self.user_info = user_info
        self.left_frame.grid_remove()

        self.clear_right_frame()

        # Khởi tạo Home controller và view nếu chưa có
        if self.home_controller is None or self.home_view is None:
            self.home_controller = HomeController(self, self.db, user_info)  # <-- thêm self.db
            self.home_view = HomeView(self.right_frame, self.home_controller, user_info)
            self.home_controller.set_view(self.home_view)
            self.home_view.grid(row=0, column=0, sticky="nsew")

        self.home_view.grid()
        self.create_menu_buttons()

    def show_home_view_from_menu(self):
        if not self.user_info:
            print("[WARN] Chưa có thông tin user, không thể hiển thị trang chủ.")
            return
        # Nếu home_view bị destroy thì tạo lại
        if self.home_view is None or not str(self.home_view):
            print("[INFO] HomeView bị mất, tạo lại.")
            self.home_controller = HomeController(self, self.db, self.user_info)
            self.home_view = HomeView(self.right_frame, self.home_controller, self.user_info)
            self.home_controller.set_view(self.home_view)
        self.clear_right_frame()
        self.home_view.grid(row=0, column=0, sticky="nsew")
        self.create_menu_buttons()

    def show_student_view(self):
        if self.student_controller is None or self.student_view is None:
            self.student_controller = StudentController(self)
            self.student_view = StudentView(self.right_frame, self.student_controller, self.user_info)
            self.student_controller.set_view(self.student_view)
            self.student_view.grid(row=0, column=0, sticky="nsew")
        self.student_view.grid()

    def show_studentinfo_view(self, mssv: str):
        """Hiển thị trang Thông tin sinh viên (chỉ cho phép xem và sửa)."""
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()
        # 1️⃣ Đảm bảo controller lớp không bị None
        if not hasattr(self, "class_controller") or self.class_controller is None:
            from controller.class_controller import LopHocController
            self.class_controller = LopHocController(None)
        # 2️⃣ Khởi tạo controller thông tin sinh viên
        self.studentinfo_controller = StudentInfoController(self.db, {"MSSV": mssv})
        # 3️⃣ Tạo view thông tin sinh viên (kế thừa từ StudentView)
        self.studentinfo_view = StudentInfoView(
            self.right_frame,
            controller=self.studentinfo_controller,
            user_info={"MSSV": mssv},
            class_controller=self.class_controller
        )
        self.studentinfo_controller.set_view(self.studentinfo_view)
        # 4️⃣ Gọi controller nạp dữ liệu sinh viên hiện tại
        self.studentinfo_controller.load_current_student()
        # 5️⃣ Giới hạn hành động (ẩn nút Thêm/Xóa, chỉ cho phép sửa)
        if hasattr(self.studentinfo_view, "restrict_actions"):
            self.studentinfo_view.restrict_actions()
        # 6️⃣ Hiển thị giao diện
        self.studentinfo_view.grid(row=0, column=0, sticky="nsew")

    def show_history_attendance_view(self, mssv):
        """Hiển thị lịch sử điểm danh của sinh viên theo MSSV"""
        # Ẩn view cũ thay vì destroy để tránh lỗi
        for widget in self.right_frame.winfo_children():
            widget.grid_remove()
        # Khởi tạo view và controller
        from controller.HistoryAttendance_controller import HistoryAttendanceController
        from view.HistoryAttendance_View import HistoryAttendanceView
        self.history_attendance_view = HistoryAttendanceView(self.right_frame, mssv, self)
        self.history_attendance_controller = HistoryAttendanceController(
            self.db.conn,
            self.right_frame,
            self.history_attendance_view,
            mssv
        )
        self.history_attendance_view.grid(row=0, column=0, sticky="nsew")
        self.history_attendance_view.tkraise()

    def show_giangvien_view(self):
        if self.giangvien_controller is None or self.giangvien_view is None:
            self.giangvien_controller = GiangVienController(self)
            self.giangvien_view = GiangVienView(self.right_frame, self.giangvien_controller, self.user_info)
            self.giangvien_controller.set_view(self.giangvien_view)
            self.giangvien_view.grid(row=0, column=0, sticky="nsew")
        self.giangvien_view.grid()

    def show_student_management(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()
        # Khởi tạo class_view + controller nếu chưa có
        if self.class_controller is None or self.class_view is None:
            self.class_view = LopHocView(self.right_frame, None, self)  # sửa tham số nếu cần
            self.class_controller = LopHocController(self.class_view)
            self.class_view.set_controller(self.class_controller)
            self.class_view.grid(row=0, column=0, sticky="nsew")
            self.class_controller.load_classes()
        # Khởi tạo student_view + controller nếu chưa có
        if self.student_controller is None or self.student_view is None:
            self.student_controller = StudentController(self)
            self.student_view = StudentView(self.right_frame, self.student_controller, self.user_info,
                                            self.class_controller)
            self.student_controller.set_view(self.student_view)
            self.student_view.grid(row=0, column=0, sticky="nsew")
        else:
            # Nếu view đã tồn tại thì gọi load_students để làm mới dữ liệu
            self.student_controller.load_students()
        # Đảm bảo chỉ hiện student_view, ẩn class_view
        self.class_view.grid_remove()
        self.student_view.grid()  # đảm bảo gọi grid để view hiện ra
        self.student_view.tkraise()  # đẩy student_view lên trên cùng

    def show_subject_management(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()
        if self.subject_controller is None or self.subject_view is None:
            self.subject_controller = SubjectController(None)  # tạo controller, truyền None nếu view chưa có
            self.subject_view = SubjectView(self.right_frame, self.subject_controller, self)
            self.subject_controller.view = self.subject_view
            self.subject_view.grid(row=0, column=0, sticky="nsew")
            # Thay vì gọi load_subjects, gọi load_all (hoặc thêm load_subjects vào controller)
            if hasattr(self.subject_controller, 'load_subjects'):
                self.subject_controller.load_subjects()
            elif hasattr(self.subject_controller, 'load_all'):
                self.subject_controller.load_all()
            else:
                print("[WARN] SubjectController chưa có hàm load_subjects hoặc load_all")
        else:
            # Nếu view + controller đã tồn tại, bạn có thể làm mới dữ liệu tại đây
            if hasattr(self.subject_controller, 'load_subjects'):
                self.subject_controller.load_subjects()
            elif hasattr(self.subject_controller, 'load_all'):
                self.subject_controller.load_all()

        self.subject_view.grid()

    def show_class_management(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()
        if self.class_controller is None or self.class_view is None:
            # Khởi tạo controller trước, chưa có view
            self.class_controller = LopHocController(None)
            # Tạo view truyền controller vào
            self.class_view = LopHocView(self.right_frame, self.class_controller, self)
            # Gán view cho controller
            self.class_controller.view = self.class_view
            # Hiển thị view
            self.class_view.grid(row=0, column=0, sticky="nsew")
            # Tải dữ liệu lên view
            self.class_controller.load_classes()
        # Hiển thị view nếu đã có rồi
        self.class_view.grid()

    def show_giangvien_management(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()

        if self.teacher_controller is None or self.teacher_view is None:
            self.teacher_controller = GiangVienController(None)
            self.teacher_view = GiangVienView(self.right_frame, self.teacher_controller)
            self.teacher_controller.view = self.teacher_view
            self.teacher_view.grid(row=0, column=0, sticky="nsew")
            self.teacher_controller.load_giangviens()

        self.teacher_view.grid()

    def show_buoi_hoc_management(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()

        if self.lichhoc_controller is None or self.lichhoc_view is None:
            from controller.lichhoc_controller import LichHocController
            from view.lichhoc_view import LichHocView

            self.lichhoc_view = LichHocView(self.right_frame)
            self.lichhoc_controller = LichHocController(self.lichhoc_view, self.conn)  # <-- truyền conn
            self.lichhoc_view.set_controller(self.lichhoc_controller)
            self.lichhoc_view.grid(row=0, column=0, sticky="nsew")
            self.lichhoc_controller.load_initial_data()
            self.lichhoc_controller.refresh_buoi_hoc()

        self.lichhoc_view.grid()

    def show_register_face(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()

        if self.registerface_controller is None or self.registerface_view is None:
            from model.face_model import FaceRecognitionModel
            from controller.registerface_controller import RegisterFaceController
            from view.registerface_view import RegisterFaceView
            model = FaceRecognitionModel()
            def get_frame():
                ret, frame = self.registerface_view.cap.read()
                return frame if ret else None
            self.registerface_view = RegisterFaceView(self.right_frame, None)  # tạm truyền None
            self.registerface_controller = RegisterFaceController(model, get_frame)
            self.registerface_view.set_controller(self.registerface_controller)  # gán controller sau
            self.registerface_view.grid(row=0, column=0, sticky="nsew")

        self.registerface_view.grid()

    def show_attendance_face(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()

        if self.attendance_controller is None or self.attendance_view is None:
            from model.attendance_model import AttendanceModel
            from model.face_model import FaceRecognitionModel
            from controller.attendance_controller import AttendanceController

            self.attendance_model = AttendanceModel(self.db)
            self.face_model = FaceRecognitionModel()

            # ✅ Tạo controller và cho controller tự tạo view
            self.attendance_controller = AttendanceController(self.face_model, self.attendance_model, self.right_frame)

            # ✅ Lấy view từ controller
            self.attendance_view = self.attendance_controller.view
            self.attendance_view.grid(row=0, column=0, sticky="nsew")

        self.attendance_view.grid()
        self.attendance_view.tkraise()

    def show_attendance_report(self):
        self.clear_right_frame()
        self.left_frame.grid()
        self.create_menu_buttons()
        if not hasattr(self, 'attendancereport_view') or self.attendancereport_view is None:
            from controller.attendancereport_controller import AttendanceReportController
            from view.attendancereport_view import AttendanceReportView
            self.attendance_report_controller = AttendanceReportController(self.db)
            # 👉 Nạp dữ liệu từ DB
            self.attendance_report_controller.load_data_from_db()
            self.attendancereport_view = AttendanceReportView(self.right_frame, self.attendance_report_controller)
            self.attendance_report_controller.set_view(self.attendancereport_view)
            self.attendancereport_view.grid(row=0, column=0, sticky="nsew")
            # 👉 Sau khi có dữ liệu thì khởi tạo bộ lọc
            self.attendance_report_controller.load_initial_filters()
        self.attendancereport_view.grid()
        self.attendancereport_view.tkraise()

    def logout(self):
        """Xử lý đăng xuất, reset tất cả controller/view"""
        self.user_info = None
        self.left_frame.grid_remove()
        self.clear_right_frame()

        self.home_view = None
        self.home_controller = None

        self.student_view = None
        self.student_controller = None

        self.subject_view = None
        self.subject_controller = None

        self.class_view = None
        self.class_controller = None

        self.teacher_view = None
        self.teacher_controller = None

        self.lichhoc_view = None
        self.lichhoc_controller = None

        self.registerface_view = None
        self.registerface_controller = None

        self.attendance_view = None
        self.attendance_controller = None

        if hasattr(self, 'attendancereport_view'):
            self.attendancereport_view = None
            self.attendancereport_controller = None

        self.show_login_view()


if __name__ == "__main__":
    app = ViewManager()
    import_faces_to_db(app.db, faces_folder='faces')
    app.mainloop()
