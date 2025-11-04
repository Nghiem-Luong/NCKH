from tkinter import messagebox
from model.student_model import StudentModel  # Đảm bảo đúng đường dẫn import
import db
class StudentController:
    def __init__(self, view_manager):
        self.view_manager = view_manager
        self.view = None
        self.model = StudentModel(db)

    def set_view(self, view):
        self.view = view
        self.load_students()

    def load_students(self):
        try:
            students = self.model.get_all_students()
            self.view.load_data(students)
        except Exception as e:
            self.view.show_message(f"Lỗi tải danh sách sinh viên: {e}", "Lỗi")

    def add_student(self):
        data = self.view.get_form_data()
        if not data.get("MSSV") or not data.get("TenSinhVien"):
            self.view.show_message("MSSV và Tên sinh viên không được để trống!", "Lỗi")
            return
        if data.get("ID_Lop") is None:
            self.view.show_message("Vui lòng chọn lớp học hợp lệ!", "Lỗi")
            return

        try:
            self.model.add_student(data)
            self.view.show_message("Thêm sinh viên thành công!")
            self.load_students()
            self.view.clear_form()
        except Exception as e:
            self.view.show_message(f"Lỗi khi thêm sinh viên: {e}", "Lỗi")

    def update_student(self):
        selected = self.view.tree.selection()
        if not selected:
            self.view.show_message("Vui lòng chọn sinh viên để sửa!", "Lỗi")
            return

        student_id = self.view.tree.item(selected[0])['values'][0]
        data = self.view.get_form_data()

        if data.get("ID_Lop") is None:
            self.view.show_message("Vui lòng chọn lớp học hợp lệ!", "Lỗi")
            return

        try:
            self.model.update_student(student_id, data)
            self.view.show_message("Cập nhật sinh viên thành công!")
            self.load_students()
            self.view.clear_form()
        except Exception as e:
            self.view.show_message(f"Lỗi khi cập nhật sinh viên: {e}", "Lỗi")

    def delete_student(self):
        selected = self.view.tree.selection()
        if not selected:
            self.view.show_message("Vui lòng chọn sinh viên để xóa!", "Lỗi")
            return

        student_id = self.view.tree.item(selected[0])['values'][0]
        confirm = messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa sinh viên này?")
        if not confirm:
            return

        try:
            self.model.delete_student(student_id)
            self.view.show_message("Xóa sinh viên thành công!")
            self.load_students()
            self.view.clear_form()
        except Exception as e:
            self.view.show_message(f"Lỗi khi xóa sinh viên: {e}", "Lỗi")

    def search_students(self):
        field = self.view.search_field.get()
        keyword = self.view.search_entry.get()
        if not keyword.strip():
            self.load_students()
            return

        try:
            students = self.model.search_students(field, keyword)
            self.view.load_data(students)
        except Exception as e:
            self.view.show_message(f"Lỗi khi tìm kiếm sinh viên: {e}", "Lỗi")
