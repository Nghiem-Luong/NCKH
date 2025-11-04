from model.teacher_model import GiangVienModel

class GiangVienController:
    def __init__(self, view):
        self.view = view
        self.model = GiangVienModel()
        # Không gọi load_giangviens ở đây nữa
        # self.load_giangviens()

    def load_giangviens(self):
        data = self.model.get_all_giangvien()
        if self.view:  # kiểm tra view tồn tại mới gọi
            self.view.display_giangviens(data)


    def add_giangvien(self):
        data = self.view.get_form_data()
        if not data["TenGiangVien"]:
            self.view.show_message("Tên không được để trống.")
            return
        self.model.add_giangvien(data)
        self.view.show_message("Đã thêm giảng viên.")
        self.load_giangviens()
        self.view.clear_form()

    def update_giangvien(self):
        id_gv = self.view.get_selected_id()
        if not id_gv:
            self.view.show_message("Vui lòng chọn giảng viên.")
            return
        data = self.view.get_form_data()
        self.model.update_giangvien(id_gv, data)
        self.view.show_message("Cập nhật thành công.")
        self.load_giangviens()
        self.view.clear_form()

    def delete_giangvien(self):
        id_gv = self.view.get_selected_id()
        if not id_gv:
            self.view.show_message("Vui lòng chọn giảng viên.")
            return
        self.model.delete_giangvien(id_gv)
        self.view.show_message("Đã xoá giảng viên.")
        self.load_giangviens()
        self.view.clear_form()
