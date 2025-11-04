from model.subject_model import SubjectModel

class SubjectController:
    def __init__(self, view):
        self.view = view
        self.model = SubjectModel()

        # ID giả định để load dữ liệu ban đầu cho giảng viên và sinh viên
        self.id_giangvien = 1
        self.id_sinhvien = 1

        # Load dữ liệu ban đầu cho cả 3 tab
        self.load_all()

    def load_all(self):
        """Load dữ liệu cho tất cả các tab."""
        self.load_common_subjects()
        self.load_subjects_by_giangvien(self.id_giangvien)
        self.load_students()
        self.load_subjects_by_sinhvien(self.id_sinhvien)

    # --- Môn học chung ---
    def load_common_subjects(self):
        subjects = self.model.get_all_subjects()
        if self.view and hasattr(self.view, "display_common_subjects"):
            self.view.display_common_subjects(subjects)

    def add_subject(self):
        if not self.view:
            return
        data = self.view.tab_common.get_form_data()
        if not data.get("TenMonHoc"):
            self.view.tab_common.show_message("Vui lòng nhập tên môn học.")
            return
        lop_tin_chi = data.get("LopTinChi")
        if not lop_tin_chi or not lop_tin_chi.strip():
            self.view.tab_common.show_message("Vui lòng nhập lớp tín chỉ.")
            return
        self.model.add_subject(data)
        self.view.tab_common.show_message("Thêm môn học thành công!")
        self.load_common_subjects()
        self.view.tab_common.clear_form()

    def update_subject(self):
        if not self.view:
            return
        subject_id = self.view.tab_common.get_selected_subject_id()
        if not subject_id:
            self.view.tab_common.show_message("Vui lòng chọn môn học để sửa.")
            return
        data = self.view.tab_common.get_form_data()
        if not data.get("TenMonHoc"):
            self.view.tab_common.show_message("Vui lòng nhập tên môn học.")
            return
        lop_tin_chi = data.get("LopTinChi")
        if not lop_tin_chi or not lop_tin_chi.strip():
            self.view.tab_common.show_message("Vui lòng nhập lớp tín chỉ.")
            return
        self.model.update_subject(subject_id, data)
        self.view.tab_common.show_message("Cập nhật môn học thành công.")
        self.load_common_subjects()

    def delete_subject(self):
        if not self.view:
            return
        subject_id = self.view.tab_common.get_selected_subject_id()
        if not subject_id:
            self.view.tab_common.show_message("Vui lòng chọn môn học để xoá.")
            return
        self.model.delete_subject(subject_id)
        self.view.tab_common.show_message("Xoá môn học thành công.")
        self.load_common_subjects()
        self.view.tab_common.clear_form()

    # --- Môn học giảng viên ---
    def load_subjects_by_giangvien(self, id_gv):
        subjects = self.model.get_subjects_by_giangvien_with_name(id_gv)
        if self.view and hasattr(self.view, "display_gv_subjects"):
            self.view.display_gv_subjects(subjects)

    def assign_subject_to_giangvien(self, id_gv, id_monhoc):
        if not self.model.subject_exists(id_monhoc):
            if self.view and hasattr(self.view, "tab_gv"):
                self.view.tab_gv.show_message(f"Môn học ID {id_monhoc} không tồn tại.")
            return
        self.model.assign_subject_to_giangvien(id_gv, id_monhoc)
        if self.view and hasattr(self.view, 'tab_gv'):
            self.view.tab_gv.show_message("Gán môn học cho giảng viên thành công!")
        self.load_subjects_by_giangvien(id_gv)

    # --- Môn học sinh viên ---
    def load_subjects_by_sinhvien(self, id_sv):
        subjects = self.model.get_subjects_by_sinhvien(id_sv)
        if self.view and hasattr(self.view, "display_sv_subjects"):
            self.view.display_sv_subjects(subjects)

    def load_students(self):
        """Load danh sách sinh viên để hiển thị trong tab đăng ký."""
        students = self.model.get_all_students()
        if self.view and hasattr(self.view.tab_sv, "display_students"):
            self.view.tab_sv.display_students(students)

    def register_students_to_subject(self, student_ids, subject_id):
        if not self.model.subject_exists(subject_id):
            if self.view and hasattr(self.view, "tab_sv"):
                self.view.tab_sv.show_message(f"Lớp tín chỉ ID {subject_id} không tồn tại.")
            return
        failed_ids = []
        for sid in student_ids:
            if not self.model.student_exists(sid):
                failed_ids.append(sid)
                continue
            self.model.assign_subject_to_sinhvien(sid, subject_id)
        if failed_ids:
            self.view.tab_sv.show_message(f"Không tìm thấy sinh viên với ID: {failed_ids}")
        else:
            self.view.tab_sv.show_message("Đăng ký sinh viên vào lớp tín chỉ thành công!")
        # ✅ Cập nhật lại danh sách môn học đã đăng ký cho sinh viên đầu tiên vừa chọn
        if student_ids:
            self.load_subjects_by_sinhvien(student_ids[0])

    def load_students_in_subject(self, subject_id):
        if not self.model.subject_exists(subject_id):
            if self.view and hasattr(self.view.tab_sv, "show_message"):
                self.view.tab_sv.show_message(f"Môn học ID {subject_id} không tồn tại.")
            return
        students = self.model.get_students_by_subject(subject_id)
        if self.view and hasattr(self.view.tab_sv, "display_students_in_subject"):
            self.view.tab_sv.display_students_in_subject(students)

    def load_all_subjects_gv(self):
        # Giả sử model có hàm lấy tất cả môn học giảng viên
        subjects = self.model.get_all_subjects_giangvien()
        # Gọi view hiển thị
        self.view.display_gv_subjects(subjects)

    def load_all_students_and_subjects_sv(self):
        students = self.model.get_all_students()
        subjects = self.model.get_all_subjects()
        self.view.display_students(students)
        self.view.display_sv_subjects(subjects)
