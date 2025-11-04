import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

class RegisterView(tk.Frame):
    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager
        self.configure(padx=40, pady=40, bg="#f0f0f5")

        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(
            self,
            text="Đăng ký",
            font=("Segoe UI", 20, "bold"),
            fg="#333",
            bg="#f0f0f5"
        )
        title.pack(pady=(0, 25))

        form_frame = tk.Frame(self, bg="#f0f0f5")
        form_frame.pack()

        # Username
        tk.Label(form_frame, text="Tên đăng nhập:", font=("Segoe UI", 12), bg="#f0f0f5").grid(row=0, column=0, sticky="w", pady=8, padx=5)
        self.entry_username = tk.Entry(form_frame, font=("Segoe UI", 12), width=30, relief="solid", bd=1)
        self.entry_username.grid(row=0, column=1, pady=8, padx=5)

        # Password
        tk.Label(form_frame, text="Mật khẩu:", font=("Segoe UI", 12), bg="#f0f0f5").grid(row=1, column=0, sticky="w", pady=8, padx=5)
        self.entry_password = tk.Entry(form_frame, font=("Segoe UI", 12), show="*", width=30, relief="solid", bd=1)
        self.entry_password.grid(row=1, column=1, pady=8, padx=5)

        # Confirm Password
        tk.Label(form_frame, text="Xác nhận mật khẩu:", font=("Segoe UI", 12), bg="#f0f0f5").grid(row=2, column=0, sticky="w", pady=8, padx=5)
        self.entry_confirm = tk.Entry(form_frame, font=("Segoe UI", 12), show="*", width=30, relief="solid", bd=1)
        self.entry_confirm.grid(row=2, column=1, pady=8, padx=5)

        # Role Combobox
        tk.Label(form_frame, text="Vai trò:", font=("Segoe UI", 12), bg="#f0f0f5").grid(row=3, column=0, sticky="w", pady=8, padx=5)
        self.combo_role = ttk.Combobox(form_frame, values=["sinhvien", "giangvien", "admin"], state="readonly", font=("Segoe UI", 12), width=28)
        self.combo_role.current(0)
        self.combo_role.grid(row=3, column=1, pady=8, padx=5)

        # Buttons
        btn_frame = tk.Frame(self, bg="#f0f0f5")
        btn_frame.pack(pady=25)

        register_btn = tk.Button(
            btn_frame,
            text="Đăng ký",
            font=("Segoe UI", 14, "bold"),
            bg="#388e3c",
            fg="white",
            activebackground="#2e7d32",
            activeforeground="white",
            width=20,
            relief="raised",
            bd=2,
            cursor="hand2",
            command=self.controller.handle_register
        )
        register_btn.grid(row=0, column=0, padx=10)

        login_btn = tk.Button(
            btn_frame,
            text="Chuyển sang Đăng nhập",
            font=("Segoe UI", 12, "underline"),
            fg="#1976d2",
            bg="#f0f0f5",
            bd=0,
            cursor="hand2",
            command=self.view_manager.show_login_view
        )
        login_btn.grid(row=0, column=1, padx=10)

    def get_register_data(self):
        return (
            self.entry_username.get().strip(),
            self.entry_password.get().strip(),
            self.entry_confirm.get().strip(),
            self.combo_role.get().strip()
        )

    def show_message(self, msg, title="Thông báo"):
        messagebox.showinfo(title, msg)
