from db import Database
from model.student_model import StudentModel
class HomeController:
    def __init__(self, view_manager, db: Database, user_info: dict):
        self.view_manager = view_manager
        self.db = db
        self.user_info = user_info
        self.view = None
        self.model = StudentModel(db)

    def set_view(self, view):
        self.view = view

    def get_display_info(self):
        mssv = self.user_info.get("MSSV") or self.user_info.get("Username", "")
        tensv = self.user_info.get("TenSinhVien", "")

        if mssv and not tensv:
            tensv = self.model.get_student_info(mssv)[1]

        return mssv, tensv

    def handle_function(self, function_label):
        label = function_label.lower()

        # Lấy mssv từ user_info hoặc username
        mssv = self.user_info.get("MSSV") or self.user_info.get("Username", "")

        if label == "quản lý sinh viên":
            self.view_manager.show_student_management()
        elif label == "quản lý môn học":
            self.view_manager.show_subject_management()
        elif label == "quản lý lớp học":
            self.view_manager.show_class_management()
        elif label == "quản lý giảng viên":
            self.view_manager.show_giangvien_management()
        elif label == "thông tin sinh viên":
            self.view_manager.show_studentinfo_view(mssv)
        elif label == "đăng ký khuôn mặt":
            self.view_manager.show_register_face()
        elif label == "điểm danh":
            self.view_manager.show_attendance_face()
        elif label == "xem lịch sử điểm danh":
            self.view_manager.show_history_attendance_view(mssv)
        elif label == "thống kê":
            self.view_manager.show_attendance_report()
        else:
            self.view_manager.show_buoi_hoc_management()

    def logout(self):
        self.view_manager.show_login_view()
