import tkinter as tk
from tkinter import messagebox

class LoginView(tk.Frame):
    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager
        self.configure(padx=40, pady=40, bg="#f0f0f5")

        # Biến lưu thông tin nhập vào
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        # Gọi hàm tạo giao diện
        self._create_widgets()

    def _create_widgets(self):
        # Tiêu đề
        title = tk.Label(
            self,
            text="ĐĂNG NHẬP",
            font=("Segoe UI", 22, "bold"),
            fg="#333",
            bg="#f0f0f5"
        )
        title.pack(pady=(0, 30))

        # Khung chứa form
        form_frame = tk.Frame(self, bg="#f0f0f5")
        form_frame.pack(pady=10)

        # Ô nhập tên đăng nhập
        tk.Label(
            form_frame,
            text="Tên đăng nhập:",
            font=("Segoe UI", 12),
            bg="#f0f0f5"
        ).grid(row=0, column=0, sticky="w", pady=8, padx=(0, 10))

        # Lưu Entry vào self để reset sau này
        self.entry_username = tk.Entry(
            form_frame,
            textvariable=self.username_var,
            font=("Segoe UI", 12),
            width=30,
            relief="solid",
            bd=1
        )
        self.entry_username.grid(row=0, column=1, pady=8)
        self.entry_username.focus()

        # Ô nhập mật khẩu
        tk.Label(
            form_frame,
            text="Mật khẩu:",
            font=("Segoe UI", 12),
            bg="#f0f0f5"
        ).grid(row=1, column=0, sticky="w", pady=8, padx=(0, 10))

        self.entry_password = tk.Entry(
            form_frame,
            textvariable=self.password_var,
            font=("Segoe UI", 12),
            width=30,
            show="*",
            relief="solid",
            bd=1
        )
        self.entry_password.grid(row=1, column=1, pady=8)

        # Nút Đăng nhập
        login_button = tk.Button(
            self,
            text="Đăng nhập",
            font=("Segoe UI", 14, "bold"),
            width=25,
            bg="#1976d2",
            fg="white",
            activebackground="#1565c0",
            activeforeground="white",
            relief="raised",
            bd=2,
            cursor="hand2",
            command=self.controller.handle_login
        )
        login_button.pack(pady=25)

        # Link Đăng ký
        register_button = tk.Button(
            self,
            text="Chưa có tài khoản? Đăng ký",
            font=("Segoe UI", 11, "underline"),
            fg="#1976d2",
            bg="#f0f0f5",
            bd=0,
            cursor="hand2",
            command=self.view_manager.show_register_view
        )
        register_button.pack()

    def get_login_data(self):
        """Trả về thông tin đăng nhập người dùng đã nhập"""
        return self.username_var.get().strip(), self.password_var.get()

    def show_message(self, message):
        """Hiển thị thông báo"""
        messagebox.showinfo("Thông báo", message)

    def reset_view(self):
        """Xóa dữ liệu nhập và đặt lại focus"""
        self.entry_username.delete(0, tk.END)
        self.entry_password.delete(0, tk.END)
        self.username_var.set("")
        self.password_var.set("")
        self.entry_username.focus()
