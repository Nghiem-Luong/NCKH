import tkinter as tk
from tkinter import ttk

class AttendanceReportView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.config(padx=20, pady=20)

        # === Tiêu đề ===
        tk.Label(self, text="BÁO CÁO ĐIỂM DANH",
                 font=("Arial", 18, "bold"), fg="blue").grid(row=0, column=0, columnspan=2, pady=10)

        # === Khung lọc ===
        filter_frame = tk.LabelFrame(self, text="Lọc dữ liệu", padx=10, pady=10)
        filter_frame.grid(row=1, column=0, sticky="ew", pady=5, padx=(0, 10))
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(3, weight=1)

        # Lọc lớp
        tk.Label(filter_frame, text="Lớp:").grid(row=0, column=0, sticky="w")
        self.lop_var = tk.StringVar()
        self.lop_combobox = ttk.Combobox(filter_frame, textvariable=self.lop_var,
                                         state="readonly", width=30)
        self.lop_combobox.grid(row=0, column=1, sticky="ew", padx=5)
        self.lop_combobox.bind("<<ComboboxSelected>>", self.on_filter_change)

        # Lọc môn
        tk.Label(filter_frame, text="Môn học:").grid(row=0, column=2, sticky="w")
        self.monhoc_var = tk.StringVar()
        self.monhoc_combobox = ttk.Combobox(filter_frame, textvariable=self.monhoc_var,
                                            state="readonly", width=30)
        self.monhoc_combobox.grid(row=0, column=3, sticky="ew", padx=5)
        self.monhoc_combobox.bind("<<ComboboxSelected>>", self.on_filter_change)

        # Lọc trạng thái
        tk.Label(filter_frame, text="Trạng thái:").grid(row=1, column=0, sticky="w")
        self.status_var = tk.StringVar()
        self.status_combobox = ttk.Combobox(filter_frame, textvariable=self.status_var,
                                            state="readonly", width=30,
                                            values=["-- Tất cả --", "P", "L", "A"])
        self.status_combobox.grid(row=1, column=1, sticky="ew", padx=5)
        self.status_combobox.current(0)
        self.status_combobox.bind("<<ComboboxSelected>>", self.on_filter_change)

        # === Khung tìm kiếm buổi học ===
        search_frame = tk.LabelFrame(self, text="Tìm theo ID buổi học", padx=10, pady=10)
        search_frame.grid(row=2, column=0, sticky="ew", pady=5, padx=(0, 10))
        search_frame.columnconfigure(1, weight=1)

        tk.Label(search_frame, text="Nhập ID:").grid(row=0, column=0, sticky="w")
        self.id_search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.id_search_var, width=10).grid(row=0, column=1, sticky="w", padx=5)
        ttk.Button(search_frame, text="Tìm", command=self.search_by_id).grid(row=0, column=2, sticky="w")

        # === Danh sách buổi học ===
        buoi_frame = tk.LabelFrame(self, text="Danh sách buổi học", padx=10, pady=10)
        buoi_frame.grid(row=3, column=0, sticky="ew", pady=5, padx=(0, 10))

        self.buoi_listbox = tk.Listbox(buoi_frame, height=8)
        self.buoi_listbox.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        self.buoi_listbox.bind("<<ListboxSelect>>", self.on_buoi_selected)

        # === Treeview hiển thị chi tiết ===
        tree_frame = tk.LabelFrame(self, text="Chi tiết điểm danh", padx=10, pady=10)
        tree_frame.grid(row=1, column=1, rowspan=3, sticky="nswe", pady=5)
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        columns = ("MSSV", "Tên Sinh Viên", "Giảng Viên", "Môn Học", "Lớp Tín Chỉ", "Trạng Thái", "Tên Lớp")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER, width=120)
        self.tree.grid(row=0, column=0, sticky="nswe")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # === Thống kê ===
        status_frame = tk.LabelFrame(self, text="Thống kê", padx=10, pady=10)
        status_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)

        self.present_count = self._create_status_box(status_frame, "P (Có mặt)", "green")
        self.late_count = self._create_status_box(status_frame, "L (Muộn)", "orange")
        self.absent_count = self._create_status_box(status_frame, "A (Vắng)", "red")

        # === Nút lưu & xuất báo cáo ===
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=5, column=1, sticky="e", pady=10, padx=(0, 10))

        ttk.Button(btn_frame, text="💾 Lưu báo cáo",
                   command=self.controller.save_report).pack(side="left", padx=5)

        ttk.Button(btn_frame, text="📤 Xuất báo cáo",
                   command=self.controller.export_report_to_excel).pack(side="left", padx=5)

        # Layout co giãn
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(3, weight=0)
        self.grid_columnconfigure(1, weight=1)

        # Gán view cho controller
        self.controller.set_view(self)

    # ==============================
    # 🔹 Hàm xử lý giao diện
    # ==============================
    def _create_status_box(self, parent, text, fg_color):
        frame = tk.Frame(parent, bd=1, relief=tk.SOLID, padx=10, pady=10)
        frame.pack(side=tk.LEFT, expand=True, fill="both", padx=5)
        tk.Label(frame, text=text, font=("Arial", 12, "bold")).pack()
        label = tk.Label(frame, text="0", font=("Arial", 16), fg=fg_color)
        label.pack()
        return label

    def load_lop_options(self, lop_list):
        self.lop_combobox["values"] = ["-- Tất cả --"] + [lop[1] for lop in lop_list]
        self.lop_combobox.current(0)

    def load_monhoc_options(self, monhoc_list):
        self.monhoc_combobox["values"] = ["-- Tất cả --"] + [mh[1] for mh in monhoc_list]
        self.monhoc_combobox.current(0)

    def set_buoi_list(self, buoi_list):
        self.all_buoi = buoi_list
        self.filtered_buoi = list(buoi_list)
        self.update_listbox()
        if self.filtered_buoi:
            self.buoi_listbox.selection_clear(0, tk.END)
            self.buoi_listbox.selection_set(0)
            self.load_selected_buoi()
        else:
            self.clear_report()

    def update_listbox(self):
        self.buoi_listbox.delete(0, tk.END)
        for b in self.filtered_buoi:
            self.buoi_listbox.insert(tk.END, f"Buổi {b[0]} - {b[1]}")

    # ==============================
    # 🔹 Các hàm gọi controller
    # ==============================
    def on_filter_change(self, event=None):
        lop = self.lop_var.get()
        monhoc = self.monhoc_var.get()
        status = self.status_var.get()
        if status == "-- Tất cả --":
            status = None

        buoi_id_text = self.id_search_var.get().strip()
        buoi_id = int(buoi_id_text) if buoi_id_text.isdigit() else None

        self.controller.apply_filters(lop_name=lop, monhoc_name=monhoc,
                                      buoi_id=buoi_id, status=status)

    def search_by_id(self):
        self.on_filter_change()

    def on_buoi_selected(self, event):
        self.load_selected_buoi()

    def load_selected_buoi(self):
        selection = self.buoi_listbox.curselection()
        if not selection:
            self.clear_report()
            return
        index = selection[0]
        buoi_id = self.filtered_buoi[index][0]
        self.controller.load_report(buoi_id)

    # ==============================
    # 🔹 Cập nhật giao diện hiển thị
    # ==============================
    def show_report(self, data, summary=None):
        self.tree.delete(*self.tree.get_children())
        for row in data:
            self.tree.insert("", "end", values=row)

        if not summary:
            summary = {"P": 0, "L": 0, "A": 0}
            for row in data:
                tt = row[5].strip().upper()
                if tt in summary:
                    summary[tt] += 1

        self.present_count.config(text=str(summary.get("P", 0)))
        self.late_count.config(text=str(summary.get("L", 0)))
        self.absent_count.config(text=str(summary.get("A", 0)))

    def clear_report(self):
        self.tree.delete(*self.tree.get_children())
        self.present_count.config(text="0")
        self.late_count.config(text="0")
        self.absent_count.config(text="0")
