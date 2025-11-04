from model.user import UserModel

class RegisterController:
    def __init__(self, view_manager):
        self.view_manager = view_manager
        self.view = None
        self.user_model = UserModel()

    def set_view(self, view):
        self.view = view

    def handle_register(self):
        username, password, confirm, role = self.view.get_register_data()

        if not username or not password or not confirm or not role:
            self.view.show_message("Vui lòng nhập đầy đủ thông tin!")
            return

        if password != confirm:
            self.view.show_message("Mật khẩu xác nhận không khớp!")
            return

        existing_user = self.user_model.find_by_username(username)
        if existing_user:
            self.view.show_message("Tên đăng nhập đã tồn tại!")
            return

        success = self.user_model.create_user(username, password, role)
        if success:
            self.view.show_message("Đăng ký thành công! Vui lòng đăng nhập.")
            self.view_manager.show_login_view()
        else:
            self.view.show_message("Đăng ký thất bại. Vui lòng thử lại.")
