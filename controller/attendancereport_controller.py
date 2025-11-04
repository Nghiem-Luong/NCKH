import tkinter as tk
import openpyxl
from openpyxl.styles import Font
from tkinter import filedialog, messagebox

class AttendanceReportController:
    def __init__(self, db):
        self.db = db
        self.view = None

        self.buoi_list = []       # [(id, ngay), ...]
        self.lop_list = []        # [(id, name), ...]
        self.monhoc_list = []     # [(id, name), ...]
        self.detail_data = {}     # {buoi_id: [(mssv, ten_sv, gv, monhoc, lop_tinchi, trangthai, ten_lop), ...]}

        self.current_lop = None
        self.current_monhoc = None
        self.current_buoi_id = None
        self.current_status = None

    def set_view(self, view):
        self.view = view

    def load_data(self):
        if self.view:
            self.view.load_lop_options(self.lop_list)
            self.view.load_monhoc_options(self.monhoc_list)
            self.view.set_buoi_list(self.buoi_list)

    def load_data_from_db(self):
        cursor = self.db.conn.cursor()

        # === Lấy danh sách Lớp, Môn học, Buổi học ===
        cursor.execute("SELECT ID_Lop, TenLop FROM LopHoc")
        self.lop_list = cursor.fetchall()

        cursor.execute("SELECT ID_MonHoc, TenMonHoc FROM MonHoc")
        self.monhoc_list = cursor.fetchall()

        cursor.execute("SELECT ID_BuoiHoc, Ngay FROM LichHoc")
        self.buoi_list = cursor.fetchall()

        # === Lấy dữ liệu điểm danh chi tiết ===
        cursor.execute("""
            SELECT 
                sv.MSSV,
                sv.TenSinhVien,
                gv.TenGiangVien,
                mh.TenMonHoc,
                mh.LopTinChi,
                ISNULL(dd.TrangThai, 'A') AS TrangThai,
                lh.TenLop,
                bh.ID_BuoiHoc
            FROM LichHoc bh
            JOIN MonHoc mh ON bh.ID_MonHoc = mh.ID_MonHoc
            JOIN GiangVien gv ON bh.ID_GiangVien = gv.ID_GiangVien
            JOIN MonHoc_SinhVien mhs ON mh.ID_MonHoc = mhs.ID_MonHoc
            JOIN SinhVien sv ON mhs.ID_SinhVien = sv.ID_SinhVien
            JOIN LopHoc lh ON sv.ID_Lop = lh.ID_Lop
            LEFT JOIN DiemDanh dd ON dd.MSSV = sv.MSSV AND dd.ID_BuoiHoc = bh.ID_BuoiHoc
            ORDER BY bh.ID_BuoiHoc, sv.MSSV
        """)
        rows = cursor.fetchall()

        # === Gán vào self.detail_data ===
        self.detail_data.clear()
        for row in rows:
            mssv = row[0]
            ten_sv = row[1]
            ten_gv = row[2]
            ten_monhoc = row[3]
            lop_tinchi = row[4]
            trang_thai = row[5]
            ten_lop = row[6]
            buoi_id = row[7]

            detail_row = (mssv, ten_sv, ten_gv, ten_monhoc, lop_tinchi, trang_thai, ten_lop)
            self.detail_data.setdefault(buoi_id, []).append(detail_row)

    def apply_filters(self, lop_name=None, monhoc_name=None, buoi_id=None, status=None):
        """Lọc danh sách buổi học theo lớp, môn, trạng thái"""
        if lop_name in ("", "-- Tất cả --"):
            lop_name = None
        if monhoc_name in ("", "-- Tất cả --"):
            monhoc_name = None

        self.current_lop = lop_name
        self.current_monhoc = monhoc_name
        self.current_buoi_id = buoi_id
        self.current_status = status

        filtered_buoi = self.buoi_list

        def buoi_phu_hop(buoi):
            bid = buoi[0]
            ds_dd = self.detail_data.get(bid, [])
            for sv in ds_dd:
                ten_lop = sv[6]
                ten_monhoc = sv[3]
                trangthai = sv[5].strip().upper()
                if lop_name and ten_lop != lop_name:
                    continue
                if monhoc_name and ten_monhoc != monhoc_name:
                    continue
                if status and trangthai != status:
                    continue
                return True
            return False

        if lop_name or monhoc_name or status:
            filtered_buoi = [b for b in filtered_buoi if buoi_phu_hop(buoi=b)]

        if self.view:
            self.view.filtered_buoi = filtered_buoi
            self.view.update_listbox()
            if filtered_buoi:
                self.view.buoi_listbox.selection_clear(0, tk.END)
                self.view.buoi_listbox.selection_set(0)
                self.load_report(filtered_buoi[0][0])
            else:
                self.view.clear_report()

    def load_report(self, buoi_id=None):
        """Hiển thị báo cáo chi tiết cho 1 buổi học"""
        if buoi_id is None and self.buoi_list:
            buoi_id = self.buoi_list[0][0]
        elif buoi_id is None:
            if self.view:
                self.view.clear_report()
            return

        self.current_buoi_id = buoi_id
        data = self.detail_data.get(buoi_id, [])
        filtered_data = []
        summary = {"P": 0, "A": 0, "L": 0}

        for mssv, ten_sv, gv, monhoc, lop_tc, tt, ten_lop in data:
            tt = tt.strip().upper()
            if self.current_lop and ten_lop != self.current_lop:
                continue
            if self.current_monhoc and monhoc != self.current_monhoc:
                continue
            if self.current_status and tt != self.current_status:
                continue

            summary[tt] = summary.get(tt, 0) + 1
            filtered_data.append((mssv, ten_sv, gv, monhoc, lop_tc, tt, ten_lop))

        if self.view:
            self.view.show_report(filtered_data, summary)

    def load_initial_filters(self):
        """Nạp dữ liệu ban đầu"""
        if self.view:
            self.view.load_lop_options(self.lop_list)
            self.view.load_monhoc_options(self.monhoc_list)
            self.apply_filters()

    def export_report_to_excel(self):
        """Xuất Excel dữ liệu điểm danh"""
        if self.current_buoi_id is None:
            messagebox.showwarning("Cảnh báo", "Chưa chọn buổi học để xuất báo cáo.")
            return

        data = self.detail_data.get(self.current_buoi_id, [])
        if not data:
            messagebox.showinfo("Thông báo", "Không có dữ liệu điểm danh để xuất.")
            return

        filtered_data = []
        for row in data:
            mssv, ten_sv, gv, monhoc, lop_tc, tt, lop = row
            if self.current_lop and lop != self.current_lop:
                continue
            if self.current_monhoc and monhoc != self.current_monhoc:
                continue
            if self.current_status and tt.strip().upper() != self.current_status:
                continue
            filtered_data.append(row)

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Lưu báo cáo thành..."
        )
        if not filepath:
            return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Báo cáo điểm danh"

            headers = ["MSSV", "Họ tên", "Giảng viên", "Môn học", "Lớp tín chỉ", "Trạng thái", "Lớp"]
            ws.append(headers)
            for col in range(1, len(headers) + 1):
                ws.cell(row=1, column=col).font = Font(bold=True)

            for row in filtered_data:
                ws.append(row)

            wb.save(filepath)
            messagebox.showinfo("Thành công", f"Xuất báo cáo thành công:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Xuất báo cáo thất bại:\n{str(e)}")

    def save_report(self):
        """Lưu dữ liệu điểm danh hiện tại vào bảng Report trong SQL"""
        if self.current_buoi_id is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn buổi học để lưu báo cáo.")
            return

        data = self.detail_data.get(self.current_buoi_id, [])
        if not data:
            messagebox.showinfo("Thông báo", "Không có dữ liệu điểm danh để lưu.")
            return

        filtered_data = []
        for row in data:
            mssv, ten_sv, gv, monhoc, lop_tc, tt, lop = row
            if self.current_lop and lop != self.current_lop:
                continue
            if self.current_monhoc and monhoc != self.current_monhoc:
                continue
            if self.current_status and tt.strip().upper() != self.current_status:
                continue
            filtered_data.append(row)

        if not filtered_data:
            messagebox.showinfo("Thông báo", "Không có dữ liệu phù hợp với bộ lọc để lưu.")
            return

        try:
            cursor = self.db.conn.cursor()
            count = 0
            for row in filtered_data:
                mssv, ten_sv, gv, monhoc, lop_tc, tt, lop = row
                cursor.execute("""
                    INSERT INTO Report (
                        MSSV, TenSinhVien, TenGiangVien, TenMonHoc,
                        LopTinChi, TrangThai, TenLop, ID_BuoiHoc, NgayBuoiHoc
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    mssv, ten_sv, gv, monhoc,
                    lop_tc, tt, lop,
                    self.current_buoi_id,
                    self.get_ngay_buoihoc(self.current_buoi_id)
                ))
                count += 1

            self.db.conn.commit()
            messagebox.showinfo("Thành công", f"Đã lưu {count} bản ghi vào bảng Report.")
        except Exception as e:
            self.db.conn.rollback()
            messagebox.showerror("Lỗi", f"Lưu báo cáo thất bại:\n{str(e)}")

    def get_ngay_buoihoc(self, buoi_id):
        for bid, ngay in self.buoi_list:
            if bid == buoi_id:
                return ngay
        return None

