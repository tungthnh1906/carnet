# Mô phỏng quản lý ô tô kết nối mạng
Chạy: `pip install -r requirements.txt` rồi `python app.py`, mở http://127.0.0.1:5000

- Nút: 3, 9, 17, 25. Chord dùng khóa 5 bit, chỉ đi theo successor.
- Thư mục phân cấp: Root → D1 (3, 9), D2 (17, 25).
- Số nút liên hệ: số nút khác nhau phải gửi đến, không tính nút đang hỏi (Hierarchical tính cả nút thư mục).
- Forwarding Pointers bắt đầu từ nút đăng ký ban đầu của xe.
- Dữ liệu lưu trong bộ nhớ, khởi động lại sẽ mất.
