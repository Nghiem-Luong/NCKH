import tkinter as tk
from tkinter import messagebox

class HomeView(tk.Frame):
    def __init__(self, parent, controller, user_info):
        super().__init__(parent)
        self.controller = controller
        self.user_info = user_info
        self.configure(padx=30, pady=30, bg="#f9f9f9")

        self.create_widgets()

    def create_widgets(self):
        role = self.user_info.get("Role", "").lower()

        if role == "sinhvien":
            mssv, name = self.controller.get_display_info()
            if name and mssv:
                display_text = f"MSSV: {mssv} - Tên: {name}"
            elif name:
                display_text = f"{name}"
            elif mssv:
                display_text = f"MSSV: {mssv}"
            else:
                display_text = "Sinh viên"

        elif role == "admin":
            display_text = "Admin"
        elif role == "giangvien":
            display_text = "Giảng viên"
        else:
            display_text = "Khách"

        welcome_label = tk.Label(
            self,
            text=f"Chào mừng, {display_text}",
            font=("Segoe UI", 18, "bold"),
            bg="#f9f9f9",
            fg="#333"
        )
        welcome_label.pack(pady=(0, 25))

        role = self.user_info.get("Role", "").lower()

        button_frame = tk.Frame(self, bg="#f9f9f9")
        button_frame.pack(expand=True, fill='both')

        functions = self.get_functions_by_role(role)

        for i, label in enumerate(functions):
            btn = tk.Button(
                button_frame,
                text=label,
                width=28,
                height=2,
                font=("Segoe UI", 11),
                relief="raised",
                bd=2,
                bg="#4caf50",
                fg="white",
                activebackground="#45a049",
                activeforeground="white",
                cursor="hand2",
                command=lambda l=label: self.controller.handle_function(l)
            )
            btn.grid(row=i // 2, column=i % 2, padx=15, pady=15, sticky="ew")

        # Căn giữa các cột
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        logout_btn = tk.Button(
            self,
            text="Đăng xuất",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg="#d32f2f",
            activebackground="#b71c1c",
            cursor="hand2",
            relief="raised",
            bd=2,
            command=self.controller.logout
        )
        logout_btn.pack(pady=(30, 0), ipadx=10, ipady=6)

    def get_functions_by_role(self, role):
        if role == "admin":
            return [
                "Quản lý sinh viên",
                "Quản lý giảng viên",
                "Quản lý môn học",
                "Quản lý buổi học",
                "Thống kê",
                "Quản lý tài khoản",
                "Quản lý lớp học",
                "Đăng ký khuôn mặt",
                "Điểm danh",
            ]
        elif role == "giangvien":
            return [
                "Quản lý sinh viên",
                "Quản lý môn học",
                "Quản lý buổi học",
                "Thống kê",
                "Quản lý lớp học",
                "Quản lý buổi học",
            ]
        elif role == "sinhvien":
            return [
                "Điểm danh",
                "Xem lịch sử điểm danh",
                "Thông tin sinh viên",
            ]
        else:
            return []

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)
