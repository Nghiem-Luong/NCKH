import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from view.student_view import StudentView  # kế thừa view gốc quản lý sinh viên

class StudentInfoView(StudentView):
    def __init__(self, master, controller, user_info, class_controller):
        super().__init__(master, controller, user_info, class_controller)
        self.restrict_actions()

    def restrict_actions(self):
        """Khóa các nút thao tác, cho phép sửa trường nhập liệu"""

        # Ẩn hoặc khóa các nút không được phép
        for attr in ["add_button", "delete_button", "clear_button", "reload_button", "search_button"]:
            btn = getattr(self, attr, None)
            if btn:
                btn.config(state="disabled")

        # Khóa các trường tìm kiếm
        for attr in ["search_entry", "search_field"]:
            widget = getattr(self, attr, None)
            if widget:
                widget.config(state="disabled")

        # Cho phép chọn dòng trong Treeview
        if hasattr(self, "tree"):
            self.tree.config(selectmode="browse")
            self.tree.bind("<<TreeviewSelect>>", self.on_select)  # đảm bảo sự kiện còn hoạt động

        # Mở khóa tất cả các trường nhập liệu (Entry, Combobox, Checkbox)
        for label, widget in self.entries.items():
            if isinstance(widget, tuple):
                # widget là bộ 3 combobox ngày tháng năm
                for combo in widget:
                    combo.config(state="readonly")  # Combobox nên để readonly để người dùng chọn, không nhập text
            elif isinstance(widget, ttk.Combobox):
                widget.config(state="readonly")
            else:
                widget.config(state="normal")

        # Checkbox cho phép thay đổi
        self.coanh_check.config(state="normal")

    # ⚠️ Ghi đè lại các hành động không được phép
    def add_student(self):
        messagebox.showwarning("Cảnh báo", "Bạn không có quyền thêm sinh viên mới.")

    def delete_student(self):
        messagebox.showwarning("Cảnh báo", "Bạn không có quyền xóa sinh viên.")

    def clear_form(self):
        """Không xóa trắng form — chỉ khôi phục dữ liệu gốc của chính sinh viên"""
        if messagebox.askyesno("Xác nhận", "Khôi phục lại thông tin ban đầu của bạn?"):
            self.controller.load_current_student()

    def on_select_from_data(self, student_data):
        if not student_data:
            return

        for label, widget in self.entries.items():
            # Map label thành key trong dict student_data
            label_key_map = {
                "Tên SV": "TenSinhVien",
                "SĐT": "SDT",
                "Địa chỉ": "DiaChi",
                "Giới tính": "GioiTinh",
                "Lớp": "TenLop"
            }
            key = label_key_map.get(label, label)

            if label == "Lớp":
                class_name = student_data.get(key, "")
                if class_name in self.class_names:
                    widget.set(class_name)
                else:
                    widget.set("")
                widget.config(state="disabled")

            elif label == "Giới tính":
                gender = student_data.get(key, "")
                widget.set(gender)
                widget.config(state="disabled")

            elif label == "Ngày sinh (YYYY-MM-DD)":
                ngay_sinh = student_data.get("NgaySinh", "")
                if ngay_sinh:
                    ngay_sinh_str = str(ngay_sinh)
                    if "-" in ngay_sinh_str:
                        y, m, d = ngay_sinh_str.split("-")
                        year_combo, month_combo, day_combo = self.entries["Ngày sinh (YYYY-MM-DD)"]
                        year_combo.set(y)
                        month_combo.set(str(int(m)))
                        day_combo.set(str(int(d)))
                    year_combo.config(state="disabled")
                    month_combo.config(state="disabled")
                    day_combo.config(state="disabled")
                else:
                    year_combo, month_combo, day_combo = self.entries["Ngày sinh (YYYY-MM-DD)"]
                    year_combo.set("1980")
                    month_combo.set("1")
                    day_combo.set("1")
                    year_combo.config(state="disabled")
                    month_combo.config(state="disabled")
                    day_combo.config(state="disabled")

            else:
                val = student_data.get(key, "")
                if isinstance(widget, ttk.Combobox):
                    widget.set(val)
                    widget.config(state="disabled")
                else:
                    widget.config(state="normal")
                    widget.delete(0, tk.END)
                    widget.insert(0, val)
                    widget.config(state="disabled")

        self.coanh_var.set(1 if student_data.get("CoAnh") in (True, 'True', 1, '1') else 0)
        self.coanh_check.config(state="disabled")
