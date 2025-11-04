from model.reporthistory_model import ReportModel

class HistoryAttendanceController:
    def __init__(self, conn, parent_frame, history_view, mssv):
        self.conn = conn
        self.parent_frame = parent_frame
        self.history_view = history_view  # View để hiển thị lịch sử điểm danh
        self.mssv = mssv

        self.report_model = ReportModel(conn)  # Model truy vấn bảng Report

        # Load lịch sử điểm danh khi khởi tạo controller
        self.load_attendance_history(self.mssv)

    def load_attendance_history(self, mssv):
        print(f"[INFO] Load lịch sử điểm danh cho MSSV: {mssv}")
        history = self.report_model.get_attendance_history(mssv)

        # ✅ In dữ liệu ra kiểm tra
        print("[DEBUG] Dữ liệu lấy từ DB:")
        for row in history:
            print(row, " | Length:", len(row))

        if not history:
            print(f"[INFO] Không tìm thấy lịch sử điểm danh cho MSSV {mssv}")
            self.history_view.show_message("Không có lịch sử điểm danh.")
        else:
            self.history_view.display_attendance_history(history)

