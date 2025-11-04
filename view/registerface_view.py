import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import cv2
from controller.registerface_controller import RegisterFaceController

class RegisterFaceView(tk.Frame):
    def __init__(self, parent, model_class):
        super().__init__(parent)
        self.configure(padx=30, pady=30, bg="#f9f9fb")

        # Khởi tạo camera
        self.cap = cv2.VideoCapture(1)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        def get_frame():
            ret, frame = self.cap.read()
            return frame if ret else None

        self.controller = RegisterFaceController(model_class, get_frame)

        self.student_id_var = tk.StringVar()

        # Tiêu đề
        title = tk.Label(
            self, text="Đăng ký Khuôn mặt Sinh viên", font=("Segoe UI", 18, "bold"),
            bg="#f9f9fb", fg="#333"
        )
        title.pack(pady=(0, 20))

        # Frame nhập mã sinh viên
        form_frame = tk.Frame(self, bg="#f9f9fb")
        form_frame.pack(pady=10, fill="x")

        tk.Label(form_frame, text="Mã sinh viên:", font=("Segoe UI", 14), bg="#f9f9fb").pack(anchor="w", pady=5)
        self.entry_student_id = tk.Entry(form_frame, textvariable=self.student_id_var, font=("Segoe UI", 14), width=30, relief="solid", bd=1)
        self.entry_student_id.pack(pady=5)

        # Label video với viền
        self.video_label = tk.Label(self, bg="black", relief="sunken", bd=2)
        self.video_label.pack(pady=15)

        # Nút lưu
        save_btn = tk.Button(
            self, text="Lưu khuôn mặt", font=("Segoe UI", 14, "bold"),
            bg="#1976d2", fg="white", activebackground="#1565c0",
            activeforeground="white", cursor="hand2", width=20,
            command=self.save_faces
        )
        save_btn.pack(pady=15)

        self.update_video()

    def set_controller(self, controller):
        """Phương thức set controller cho view"""
        self.controller = controller

    def update_video(self):
        """Cập nhật hình ảnh từ webcam vào label video"""
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        self.after(30, self.update_video)

    def save_faces(self):
        """Lưu khuôn mặt khi người dùng nhấn nút"""
        student_id = self.student_id_var.get().strip()
        if not student_id:
            messagebox.showerror("Lỗi", "Vui lòng nhập mã sinh viên")
            return
        success, msg = self.controller.save(student_id)
        if success:
            messagebox.showinfo("Thành công", msg)
        else:
            messagebox.showerror("Lỗi", msg)
