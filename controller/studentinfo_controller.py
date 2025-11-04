from controller.student_controller import StudentController
from tkinter import messagebox

class StudentInfoController(StudentController):
    def __init__(self, db, user_info):
        super().__init__(db)
        self.user_info = user_info  # Dữ liệu người dùng đang đăng nhập

    def add_student(self):
        messagebox.showwarning("Cảnh báo", "Bạn không có quyền thêm sinh viên mới.")

    def delete_student(self):
        messagebox.showwarning("Cảnh báo", "Bạn không có quyền xóa sinh viên.")

    def load_current_student(self):
        """Tải lại thông tin của chính sinh viên đang đăng nhập"""
        mssv = self.user_info.get("MSSV")
        if not mssv:
            messagebox.showerror("Lỗi", "Không xác định được sinh viên.")
            return

        student = self.model.get_student_by_mssv(mssv)
        if student:
            self.view.load_data([student])
            # Tự động đổ dữ liệu lên form
            self.view.on_select_from_data(student)
        else:
            messagebox.showerror("Lỗi", "Không tìm thấy dữ liệu sinh viên.")
