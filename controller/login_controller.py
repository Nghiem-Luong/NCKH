from db import Database
class LoginController:
    def __init__(self, view_manager):
        self.view_manager = view_manager
        self.view = None
        self.db = Database()

    def set_view(self, view):
        self.view = view

    def get_student_info(self, id_sinhvien):
        # Truy vấn lấy MSSV và TenSinhVien từ bảng SinhVien dựa trên ID_SinhVien
        query = "SELECT MSSV, TenSinhVien FROM SinhVien WHERE ID_SinhVien = ?"
        row, _ = self.db.fetch_one(query, (id_sinhvien,))
        if row:
            return row[0], row[1]  # MSSV, TenSinhVien
        return None, None

    def handle_login(self):
        username, password = self.view.get_login_data()

        if not username or not password:
            self.view.show_message("Vui lòng nhập đầy đủ thông tin!")
            return

        try:
            query = """
                SELECT ID, Username, Password, Role, ID_SinhVien 
                FROM Users 
                WHERE Username=? AND Password=?
            """
            row, _ = self.db.fetch_one(query, (username, password))

            if row and len(row) >= 5:
                user_info = {
                    "ID": row[0],
                    "Username": row[1],
                    "Password": row[2],
                    "Role": row[3].lower(),
                    "ID_SinhVien": row[4]
                }

                if user_info["Role"] == "sinhvien":
                    mssv = user_info.get("Username", "")  # lấy MSSV từ Username (login)
                    if mssv:
                        sv_query = "SELECT TenSinhVien FROM SinhVien WHERE MSSV = ?"
                        sv_row, _ = self.db.fetch_one(sv_query, (mssv,))
                        if sv_row:
                            user_info["TenSinhVien"] = sv_row[0]
                        else:
                            user_info["TenSinhVien"] = ""
                    else:
                        user_info["TenSinhVien"] = ""

                else:
                    # Nếu role không phải sinh viên, bạn có thể gán tên và MSSV mặc định hoặc Username
                    user_info["MSSV"] = user_info["Username"]
                    user_info["TenSinhVien"] = user_info["Username"]

                self.view.show_message(f"Đăng nhập thành công với vai trò: {user_info['Role']}")
                self.view_manager.show_home_view(user_info)

            else:
                self.view.show_message("Sai tên đăng nhập hoặc mật khẩu!")

        except Exception as e:
            self.view.show_message(f"Lỗi khi truy vấn: {e}")

    def logout(self):
        # gọi ViewManager để hiện màn login và reset form
        self.view_manager.show_login_view()


