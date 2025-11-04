import tkinter as tk
from tkinter import ttk, messagebox

class LopHocView(tk.Frame):
    def __init__(self, master, controller=None, view_manager=None):
        super().__init__(master)
        self.controller = controller
        self.view_manager = view_manager
        self.entries = {}
        self.tree = None

        self._build_ui()

    def set_controller(self, controller):
        self.controller = controller
        self.clear_form()

    def _build_ui(self):
        # Form nhập thông tin lớp học
        form = tk.LabelFrame(self, text="Thông tin lớp học", padx=15, pady=15)
        form.pack(fill="x", padx=15, pady=(15, 5))

        labels = ["Tên lớp", "Chuyên ngành", "Hệ đào tạo", "Năm học", "Học kỳ"]
        keys = ["TenLop", "ChuyenNganh", "HeDaoTao", "NamHoc", "HocKi"]

        for i, (label, key) in enumerate(zip(labels, keys)):
            tk.Label(form, text=label + ":", font=("Segoe UI", 10)).grid(row=i, column=0, sticky="w", pady=6)
            entry = tk.Entry(form, width=35, font=("Segoe UI", 10))
            entry.grid(row=i, column=1, padx=8, pady=6, sticky="w")
            self.entries[key] = entry

        # Nút chức năng
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x", padx=15, pady=(5, 15))

        btn_opts = {"font": ("Segoe UI", 10), "width": 10, "padx": 5, "pady": 5}

        # Cẩn thận: controller có thể là None lúc khởi tạo, nên kiểm tra trước khi gán command
        if self.controller:
            tk.Button(btn_frame, text="Thêm", command=self.controller.add_class, **btn_opts).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Sửa", command=self.controller.update_class, **btn_opts).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Xoá", command=self.controller.delete_class, **btn_opts).pack(side="left", padx=5)
        else:
            # Nếu controller chưa có, tạo nút nhưng disable hoặc ko gán command
            tk.Button(btn_frame, text="Thêm", **btn_opts).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Sửa", **btn_opts).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Xoá", **btn_opts).pack(side="left", padx=5)

        tk.Button(btn_frame, text="Làm mới", command=self.clear_form, **btn_opts).pack(side="left", padx=5)

        # Bảng hiển thị dữ liệu lớp học
        columns = ("ID_Lop", *keys)
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="browse", height=12)
        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130, anchor="center")

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def get_form_data(self):
        return {k: entry.get().strip() for k, entry in self.entries.items()}

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        if self.tree:
            self.tree.selection_remove(self.tree.selection())

    def on_select(self, _event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        keys = ["TenLop", "ChuyenNganh", "HeDaoTao", "NamHoc", "HocKi"]
        for i, key in enumerate(keys):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, values[i + 1])

    def get_selected_class_id(self):
        selected = self.tree.selection()
        if not selected:
            return None
        return self.tree.item(selected[0], "values")[0]

    def display_classes(self, data):
        if not self.tree:
            return
        self.tree.delete(*self.tree.get_children())
        for row in data:
            self.tree.insert("", "end", values=(
                row["ID_Lop"], row["TenLop"], row["ChuyenNganh"],
                row["HeDaoTao"], row["NamHoc"], row["HocKi"]
            ))

    def show_message(self, msg, title="Thông báo"):
        messagebox.showinfo(title, msg)
