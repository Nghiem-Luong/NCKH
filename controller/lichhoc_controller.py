from model.lichhoc_model import LichHocModel

class LichHocController:
    def __init__(self, view, conn):
        self.view = view
        self.model = LichHocModel(conn)
        self.view.set_controller(self)
        self.load_initial_data()

    def load_initial_data(self):
        lop_tin_chi = self.model.get_all_monhoc()
        monhoc = self.model.get_all_monhoc()
        giangvien = self.model.get_all_giangvien()
        self.view.load_listbox_data(lop_tin_chi, monhoc, giangvien)
        self.refresh_buoi_hoc()

    def refresh_buoi_hoc(self):
        data = self.model.get_all_buoi_hoc()
        self.view.display_buoi_hoc(data)

    def add_buoi_hoc(self):
        data = self.view.get_form_data()
        if not data:
            return
        # Xóa ID_Lop nếu có
        if "ID_Lop" in data:
            del data["ID_Lop"]
        if self.model.add_buoi_hoc(data):
            self.view.show_message("Thêm buổi học thành công")
            self.refresh_buoi_hoc()
        else:
            self.view.show_message("Thêm buổi học thất bại")

    def update_buoi_hoc(self):
        id_buoi = self.view.get_selected_buoi_id()
        if not id_buoi:
            self.view.show_message("Vui lòng chọn buổi học để sửa")
            return
        data = self.view.get_form_data()
        if not data:
            return
        # Xóa ID_Lop nếu có
        if "ID_Lop" in data:
            del data["ID_Lop"]
        if self.model.update_buoi_hoc(id_buoi, data):
            self.view.show_message("Cập nhật buổi học thành công")
            self.refresh_buoi_hoc()
        else:
            self.view.show_message("Cập nhật buổi học thất bại")

    def delete_buoi_hoc(self):
        id_buoi = self.view.get_selected_buoi_id()
        if not id_buoi:
            self.view.show_message("Vui lòng chọn buổi học để xóa")
            return
        if self.model.delete_buoi_hoc(id_buoi):
            self.view.show_message("Xóa buổi học thành công")
            self.refresh_buoi_hoc()
        else:
            self.view.show_message("Xóa buổi học thất bại")
