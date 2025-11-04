import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont

class CreateToolTip:
    """Tạo tooltip cho widget."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        if self.tipwindow or not self.text:
            return
        x, y, _, _ = self.widget.bbox("insert") if self.widget.bbox("insert") else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)  # không viền
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                         background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                         font=("tahoma", "8", "normal"))
        label.pack(ipadx=1)

    def hide_tip(self, event=None):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None


class SubjectCommonView(tk.Frame):
    """Quản lý môn học chung."""
    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager

        self.default_font = tkFont.Font(family="Arial", size=11)

        self.create_widgets()

    def create_widgets(self):
        form_frame = tk.LabelFrame(self, text="Thông tin Môn Học", font=self.default_font, padx=10, pady=10)
        form_frame.pack(padx=10, pady=10, fill="x")

        form_frame.columnconfigure(1, weight=1)

        tk.Label(form_frame, text="Tên Môn Học:", font=self.default_font).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_name = tk.Entry(form_frame, font=self.default_font)
        self.entry_name.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        CreateToolTip(self.entry_name, "Nhập tên môn học, ví dụ: Toán Cao Cấp")

        tk.Label(form_frame, text="Lớp Tín Chỉ:", font=self.default_font).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entry_credits = tk.Entry(form_frame, font=self.default_font)
        self.entry_credits.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        CreateToolTip(self.entry_credits, "Nhập lớp tín chỉ, ví dụ: AI1")

        btn_frame = tk.Frame(self)
        btn_frame.pack(padx=10, pady=(0,10), fill="x")

        self.btn_add = tk.Button(btn_frame, text="Thêm", font=self.default_font, width=12, command=self.controller.add_subject)
        self.btn_add.pack(side="left", padx=5)
        CreateToolTip(self.btn_add, "Thêm môn học mới với thông tin đã nhập")

        self.btn_update = tk.Button(btn_frame, text="Sửa", font=self.default_font, width=12, command=self.controller.update_subject)
        self.btn_update.pack(side="left", padx=5)
        CreateToolTip(self.btn_update, "Cập nhật môn học đã chọn")

        self.btn_delete = tk.Button(btn_frame, text="Xóa", font=self.default_font, width=12, command=self.confirm_delete)
        self.btn_delete.pack(side="left", padx=5)
        CreateToolTip(self.btn_delete, "Xóa môn học đã chọn")

        self.btn_clear = tk.Button(btn_frame, text="Làm mới form", font=self.default_font, width=15, command=self.clear_form)
        self.btn_clear.pack(side="left", padx=5)
        CreateToolTip(self.btn_clear, "Xóa dữ liệu trên form để nhập mới")

        tree_frame = tk.Frame(self)
        tree_frame.pack(padx=10, pady=(0,10), fill="both", expand=True)

        columns = ("ID", "TenMonHoc", "LopTinChi")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        style = ttk.Style()
        style.configure("Treeview.Heading", font=self.default_font)
        style.configure("Treeview", font=self.default_font)

        self.tree.heading("ID", text="ID")
        self.tree.heading("TenMonHoc", text="Tên Môn Học")
        self.tree.heading("LopTinChi", text="Lớp Tín Chỉ")

        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("TenMonHoc", width=200)
        self.tree.column("LopTinChi", width=120, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def display_subjects(self, subjects):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for subject in subjects:
            self.tree.insert("", "end", values=(subject["ID_MonHoc"], subject["TenMonHoc"], subject["LopTinChi"]))

    def get_form_data(self):
        return {
            "TenMonHoc": self.entry_name.get().strip(),
            "LopTinChi": self.entry_credits.get().strip(),
        }

    def clear_form(self):
        self.entry_name.delete(0, tk.END)
        self.entry_credits.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def get_selected_subject_id(self):
        selected = self.tree.selection()
        if not selected:
            return None
        return self.tree.item(selected[0])["values"][0]

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)

    def confirm_delete(self):
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa môn học này?"):
            self.controller.delete_subject()

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item["values"]
            self.entry_name.delete(0, tk.END)
            self.entry_name.insert(0, values[1])
            self.entry_credits.delete(0, tk.END)
            self.entry_credits.insert(0, values[2])


class SubjectGVView(tk.Frame):
    """Môn học giảng viên."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.default_font = tkFont.Font(family="Arial", size=11)
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Danh sách môn học của Giảng viên", font=self.default_font).pack(pady=5)

        form_frame = tk.Frame(self)
        form_frame.pack(pady=5)

        tk.Label(form_frame, text="ID Giảng viên:", font=self.default_font).grid(row=0, column=0, sticky="w", padx=5)
        self.entry_gv_id = tk.Entry(form_frame, width=10, font=self.default_font)
        self.entry_gv_id.grid(row=0, column=1, padx=5)
        CreateToolTip(self.entry_gv_id, "Nhập ID số nguyên của giảng viên")

        tk.Label(form_frame, text="ID Môn học:", font=self.default_font).grid(row=0, column=2, sticky="w", padx=5)
        self.entry_subject_id = tk.Entry(form_frame, width=10, font=self.default_font)
        self.entry_subject_id.grid(row=0, column=3, padx=5)
        CreateToolTip(self.entry_subject_id, "Nhập ID số nguyên của môn học")

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=5)

        btn_assign = tk.Button(btn_frame, text="Gán Môn Học", font=self.default_font, command=self.assign_subject)
        btn_assign.pack(side="left", padx=5)
        CreateToolTip(btn_assign, "Gán môn học cho giảng viên theo ID")

        btn_show = tk.Button(btn_frame, text="Hiển Thị Môn Học", font=self.default_font, command=self.show_subjects_by_gv)
        btn_show.pack(side="left", padx=5)
        CreateToolTip(btn_show, "Hiển thị danh sách môn học của giảng viên")

        btn_clear = tk.Button(btn_frame, text="Làm mới form", font=self.default_font, command=self.clear_form)
        btn_clear.pack(side="left", padx=5)
        CreateToolTip(btn_clear, "Xóa dữ liệu trên form")

        self.tree = ttk.Treeview(self, columns=("ID", "TenMonHoc", "LopTinChi", "TenGiangVien"), show="headings")
        style = ttk.Style()
        style.configure("Treeview.Heading", font=self.default_font)
        style.configure("Treeview", font=self.default_font)

        self.tree.heading("ID", text="ID")
        self.tree.heading("TenMonHoc", text="Tên Môn Học")
        self.tree.heading("LopTinChi", text="Lớp Tín Chỉ")
        self.tree.heading("TenGiangVien", text="Giảng Viên")

        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("TenMonHoc", width=200)
        self.tree.column("LopTinChi", width=120, anchor="center")
        self.tree.column("TenGiangVien", width=150)

        self.tree.pack(fill="both", expand=True)

    def display_subjects(self, subjects):
        """Hiển thị danh sách môn học của giảng viên."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for subject in subjects:
            self.tree.insert("", "end", values=(
                subject["ID_MonHoc"],
                subject["TenMonHoc"],
                subject["LopTinChi"],
                subject.get("TenGiangVien", "")
            ))

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)

    def assign_subject(self):
        try:
            id_gv = int(self.entry_gv_id.get())
            id_monhoc = int(self.entry_subject_id.get())
            self.controller.assign_subject_to_giangvien(id_gv, id_monhoc)
        except ValueError:
            self.show_message("Vui lòng nhập số hợp lệ cho ID.")

    def show_subjects_by_gv(self):
        try:
            id_gv = int(self.entry_gv_id.get())
            self.controller.load_subjects_by_giangvien(id_gv)
        except ValueError:
            self.show_message("Vui lòng nhập số hợp lệ cho ID.")

    def clear_form(self):
        """Xóa dữ liệu trên form."""
        self.entry_gv_id.delete(0, tk.END)
        self.entry_subject_id.delete(0, tk.END)
        for row in self.tree.get_children():
            self.tree.delete(row)

class SubjectSVView(tk.Frame):
    """Môn học sinh viên: Cho phép chọn nhiều sinh viên đăng ký vào 1 lớp tín chỉ,
    hiển thị danh sách môn học của sinh viên, và hiển thị danh sách sinh viên trong lớp tín chỉ."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.default_font = tkFont.Font(family="Arial", size=11)
        self.create_widgets()

    def create_widgets(self):
        self.label = tk.Label(self, text="Đăng ký Sinh viên vào Lớp Tín Chỉ", font=self.default_font)
        self.label.pack(pady=5)

        form_frame = tk.Frame(self)
        form_frame.pack(pady=5, fill="x")

        tk.Label(form_frame, text="ID Lớp Tín Chỉ:", font=self.default_font).pack(side="left", padx=5)
        self.entry_subject_id = tk.Entry(form_frame, width=10, font=self.default_font)
        self.entry_subject_id.pack(side="left", padx=5)

        btn_register = tk.Button(form_frame, text="Đăng ký Sinh viên", font=self.default_font, command=self.register_students)
        btn_register.pack(side="left", padx=10)

        btn_show_students = tk.Button(form_frame, text="Xem Sinh viên trong Lớp", font=self.default_font, command=self.show_students_in_subject)
        btn_show_students.pack(side="left", padx=10)

        self.message_label = tk.Label(self, text="", font=self.default_font, fg="green")
        self.message_label.pack(pady=(5, 10))

        content_frame = tk.Frame(self)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Listbox chọn sinh viên
        left_frame = tk.Frame(content_frame)
        left_frame.pack(side="left", fill="both", expand=True)

        tk.Label(left_frame, text="Chọn sinh viên (giữ Ctrl để chọn nhiều):", font=self.default_font).pack(anchor="w", pady=(0, 5))
        self.listbox_students = tk.Listbox(left_frame, selectmode=tk.MULTIPLE, font=self.default_font)
        self.listbox_students.pack(fill="both", expand=True)

        scrollbar_students = tk.Scrollbar(left_frame, orient="vertical", command=self.listbox_students.yview)
        scrollbar_students.pack(side="right", fill="y")
        self.listbox_students.config(yscrollcommand=scrollbar_students.set)

        # Treeview hiển thị môn học sinh viên đã đăng ký
        mid_frame = tk.Frame(content_frame)
        mid_frame.pack(side="left", fill="both", expand=True, padx=10)

        tk.Label(mid_frame, text="Môn học đã đăng ký của sinh viên", font=self.default_font).pack(anchor="w", pady=(0, 5))

        columns_subjects = ("ID", "TenMonHoc", "LopTinChi")
        self.tree_subjects = ttk.Treeview(mid_frame, columns=columns_subjects, show="headings")
        self.tree_subjects.pack(fill="both", expand=True)

        scrollbar_subjects = ttk.Scrollbar(mid_frame, orient="vertical", command=self.tree_subjects.yview)
        scrollbar_subjects.pack(side="right", fill="y")
        self.tree_subjects.configure(yscrollcommand=scrollbar_subjects.set)

        for col, w in zip(columns_subjects, [60, 180, 100]):
            self.tree_subjects.heading(col, text=col)
            self.tree_subjects.column(col, width=w, anchor="center" if col == "ID" or col == "LopTinChi" else "w")

        # Bắt sự kiện chọn môn học
        self.tree_subjects.bind("<<TreeviewSelect>>", self.on_subject_select)

        # Treeview hiển thị sinh viên trong lớp tín chỉ - hiển thị MSSV, Tên SV, ID_Lop
        right_frame = tk.Frame(content_frame)
        right_frame.pack(side="left", fill="both", expand=True)

        tk.Label(right_frame, text="Sinh viên trong Lớp Tín Chỉ", font=self.default_font).pack(anchor="w", pady=(0, 5))

        columns_students = ("MSSV", "TenSinhVien", "ID_Lop")
        self.tree_students_in_subject = ttk.Treeview(right_frame, columns=columns_students, show="headings")
        self.tree_students_in_subject.pack(fill="both", expand=True)

        scrollbar_students_in_subject = ttk.Scrollbar(right_frame, orient="vertical", command=self.tree_students_in_subject.yview)
        scrollbar_students_in_subject.pack(side="right", fill="y")
        self.tree_students_in_subject.configure(yscrollcommand=scrollbar_students_in_subject.set)

        self.tree_students_in_subject.heading("MSSV", text="MSSV")
        self.tree_students_in_subject.heading("TenSinhVien", text="Tên Sinh Viên")
        self.tree_students_in_subject.heading("ID_Lop", text="Lớp")

        self.tree_students_in_subject.column("MSSV", width=100, anchor="center")
        self.tree_students_in_subject.column("TenSinhVien", width=200, anchor="w")
        self.tree_students_in_subject.column("ID_Lop", width=100, anchor="center")

    def display_students(self, students):
        """Hiển thị danh sách sinh viên để chọn đăng ký."""
        self.listbox_students.delete(0, tk.END)
        for student in students:
            display_text = f"{student['ID_SinhVien']} - {student['TenSinhVien']}"
            self.listbox_students.insert(tk.END, display_text)

    def display_subjects(self, subjects):
        """Hiển thị danh sách môn học đã đăng ký của sinh viên."""
        for row in self.tree_subjects.get_children():
            self.tree_subjects.delete(row)
        for sub in subjects:
            self.tree_subjects.insert("", "end", values=(sub["ID_MonHoc"], sub["TenMonHoc"], sub["LopTinChi"]))

    def display_students_in_subject(self, students):
        """Hiển thị danh sách sinh viên đã đăng ký trong lớp tín chỉ."""
        for row in self.tree_students_in_subject.get_children():
            self.tree_students_in_subject.delete(row)
        for sv in students:
            self.tree_students_in_subject.insert("", "end", values=(
                sv.get("MSSV", ""),
                sv.get("TenSinhVien", ""),
                sv.get("TenLop", "")
            ))

    def register_students(self):
        self.message_label.config(text="")
        subject_id = self.entry_subject_id.get().strip()
        if not subject_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập mã lớp tín chỉ.")
            return

        selected_indices = self.listbox_students.curselection()
        if not selected_indices:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất một sinh viên.")
            return

        selected_student_ids = []
        for idx in selected_indices:
            text = self.listbox_students.get(idx)
            student_id_str = text.split(" - ")[0]
            try:
                student_id = int(student_id_str)
                selected_student_ids.append(student_id)
            except ValueError:
                continue

        self.controller.register_students_to_subject(selected_student_ids, subject_id)

    def show_students_in_subject(self):
        subject_id = self.entry_subject_id.get().strip()
        if not subject_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập mã lớp tín chỉ.")
            return
        self.controller.load_students_in_subject(subject_id)

    def show_message(self, msg):
        self.message_label.config(text=msg)
        messagebox.showinfo("Thông báo", msg)

    def on_subject_select(self, event):
        selected = self.tree_subjects.selection()
        if selected:
            item = self.tree_subjects.item(selected[0])
            values = item["values"]
            subject_id = values[0]  # ID môn học
            self.controller.load_students_in_subject(subject_id)

