import tkinter as tk
from tkinter import ttk


class HistoryAttendanceView(tk.Frame):
    def __init__(self, parent, mssv, view_manager=None):
        super().__init__(parent)
        self.mssv = mssv
        self.view_manager = view_manager  # ✅ để có thể gọi quay lại trang chủ

        # ====== Header với nút quay lại và tiêu đề ======
        header_frame = tk.Frame(self)
        header_frame.pack(fill="x", pady=10, padx=10)

        btn_back = tk.Button(
            header_frame,
            text="⬅ Quay lại trang chủ",
            font=("Arial", 11, "bold"),
            bg="#4CAF50",
            fg="white",
            relief="raised",
            padx=10,
            pady=5,
            command=self.go_back_home
        )
        btn_back.pack(side="left")

        label_title = tk.Label(
            header_frame,
            text=f"Lịch sử điểm danh của sinh viên: {mssv}",
            font=("Arial", 16, "bold"),
            fg="#333"
        )
        label_title.pack(side="left", padx=20)

        # ====== Cấu hình cột ======
        columns = (
            "ID_Report", "MSSV", "TenSinhVien", "TenGiangVien",
            "TenMonHoc", "LopTinChi", "TrangThai", "TenLop",
            "ID_BuoiHoc", "NgayBuoiHoc", "NgayBaoCao"
        )
        self.columns = columns

        # ====== Tạo Treeview ======
        self.tree = ttk.Treeview(self, columns=columns, show="headings")

        # ====== Đặt tiêu đề và độ rộng ======
        for col in columns:
            if col in ["TenSinhVien", "TenGiangVien", "TenMonHoc"]:
                width = 180
            elif col in ["TrangThai", "LopTinChi", "TenLop"]:
                width = 100
            elif col in ["NgayBuoiHoc", "NgayBaoCao"]:
                width = 150
            else:
                width = 90
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER, width=width)

        # ====== Thanh cuộn ======
        scroll_y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scroll_y.set)
        scroll_y.pack(side="right", fill="y")

        self.tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        # ====== Label thông báo ======
        self.message_label = tk.Label(self, text="", fg="red", font=("Arial", 11))
        self.message_label.pack(pady=5)

    def display_attendance_history(self, data):
        """Hiển thị dữ liệu lịch sử điểm danh trong Treeview"""
        # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not data:
            self.show_message("Không có dữ liệu lịch sử điểm danh.")
            return

        self.show_message("")  # Xóa thông báo lỗi nếu có

        # Chèn dữ liệu vào bảng
        for row in data:
            try:
                row_values = []
                for col in self.columns:
                    value = row.get(col, "")
                    # Format ngày nếu là datetime
                    if "Ngay" in col and value:
                        value = str(value)
                    row_values.append(value)

                self.tree.insert("", tk.END, values=tuple(row_values))
            except Exception as e:
                print(f"[ERROR] Khi hiển thị dữ liệu hàng: {e} | Dòng: {row}")

    def show_message(self, message):
        """Hiển thị thông báo dưới bảng"""
        self.message_label.config(text=message)

    def go_back_home(self):
        """Xử lý quay lại trang chủ"""
        if self.view_manager and hasattr(self.view_manager, "show_home_view_from_menu"):
            self.view_manager.show_home_view_from_menu()
        else:
            print("[WARN] Không thể quay lại trang chủ (view_manager=None)")
