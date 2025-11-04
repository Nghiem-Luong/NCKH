import tkinter as tk
from tkinter import ttk

class AttendanceDetailView(tk.Frame):
    def __init__(self, parent_frame, controller):
        super().__init__(parent_frame)
        self.controller = controller

        # Giao diện chi tiết điểm danh
        self.label = tk.Label(self, text="Chi tiết điểm danh", font=("Arial", 14))
        self.label.grid(row=0, column=0, padx=10, pady=10)

        # Thông tin chi tiết
        self.detail_frame = tk.Frame(self)
        self.detail_frame.grid(row=1, column=0, padx=10, pady=10)

        self.student_code_label = tk.Label(self.detail_frame, text="MSSV: ", width=20)
        self.student_code_label.grid(row=0, column=0, sticky="w")
        self.student_code_value = tk.Label(self.detail_frame, text="")
        self.student_code_value.grid(row=0, column=1, sticky="w")

        self.student_name_label = tk.Label(self.detail_frame, text="Tên Sinh Viên: ", width=20)
        self.student_name_label.grid(row=1, column=0, sticky="w")
        self.student_name_value = tk.Label(self.detail_frame, text="")
        self.student_name_value.grid(row=1, column=1, sticky="w")

        self.subject_label = tk.Label(self.detail_frame, text="Môn Học: ", width=20)
        self.subject_label.grid(row=2, column=0, sticky="w")
        self.subject_value = tk.Label(self.detail_frame, text="")
        self.subject_value.grid(row=2, column=1, sticky="w")

        self.teacher_label = tk.Label(self.detail_frame, text="Giảng Viên: ", width=20)
        self.teacher_label.grid(row=3, column=0, sticky="w")
        self.teacher_value = tk.Label(self.detail_frame, text="")
        self.teacher_value.grid(row=3, column=1, sticky="w")

        self.status_label = tk.Label(self.detail_frame, text="Trạng Thái: ", width=20)
        self.status_label.grid(row=4, column=0, sticky="w")
        self.status_value = tk.Label(self.detail_frame, text="")
        self.status_value.grid(row=4, column=1, sticky="w")

        # Button quay lại (back)
        self.back_button = ttk.Button(self, text="Quay lại", command=self.go_back)
        self.back_button.grid(row=2, column=0, padx=10, pady=20)

    def set_detail_data(self, detail_data):
        """
        Nhận dữ liệu chi tiết điểm danh và cập nhật giao diện
        """
        if detail_data:
            mssv, name, subject, teacher = detail_data
            self.student_code_value.config(text=mssv)
            self.student_name_value.config(text=name)
            self.subject_value.config(text=subject)
            self.teacher_value.config(text=teacher)
            self.status_value.config(text="Đã điểm danh")  # Giả sử trạng thái là đã điểm danh.
        else:
            # Nếu không có dữ liệu, hiển thị thông báo lỗi
            self.student_code_value.config(text="Không tìm thấy thông tin.")
            self.student_name_value.config(text="Không tìm thấy thông tin.")
            self.subject_value.config(text="Không tìm thấy thông tin.")
            self.teacher_value.config(text="Không tìm thấy thông tin.")
            self.status_value.config(text="Không tìm thấy thông tin.")

    def go_back(self):
        """Quay lại trang chính (AttendanceView)"""
        self.controller.show_attendance_face()
