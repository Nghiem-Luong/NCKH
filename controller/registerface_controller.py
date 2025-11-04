from face_recognition.face_embedding import FaceEmbedding
from model.face_model import FaceRecognitionModel
import time

class RegisterFaceController:
    def __init__(self, model, frame_provider):
        self.model = model
        self.face_embedder = FaceEmbedding()
        self.face_model = FaceRecognitionModel()
        self.frame_provider = frame_provider  # Nhận từ View
        self.captured_faces = []
        self.captured_embeddings = []

    # thu thập khuôn mặt khi ng dùng nhấn lưu
    def capture_faces(self, frame):
        faces = self.face_embedder.detect_faces(frame)
        return faces

    # sau khi thu thập hình ảnh sẽ gọi bedding của face_embedding
    def add_face(self, face_img):
        self.captured_faces.append(face_img)
        embedding = self.face_embedder.get_embedding(face_img) #trích xuất embedding từng khuôn mặt
        self.captured_embeddings.append(embedding)

    #sau khi trích xuất embedding thì lưu
    def save(self, student_id):
        self.captured_faces.clear()
        self.captured_embeddings.clear()
        captured_count = 0
        max_captures = 5
        attempts = 0
        max_attempts = 20
        #lặp để thu thập khuôn mặt
        while captured_count < max_captures and attempts < max_attempts:
            frame = self.frame_provider()
            if frame is None:
                attempts += 1
                continue
            faces = self.capture_faces(frame)
            if faces:
                for face in faces:
                    if captured_count < max_captures:
                        self.add_face(face)
                        captured_count += 1
            attempts += 1
            time.sleep(0.2)
        if not self.captured_faces or not self.captured_embeddings:
            return False, "Không thể thu được đủ khuôn mặt để lưu."
        self.face_model.save_face_and_embedding(student_id, self.captured_faces, self.captured_embeddings)
        self.captured_faces.clear()
        self.captured_embeddings.clear()
        return True, f"Đăng ký khuôn mặt cho sinh viên {student_id} thành công."

    def load_saved_faces(self):
        return self.face_model.load_all_faces()
#chuyển sang face_model để lưu ảnh và lưu embedding