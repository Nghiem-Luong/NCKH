import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont

class StudentView(tk.Frame):
    def __init__(self, master, controller, user_info, class_controller):
        super().__init__(master)
        self.controller = controller
        self.user_info = user_info
        self.class_controller = class_controller

        self.default_font = tkFont.Font(family="Arial", size=11)

        self.class_list = self.class_controller.get_all_classes()
        self.class_map = {item["TenLop"]: int(item["ID_Lop"]) for item in self.class_list}
        self.class_names = list(self.class_map.keys())

        self.create_widgets()

    def create_widgets(self):
        form = tk.LabelFrame(self, text="Thông tin sinh viên", padx=15, pady=15, font=self.default_font, bg="white")
        form.pack(fill="x", padx=10, pady=10)

        labels = ["MSSV", "Tên SV", "Lớp", "CMND", "Giới tính", "Ngày sinh (YYYY-MM-DD)", "Email", "SĐT", "Địa chỉ"]
        self.entries = {}

        for idx, label in enumerate(labels):
            row = idx // 2
            col = (idx % 2) * 2

            tk.Label(form, text=label, font=self.default_font, bg="white").grid(row=row, column=col, sticky="w", padx=10, pady=6)

            if label == "Lớp":
                combo = ttk.Combobox(form, values=self.class_names, state="readonly", width=30, font=self.default_font)
                combo.grid(row=row, column=col+1, padx=10, pady=6)
                self.entries[label] = combo
            elif label == "Giới tính":
                gender_combo = ttk.Combobox(form, values=["Nam", "Nữ", "Khác"], state="readonly", width=30, font=self.default_font)
                gender_combo.grid(row=row, column=col+1, padx=10, pady=6)
                self.entries[label] = gender_combo
            elif label == "Ngày sinh (YYYY-MM-DD)":
                frame_date = tk.Frame(form, bg="white")
                frame_date.grid(row=row, column=col+1, padx=10, pady=6)

                days = [str(d) for d in range(1, 32)]
                self.day_combo = ttk.Combobox(frame_date, values=days, width=4, state="readonly", font=self.default_font)
                self.day_combo.pack(side="left")
                self.day_combo.set(days[0])
                tk.Label(frame_date, text="/", font=self.default_font, bg="white").pack(side="left")

                months = [str(m) for m in range(1, 13)]
                self.month_combo = ttk.Combobox(frame_date, values=months, width=4, state="readonly", font=self.default_font)
                self.month_combo.pack(side="left")
                self.month_combo.set(months[0])
                tk.Label(frame_date, text="/", font=self.default_font, bg="white").pack(side="left")

                years = [str(y) for y in range(1980, 2026)]
                self.year_combo = ttk.Combobox(frame_date, values=years, width=6, state="readonly", font=self.default_font)
                self.year_combo.pack(side="left")
                self.year_combo.set(years[0])

                self.entries[label] = (self.year_combo, self.month_combo, self.day_combo)
            else:
                entry = tk.Entry(form, width=32, font=self.default_font)
                entry.grid(row=row, column=col+1, padx=10, pady=6)
                self.entries[label] = entry

        self.coanh_var = tk.IntVar()
        self.coanh_check = tk.Checkbutton(form, text="Có ảnh", variable=self.coanh_var, font=self.default_font, bg="white")
        self.coanh_check.grid(row=(len(labels) + 1) // 2, column=1, sticky="w", padx=10, pady=6)

        # ==== Các nút chức năng ====
        button_frame = tk.Frame(self)
        button_frame.pack(fill="x", padx=10, pady=10)

        btn_args = dict(width=12, font=self.default_font)
        self.add_button = tk.Button(button_frame, text="Thêm", command=self.controller.add_student, **btn_args)
        self.add_button.pack(side="left", padx=5)

        self.update_button = tk.Button(button_frame, text="Sửa", command=self.controller.update_student, **btn_args)
        self.update_button.pack(side="left", padx=5)

        self.delete_button = tk.Button(button_frame, text="Xóa", command=self.controller.delete_student, **btn_args)
        self.delete_button.pack(side="left", padx=5)

        self.clear_button = tk.Button(button_frame, text="Làm mới form", command=self.clear_form, **btn_args)
        self.clear_button.pack(side="left", padx=5)

        self.reload_button = tk.Button(button_frame, text="Làm mới danh sách", command=self.controller.load_students, **btn_args)
        self.reload_button.pack(side="left", padx=5)

        # ==== Tìm kiếm ====
        search_frame = tk.Frame(self)
        search_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(search_frame, text="Tìm kiếm theo:", font=self.default_font).pack(side="left", padx=10)

        self.search_field = ttk.Combobox(search_frame, values=["MSSV", "TenSinhVien"], state="readonly", width=18, font=self.default_font)
        self.search_field.pack(side="left", padx=10)
        self.search_field.set("MSSV")

        self.search_entry = tk.Entry(search_frame, width=35, font=self.default_font)
        self.search_entry.pack(side="left", padx=10)

        self.search_button = tk.Button(search_frame, text="Tìm", command=self.controller.search_students, **btn_args)
        self.search_button.pack(side="left", padx=10)

        # ==== Treeview danh sách sinh viên ====
        columns = (
            "ID_SinhVien", "MSSV", "TenSinhVien", "TenLop", "CMND", "GioiTinh",
            "NgaySinh", "Email", "SDT", "DiaChi", "CoAnh"
        )

        tree_frame = tk.Frame(self)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        style = ttk.Style()
        style.configure("Treeview.Heading", font=self.default_font)
        style.configure("Treeview", font=self.default_font)

        for col in columns:
            width = 100
            if col in ["TenSinhVien", "TenLop", "DiaChi", "Email"]:
                width = 140
            elif col == "ID_SinhVien":
                width = 70
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    # ========== CẬP NHẬT PHẦN SỬA Ở ĐÂY ==========
    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")

        col_map = {
            "ID_SinhVien": 0,
            "MSSV": 1,
            "Tên SV": 2,
            "TenSinhVien": 2,
            "TenLop": 3,
            "CMND": 4,
            "GioiTinh": 5,
            "NgaySinh": 6,
            "Email": 7,
            "SDT": 8,
            "DiaChi": 9,
            "CoAnh": 10
        }

        for label in self.entries.keys():
            if label == "Lớp":
                self.entries[label].set(values[col_map["TenLop"]])
            elif label == "Giới tính":
                self.entries[label].set(values[col_map["GioiTinh"]])
            elif label == "Ngày sinh (YYYY-MM-DD)":
                ngay_sinh = values[col_map["NgaySinh"]]
                if ngay_sinh and "-" in ngay_sinh:
                    y, m, d = ngay_sinh.split("-")
                    year_combo, month_combo, day_combo = self.entries[label]
                    year_combo.set(y)
                    month_combo.set(str(int(m)))
                    day_combo.set(str(int(d)))
            else:
                key = label
                if label == "Tên SV":
                    key = "TenSinhVien"
                elif label == "SĐT":
                    key = "SDT"
                elif label == "Địa chỉ":
                    key = "DiaChi"

                index = col_map.get(key, None)
                if index is None:
                    continue

                val = values[index]
                if val is not None:
                    widget = self.entries[label]
                    if isinstance(widget, ttk.Combobox):
                        widget.set(val)
                    elif isinstance(widget, tuple):
                        pass
                    else:
                        widget.delete(0, tk.END)
                        widget.insert(0, val)

        self.coanh_var.set(1 if str(values[col_map["CoAnh"]]) in ('True', '1') else 0)

    # =================================================

    def get_form_data(self):
        lop_ten = self.entries["Lớp"].get()
        lop_id = self.class_map.get(lop_ten, None)

        year_combo, month_combo, day_combo = self.entries["Ngày sinh (YYYY-MM-DD)"]
        year, month, day = year_combo.get(), month_combo.get(), day_combo.get()
        ngay_sinh = f"{year}-{int(month):02d}-{int(day):02d}"

        data = {
            "MSSV": self.entries["MSSV"].get().strip(),
            "TenSinhVien": self.entries["Tên SV"].get().strip(),
            "ID_Lop": lop_id,
            "CMND": self.entries["CMND"].get().strip(),
            "GioiTinh": self.entries["Giới tính"].get(),
            "NgaySinh": ngay_sinh,
            "Email": self.entries["Email"].get().strip(),
            "SDT": self.entries["SĐT"].get().strip(),
            "DiaChi": self.entries["Địa chỉ"].get().strip(),
            "CoAnh": bool(self.coanh_var.get())
        }
        return data

    def clear_form(self):
        for label, widget in self.entries.items():
            if isinstance(widget, tuple):
                year_combo, month_combo, day_combo = widget
                year_combo.set("1980")
                month_combo.set("1")
                day_combo.set("1")
            elif isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, tk.END)
        self.coanh_var.set(0)
        self.tree.selection_remove(self.tree.selection())

    def load_data(self, students):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for student in students:
            self.tree.insert("", "end", values=(
                student.get("ID_SinhVien"),
                student.get("MSSV"),
                student.get("TenSinhVien"),
                student.get("TenLop"),
                student.get("CMND"),
                student.get("GioiTinh"),
                student.get("NgaySinh"),
                student.get("Email"),
                student.get("SDT"),
                student.get("DiaChi"),
                student.get("CoAnh"),
            ))

    def show_message(self, message, title="Thông báo"):
        messagebox.showinfo(title, message)

    def display_students(self, students):
        self.load_data(students)
