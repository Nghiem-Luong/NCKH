from db import Database

class LopHocModel:
    def __init__(self):
        self.db = Database()

    def get_all_classes(self):
        """Lấy toàn bộ lớp học từ DB"""
        rows, _ = self.db.fetch_all("SELECT * FROM LopHoc")
        return [
            {
                "ID_Lop": row.ID_Lop,
                "TenLop": row.TenLop,
                "ChuyenNganh": row.ChuyenNganh,
                "HeDaoTao": row.HeDaoTao,
                "NamHoc": row.NamHoc,
                "HocKi": row.HocKi
            }
            for row in rows
        ]

    def add_class(self, data):
        """Thêm lớp học mới vào DB và trả về ID nếu thành công"""
        # Kiểm tra dữ liệu đầu vào
        try:
            nam_hoc = int(data.get("NamHoc")) if data.get("NamHoc") else None
            hoc_ki = int(data.get("HocKi")) if data.get("HocKi") else None
        except ValueError:
            print("[ERROR] NamHoc hoặc HocKi không hợp lệ:", data)
            return None

        query = """
            INSERT INTO LopHoc (TenLop, ChuyenNganh, HeDaoTao, NamHoc, HocKi)
            VALUES (?, ?, ?, ?, ?);
            SELECT SCOPE_IDENTITY();
        """

        params = (
            data.get("TenLop"),
            data.get("ChuyenNganh"),
            data.get("HeDaoTao"),
            nam_hoc,
            hoc_ki
        )

        print("[DEBUG] SQL:", query.strip())
        print("[DEBUG] Params:", params)

        try:
            new_id = self.db.execute_and_get_id(query, params)
            print("[DEBUG] Returned ID:", new_id)
            if new_id:
                print(f"[INFO] Lớp '{data.get('TenLop')}' thêm thành công, ID = {new_id}")
                return new_id
            else:
                print(f"[ERROR] Không lấy được ID sau khi thêm lớp '{data.get('TenLop')}'")
                return None
        except Exception as e:
            print("[DB ERROR] add_class:", e)
            import traceback
            traceback.print_exc()
            return None

    def update_class(self, id_lop, data):
        """Cập nhật thông tin lớp học"""
        try:
            nam_hoc = int(data.get("NamHoc")) if data.get("NamHoc") else None
            hoc_ki = int(data.get("HocKi")) if data.get("HocKi") else None
        except ValueError:
            print("[ERROR] NamHoc hoặc HocKi không hợp lệ khi cập nhật:", data)
            return False

        query = """
            UPDATE LopHoc
            SET TenLop = ?, ChuyenNganh = ?, HeDaoTao = ?, NamHoc = ?, HocKi = ?
            WHERE ID_Lop = ?
        """
        params = (
            data.get("TenLop"),
            data.get("ChuyenNganh"),
            data.get("HeDaoTao"),
            nam_hoc,
            hoc_ki,
            id_lop
        )
        return self.db.execute(query, params)

    def delete_class(self, id_lop):
        """Xoá lớp học theo ID"""
        query = "DELETE FROM LopHoc WHERE ID_Lop = ?"
        return self.db.execute(query, (id_lop,))
