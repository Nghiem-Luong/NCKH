# face_embedding.py
import cv2
from keras_facenet import FaceNet
import numpy as np

class FaceEmbedding:
    def __init__(self):
        # Sử dụng Haar Cascade để phát hiện khuôn mặt
        self.detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        self.embedder = FaceNet()

    def detect_faces(self, frame):
        """
        Phát hiện khuôn mặt trong ảnh sử dụng Haar Cascade.
        :param frame: Ảnh đầu vào (hình ảnh).
        :return: Danh sách các khuôn mặt đã phát hiện.
        """
        print("[INFO] Sử dụng Haar Cascade để phát hiện khuôn mặt")
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        detected = self.detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        faces = []
        for (x, y, w, h) in detected:
            face_img = frame[y:y + h, x:x + w] #cắt khuôn mặt
            faces.append(face_img) #thêm vào faces
        return faces

    def get_embedding(self, face_img):
        """
        Trích xuất embedding từ khuôn mặt.
        :param face_img: Ảnh khuôn mặt đầu vào.
        :return: Embedding của khuôn mặt.
        """
        face_rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        embedding = self.embedder.embeddings([face_rgb])
        return embedding[0]  # Trả về embedding của khuôn mặt
