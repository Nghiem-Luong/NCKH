# face_detector.py
#thuật toán haar cascade
import cv2

class FaceDetector:
    def __init__(self):
        self.detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    def detect_faces(self, frame):
        """
        Trả về danh sách toạ độ khuôn mặt (x, y, w, h)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) #chuyển về xám
        faces = self.detector.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5) #phát hiện mặt từ ảnh xám
        return faces
