from model.class_model import LopHocModel

class LopHocController:
    def __init__(self, view):
        self.view = view
        self.model = LopHocModel()

    def load_classes(self):
        """Load danh sách lớp học từ DB và hiển thị lên Treeview"""
        classes = self.model.get_all_classes()
        self.view.display_classes(classes)

    def add_class(self):
        """Thêm lớp học mới"""
        data = self.view.get_form_data()
        if not data.get("TenLop"):
            self.view.show_message("Vui lòng nhập tên lớp.")
            return

        new_id = self.model.add_class(data)
        if new_id:  # Nếu thêm thành công → trả về ID lớp mới
            self.view.show_message(f"Thêm lớp học thành công! ID = {new_id}")
            self.load_classes()
            self.view.clear_form()
        else:
            self.view.show_message("Thêm lớp học thất bại!")

    def update_class(self):
        """Cập nhật thông tin lớp học"""
        class_id = self.view.get_selected_class_id()
        if not class_id:
            self.view.show_message("Vui lòng chọn lớp học để sửa.")
            return

        data = self.view.get_form_data()
        success = self.model.update_class(class_id, data)
        if success:
            self.view.show_message("Cập nhật lớp học thành công.")
            self.load_classes()
        else:
            self.view.show_message("Cập nhật lớp học thất bại.")

    def delete_class(self):
        """Xóa lớp học"""
        class_id = self.view.get_selected_class_id()
        if not class_id:
            self.view.show_message("Vui lòng chọn lớp học để xoá.")
            return

        success = self.model.delete_class(class_id)
        if success:
            self.view.show_message("Xoá lớp học thành công.")
            self.load_classes()
            self.view.clear_form()
        else:
            self.view.show_message("Xoá lớp học thất bại.")

    def get_all_classes(self):
        """Lấy danh sách lớp học dạng dict"""
        return self.model.get_all_classes()
