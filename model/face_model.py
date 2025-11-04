import cv2
import numpy as np
import os
from face_recognition.face_embedding import FaceEmbedding  # Đảm bảo đã import đúng

class FaceRecognitionModel:
    def __init__(self, db=None, faces_dir="faces"):
        """
        Khởi tạo model nhận diện khuôn mặt.
        Nếu truyền tham số db, sẽ tải dữ liệu embeddings từ SQL Server.
        Nếu không, sẽ tải từ thư mục faces_dir (cách làm cũ).
        """
        self.face_embedding = FaceEmbedding()
        self.known_embeddings = {}
        self.faces_dir = faces_dir
        self.db = db

        if db:
            print("[INFO] Đang tải dữ liệu khuôn mặt từ SQL Server...")
            self.load_known_faces_from_db()
        else:
            print("[INFO] Đang tải dữ liệu khuôn mặt từ thư mục...")
            self.load_known_faces(faces_dir)

    def detect_faces(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        detected_faces = self.face_embedding.detector.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

        faces = []
        boxes = []
        for (x, y, w, h) in detected_faces:
            face_img = frame[y:y + h, x:x + w]
            faces.append(face_img)
            boxes.append((x, y, w, h))
        return faces, boxes

    def save_face_and_embedding(self, student_id, face_images, embeddings):
        student_folder = os.path.join(self.faces_dir, str(student_id))
        os.makedirs(student_folder, exist_ok=True)

        for idx, img in enumerate(face_images):
            img_path = os.path.join(student_folder, f"{idx}.jpg")
            cv2.imwrite(img_path, img)

        embeddings_array = np.array(embeddings)
        np.save(os.path.join(student_folder, "embeddings.npy"), embeddings_array)

        self.known_embeddings[str(student_id)] = embeddings_array
        print(f"[INFO] Đã lưu {len(face_images)} ảnh và embeddings cho sinh viên {student_id}")
        return True, f"Đã lưu {len(face_images)} ảnh và embeddings cho sinh viên {student_id}"

    def load_known_faces(self, faces_dir):
        if not os.path.exists(faces_dir):
            print(f"[WARNING] Folder '{faces_dir}' không tồn tại!")
            return
        for student_id in os.listdir(faces_dir):
            folder = os.path.join(faces_dir, student_id)
            emb_path = os.path.join(folder, "embeddings.npy")
            if os.path.exists(emb_path):
                embeddings = np.load(emb_path)
                print(f"[INFO] Loaded embeddings for {student_id}, shape: {embeddings.shape}")
                self.known_embeddings[str(student_id)] = embeddings
            else:
                print(f"[WARNING] Không tìm thấy embeddings.npy cho {student_id}")

    def load_known_faces_from_db(self):
        """
        Tải embeddings khuôn mặt từ bảng FaceData trong SQL Server.
        Giả sử bảng FaceData có 2 cột: MSSV (string), Embedding (string dạng CSV float).
        """
        query = "SELECT MSSV, Embedding FROM FaceData"
        try:
            rows, _ = self.db.fetch_all(query)
            temp_embeddings = {}
            for mssv, emb_str in rows:
                try:
                    # Chuyển chuỗi CSV thành numpy array float32
                    embedding = np.array(list(map(float, emb_str.split(','))), dtype=np.float32)
                    if mssv not in temp_embeddings:
                        temp_embeddings[mssv] = []
                    temp_embeddings[mssv].append(embedding)
                except Exception as e:
                    print(f"[ERROR] Không đọc được embedding của {mssv}: {e}")

            # Gom các embedding thành mảng 2D (n_samples x emb_dim)
            for mssv, emb_list in temp_embeddings.items():
                self.known_embeddings[mssv] = np.vstack(emb_list)

            print(f"[INFO] Đã tải {len(self.known_embeddings)} sinh viên có dữ liệu khuôn mặt từ SQL Server.")
        except Exception as e:
            print(f"[DB ERROR] load_known_faces_from_db: {e}")

    def detect_and_get_embedding(self, frame):
        faces, boxes = self.detect_faces(frame)
        if len(faces) == 0:
            return None, None
        embedding = self.face_embedding.get_embedding(faces[0])
        for (x, y, w, h) in boxes:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        return embedding, frame

    def recognize_face(self, embedding, threshold=0.8):
        if embedding is None or len(self.known_embeddings) == 0:
            return None, None

        min_dist = float('inf')
        identity = None
        for student_id, embeddings in self.known_embeddings.items():
            dists = np.linalg.norm(embeddings - embedding, axis=1)
            dist = dists.min()
            if dist < min_dist:
                min_dist = dist
                identity = student_id

        if min_dist < threshold:
            return identity, min_dist
        else:
            return None, None

    def identify_student(self, camera_id=0):
        print("[INFO] Mở webcam để nhận diện khuôn mặt...")

        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            print("[ERROR] Không thể mở webcam.")
            return None

        ret, frame = cap.read()
        cap.release()

        if not ret:
            print("[ERROR] Không thể đọc frame từ webcam.")
            return None

        embedding, frame_with_box = self.detect_and_get_embedding(frame)
        if embedding is None:
            print("[WARNING] Không phát hiện khuôn mặt.")
            return None

        student_id, distance = self.recognize_face(embedding)
        if student_id:
            print(f"[SUCCESS] Nhận diện thành công: MSSV = {student_id}, khoảng cách = {distance:.4f}")
            return student_id
        else:
            print("[INFO] Không nhận diện được khuôn mặt.")
            return None