class SubjectView(tk.Frame):
    """View chính tổng hợp cả 3 phần."""

    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.tab_common = SubjectCommonView(self.notebook, controller, view_manager)
        self.tab_gv = SubjectGVView(self.notebook, controller)
        self.tab_sv = SubjectSVView(self.notebook, controller)

        self.notebook.add(self.tab_common, text="Môn Học Chung")
        self.notebook.add(self.tab_gv, text="Môn Học Giảng Viên")
        self.notebook.add(self.tab_sv, text="Môn Học Sinh Viên")

        # Bắt sự kiện chuyển tab
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

    # Wrapper để gọi hàm hiển thị dữ liệu phù hợp
    def display_common_subjects(self, subjects):
        self.tab_common.display_subjects(subjects)

    def display_gv_subjects(self, subjects):
        self.tab_gv.display_subjects(subjects)

    def display_sv_subjects(self, subjects):
        self.tab_sv.display_subjects(subjects)

    def display_students(self, students):
        self.tab_sv.display_students(students)

    def on_tab_changed(self, event):
        selected_tab_id = event.widget.select()
        tab_text = event.widget.tab(selected_tab_id, "text")

        if tab_text == "Môn Học Giảng Viên":
            self.controller.load_all_subjects_gv()
        elif tab_text == "Môn Học Sinh Viên":
            self.controller.load_all_students_and_subjects_sv()


