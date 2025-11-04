import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk
import datetime


class AttendanceView(tk.Frame):
    def __init__(self, parent, controller, face_model):
        super().__init__(parent)
        self.controller = controller
        self.face_model = face_model
        self.session_var = tk.StringVar()
        self.sessions = {}

        self.cap = None
        self.running = False
        self.video_loop_delay = 33  # ~30 FPS

        self.setup_ui()

    def setup_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ttk.Label(self, text="Chọn buổi học:").pack(anchor="w", padx=10, pady=5)

        self.session_combo = ttk.Combobox(self, textvariable=self.session_var, state="readonly")
        self.session_combo.pack(anchor="w", padx=10)
        self.session_combo.bind("<<ComboboxSelected>>", self.on_session_selected)

        self.session_info_label = tk.Label(self, text="", anchor="w", justify="left", font=("Arial", 10))
        self.session_info_label.pack(anchor="w", padx=10, pady=(0, 10))

        # Nút điểm danh và dừng điểm danh
        button_frame = tk.Frame(self)
        button_frame.pack(anchor="w", padx=10, pady=5)

        self.start_button = tk.Button(button_frame, text="Bắt đầu điểm danh", command=self.start_attendance)
        self.start_button.pack(side="left", padx=5)

        self.stop_button = tk.Button(button_frame, text="Dừng điểm danh", command=self.stop_attendance, state="disabled")
        self.stop_button.pack(side="left", padx=5)

        self.video_label = tk.Label(self)
        self.video_label.pack(padx=10, pady=10)

        self.tree = ttk.Treeview(self, columns=("mssv", "time", "status"), show="headings")
        self.tree.heading("mssv", text="Mã Sinh Viên")
        self.tree.heading("time", text="Thời gian")
        self.tree.heading("status", text="Trạng thái")
        self.tree.pack(fill="x", padx=10, pady=5)
        self.tree.bind("<<TreeviewSelect>>", self.on_select_attendance)

    def init_sessions(self):
        sessions = self.controller.load_sessions()
        self.sessions = {s["name"]: s for s in sessions}
        session_names = list(self.sessions.keys())

        self.session_combo.config(values=session_names)
        if session_names:
            self.session_var.set(session_names[0])
            self.on_session_selected()
        else:
            print("[DEBUG] Không có buổi học.")

    def on_session_selected(self, event=None):
        if self.running:
            messagebox.showwarning("Cảnh báo", "Đang điểm danh, không thể thay đổi buổi học!")
            # Reset combobox về buổi học hiện tại
            current_name = None
            for name, s in self.sessions.items():
                if s["id"] == self.controller.current_session_id:
                    current_name = name
                    break
            if current_name:
                self.session_var.set(current_name)
            return

        session_name = self.session_var.get()
        if session_name in self.sessions:
            self.set_selected_session(session_name)
            self.load_attendance_list()

    def set_selected_session(self, session_name):
        session = self.sessions.get(session_name)
        if not session:
            return

        self.controller.select_session(session["id"])

        info = (
            f"Mã: {session['id']} | Lớp: {session.get('class_name', '')} | Môn: {session.get('subject_name', '')}\n"
            f"Ngày: {session.get('date', '')} | Giờ: {session.get('start_time', '')} - {session.get('end_time', '')}"
        )
        self.session_info_label.config(text=info)

    def start_attendance(self):
        if not self.controller.current_session_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn buổi học trước khi bắt đầu điểm danh.")
            return

        if self.cap is None:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Lỗi", "Không kết nối được camera.")
                self.cap = None
                return

        self.running = True
        self.update_start_stop_button(is_running=True)
        self.video_loop()

    def stop_attendance(self):
        self.running = False
        self.update_start_stop_button(is_running=False)

        if self.cap:
            self.cap.release()
            self.cap = None

        self.video_label.config(image='')

    def video_loop(self):
        if not self.running or self.cap is None:
            return

        ret, frame = self.cap.read()
        if not ret:
            self.after(self.video_loop_delay, self.video_loop)
            return

        display_frame = frame.copy()

        embedding, face_frame = self.face_model.detect_and_get_embedding(frame)
        if face_frame is not None:
            display_frame = face_frame

        if embedding is not None:
            mssv, dist = self.face_model.recognize_face(embedding)
            if mssv and mssv not in self.controller.attendance_logged:
                print(f"[VIEW] Nhận diện MSSV: {mssv} (dist={dist:.2f})")
                success, time_marked = self.controller.mark_attendance(mssv, self.controller.current_session_id)
                if success:
                    self.controller.attendance_logged.add(mssv)
                    self.tree.insert("", "end", values=(mssv, time_marked.strftime('%H:%M:%S'), "P"))
                    print(f"[VIEW] ✅ MSSV {mssv} đã được điểm danh.")
                else:
                    print(f"[VIEW] ⚠️ Không thể điểm danh: {time_marked}")
            elif mssv:
                print(f"[VIEW] ⚠️ MSSV {mssv} đã điểm danh.")
            else:
                print("[VIEW] Không nhận diện được MSSV.")

        # Hiển thị camera
        img_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_rgb)
        imgtk = ImageTk.PhotoImage(image=img_pil)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)

        self.after(self.video_loop_delay, self.video_loop)

    def load_attendance_list(self):
        if not self.controller.current_session_id:
            return
        self.tree.delete(*self.tree.get_children())

        attendance_list = self.controller.attendance_model.get_attendance_by_session(self.controller.current_session_id)
        for record in attendance_list:
            code = record['student_code']
            time_att = record['time']
            status = record['status']
            time_str = time_att if isinstance(time_att, str) else time_att.strftime('%H:%M:%S')
            self.tree.insert("", "end", values=(code, time_str, status))

    def on_select_attendance(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        mssv = self.tree.item(selected[0])['values'][0]
        detail_data = self.controller.get_attendance_detail_by_mssv(mssv, self.controller.current_session_id)
        if detail_data:
            self.show_attendance_detail(detail_data)
        else:
            messagebox.showerror("Lỗi", "Không tìm thấy chi tiết điểm danh.")

    def show_attendance_detail(self, detail_data):
        self.controller.show_attendance_detail(detail_data)

    def show_message(self, message):
        messagebox.showinfo("Thông báo", message)

    def update_start_stop_button(self, is_running: bool):
        if is_running:
            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")
            self.session_combo.config(state="disabled")
        else:
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")
            self.session_combo.config(state="readonly")
