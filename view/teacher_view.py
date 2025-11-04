import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont

class GiangVienView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.default_font = tkFont.Font(family="Arial", size=11)
        self.create_widgets()

    def create_widgets(self):
        # Xóa widget cũ nếu có
        for widget in self.winfo_children():
            widget.destroy()

        # Form nhập liệu trong LabelFrame
        form = tk.LabelFrame(self, text="Thông tin Giảng Viên", padx=15, pady=15, font=self.default_font)
        form.pack(padx=10, pady=10, fill="x")

        form.columnconfigure(1, weight=1)

        tk.Label(form, text="Tên GV:", font=self.default_font).grid(row=0, column=0, sticky="w", pady=5, padx=5)
        self.entry_name = tk.Entry(form, font=self.default_font)
        self.entry_name.grid(row=0, column=1, sticky="ew", pady=5, padx=5)

        tk.Label(form, text="Email:", font=self.default_font).grid(row=1, column=0, sticky="w", pady=5, padx=5)
        self.entry_email = tk.Entry(form, font=self.default_font)
        self.entry_email.grid(row=1, column=1, sticky="ew", pady=5, padx=5)

        tk.Label(form, text="SĐT:", font=self.default_font).grid(row=2, column=0, sticky="w", pady=5, padx=5)
        self.entry_sdt = tk.Entry(form, font=self.default_font)
        self.entry_sdt.grid(row=2, column=1, sticky="ew", pady=5, padx=5)

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(padx=10, pady=(0,10), fill="x")

        btn_width = 12
        tk.Button(btn_frame, text="Thêm", font=self.default_font, width=btn_width, command=self.controller.add_giangvien).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Sửa", font=self.default_font, width=btn_width, command=self.controller.update_giangvien).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Xoá", font=self.default_font, width=btn_width, command=self.controller.delete_giangvien).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Làm mới form", font=self.default_font, width=btn_width+3, command=self.clear_form).pack(side="left", padx=5)

        # Treeview với scrollbar
        tree_frame = tk.Frame(self)
        tree_frame.pack(padx=10, pady=10, fill="both", expand=True)

        columns = ("ID", "Ten", "Email", "SDT")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        style = ttk.Style()
        style.configure("Treeview.Heading", font=self.default_font)
        style.configure("Treeview", font=self.default_font)

        # Đặt heading và căn chỉnh cột
        self.tree.heading("ID", text="ID")
        self.tree.heading("Ten", text="Tên GV")
        self.tree.heading("Email", text="Email")
        self.tree.heading("SDT", text="SĐT")

        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Ten", width=180)
        self.tree.column("Email", width=200)
        self.tree.column("SDT", width=120, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def display_giangviens(self, data):
        self.tree.delete(*self.tree.get_children())
        for gv in data:
            self.tree.insert("", "end", values=(gv["ID_GiangVien"], gv["TenGiangVien"], gv["Email"], gv["SDT"]))

    def get_form_data(self):
        return {
            "TenGiangVien": self.entry_name.get().strip(),
            "Email": self.entry_email.get().strip(),
            "SDT": self.entry_sdt.get().strip()
        }

    def get_selected_id(self):
        selected = self.tree.selection()
        if selected:
            return self.tree.item(selected[0])["values"][0]
        return None

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)

    def clear_form(self):
        self.entry_name.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.entry_sdt.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0])["values"]
            self.entry_name.delete(0, tk.END)
            self.entry_name.insert(0, values[1])
            self.entry_email.delete(0, tk.END)
            self.entry_email.insert(0, values[2])
            self.entry_sdt.delete(0, tk.END)
            self.entry_sdt.insert(0, values[3])
