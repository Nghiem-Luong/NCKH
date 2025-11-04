============================Hệ Thống Điểm Danh Bằng Nhận Diện Khuôn Mặt=================================

==================================Thành phần tổ chức của hệ thống=======================================
- Phần cứng:
+ Máy tính: thực hiện tất cả các tính toán liên quan đến nhận diện khuôn mặt và quản lý cơ sở dữ liệu.
+ Camera (sử dụng bằng DroidCam): dùng để thu thập hình ảnh khuôn mặt của sinh viên.
- Phần mềm: 
  + Module phát hiện khuôn mặt(Face_Detection):
      Mô hình Haar Cascade: Được sử dụng để phát hiện khuôn mặt trong ảnh hoặc video. Đây là phần đầu tiên trong quy trình nhận diện khuôn mặt.
      Chức năng:
        Nhận diện và xác định các khuôn mặt trong ảnh/video.
        Trả về các tọa độ (x, y, w, h) của khuôn mặt, từ đó xác định vị trí của khuôn mặt trong ảnh.
  + Module Nhận Diện Khuôn Mặt (Face Recognition)
      Mô hình FaceNet (hoặc các mô hình học sâu khác): Mô hình học sâu này được sử dụng để tạo ra vector nhúng (embeddings) của khuôn mặt, đại diện cho một khuôn mặt duy nhất trong không gian vector.
      Chức năng:
          Chuyển khuôn mặt đã phát hiện thành nhúng: Sau khi phát hiện khuôn mặt, mô hình FaceNet sẽ tạo ra một vector nhúng (embedding) duy nhất đại diện cho khuôn mặt đó.
          So sánh nhúng: Các nhúng khuôn mặt được so sánh với các nhúng trong cơ sở dữ liệu để xác định danh tính của sinh viên.
  + CSDL(Database)

================================Quy trình training của hệ thống========================================
- Đăng ký khuôn mặt:
    + Thu thập dữ liệu khuôn mặt: sử dụng camera để thu thập hình ảnh.
    + Xử lý ảnh: Chuyển ảnh sang ảnh xám sau đó căn chỉnh kích thước và chuẩn hóa.
    + Phát hiện khuôn mặt: Sử dụng Haar Cascade để phát hiện khuôn mặt trong mỗi bức ảnh thu thập được. Các khuôn mặt sẽ được cắt ra từ ảnh gốc, chỉ giữ lại vùng chứa khuôn mặt.
    + Xử lý nhúng khuôn mặt (Embedding): Sử dụng FaceNet: Sau khi khuôn mặt được phát hiện và cắt ra, ảnh khuôn mặt sẽ được đưa qua FaceNet để tạo ra một vector nhúng (embedding). 
    + lưu trữ nhúng
======Sau khi có khuôn mặt======
- Điểm danh:
    + Phát hiện khuôn mặt: Sử dụng Haar Cascade để phát hiện khuôn mặt trong mỗi bức ảnh thu thập được. Các khuôn mặt sẽ được cắt ra từ ảnh gốc, chỉ giữ lại vùng chứa khuôn mặt.
    + Tạo nhúng khuôn mặt: Sau khi phát hiện khuôn mặt, khuôn mặt sẽ được cắt ra từ ảnh gốc. Mỗi khuôn mặt sẽ được đưa qua FaceNet (hoặc mô hình học sâu khác) để tạo ra một vector nhúng đại diện cho khuôn mặt đó.
    + So sánh nhúng mới với cơ sở dữ liệu: Vị trí sử dụng FaceNet và so sánh nhúng nằm trong phương thức update_video() của lớp AttendanceView và recognize_face_from_embedding của lớp FaceRecognitionModel
    + Báo cáo, thống kê

================================Luồng hoạt động========================================
- Đăng ký khuôn mặt:
┌──────────────┐
│  Người dùng  │
│ (Nhấn "Lưu") │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  View (Tk)   │───► Lấy frame webcam
└──────┬───────┘
       ▼
┌────────────────────────┐
│ Controller (RegisterFaceController) │
│  - capture_faces()                 │
│  - add_face()                      │
│  - save()                          │
└──────┬─────────────────────────────┘
       ▼
┌─────────────────────┐
│ FaceEmbedding       │
│ - HaarCascade detect│
│ - FaceNet embedding │
└──────┬──────────────┘
       ▼
┌────────────────────────────┐
│ FaceRecognitionModel       │
│ - save_face_and_embedding()│
│ → lưu ảnh + embeddings.npy │
└────────────────────────────┘
- Điểm danh:
┌──────────────┐
│  Người dùng  │
│ (Nhấn "Điểm danh") │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  View (Tk)   │───► Lấy frame webcam
└──────┬───────┘
       ▼
┌───────────────────────────────┐
│ Controller (AttendanceController) │
│  - capture_frame()             │
│  - recognize_faces()           │
│  - mark_attendance()           │
└──────┬────────────────────────┘
       ▼
┌──────────────────────┐
│ FaceEmbedding        │
│  - HaarCascade detect│
│  - FaceNet embedding │
└──────┬───────────────┘
       ▼
┌─────────────────────────────┐
│ FaceRecognitionModel        │
│  - recognize_face()         │
│  - get_identity()           │
│  - update_attendance_log() │
│   → lưu attendance.csv      │
└─────────────────────────────┘

=======================CẦN CẢI THIỆN========================
Sử dụng facenet-pytorch hoặc deepface

