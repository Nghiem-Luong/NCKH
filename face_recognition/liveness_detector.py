import os
import cv2
import dlib
import time
import numpy as np
from scipy.spatial import distance as dist
from imutils import face_utils

# Tính EAR (Eye Aspect Ratio)
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

# Kiểm tra nháy mắt để xác thực người thật
def verify_liveness_dlib(camera_id=0, timeout=10, ear_threshold=0.22):
    print("[Liveness] Đang xác minh người thật bằng nháy mắt...")

    # Đường dẫn đến file landmarks
    predictor_path = os.path.join(os.path.dirname(__file__), "shape_predictor_68_face_landmarks.dat")

    if not os.path.exists(predictor_path):
        raise FileNotFoundError(f"Không tìm thấy file: {predictor_path}\n"
                                f"Vui lòng tải từ: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")

    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor(predictor_path)

    (lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
    (rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print("[ERROR] Không mở được camera.")
        return False

    start_time = time.time()
    blink_detected = False

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Không đọc được frame từ camera.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rects = detector(gray, 0)

        for rect in rects:
            shape = predictor(gray, rect)
            shape = face_utils.shape_to_np(shape)

            leftEye = shape[lStart:lEnd]
            rightEye = shape[rStart:rEnd]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)

            ear = (leftEAR + rightEAR) / 2.0

            # Nếu mắt nhắm (EAR < ngưỡng), coi là đã nháy mắt
            if ear < ear_threshold:
                blink_detected = True

            cv2.putText(frame, f"EAR: {ear:.2f}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            if blink_detected:
                cv2.putText(frame, "✅ NGƯỜI THẬT", (10, 70),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            else:
                cv2.putText(frame, "👁️ CHỜ NHÁY MẮT...", (10, 70),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

        cv2.imshow("Liveness Detection (Dlib)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("[INFO] Người dùng thoát kiểm tra.")
            break

        # Dừng nếu phát hiện nháy mắt hoặc quá thời gian
        if blink_detected or (time.time() - start_time > timeout):
            break

    cap.release()
    cv2.destroyAllWindows()

    print(f"[RESULT] Blink detected: {blink_detected}")
    return blink_detected
