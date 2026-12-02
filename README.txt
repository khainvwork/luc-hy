HY WEBSITE V2.4 — BẢN KIỂM THỬ TRƯỚC TRIỂN KHAI

Không đưa riêng index.html lên hosting tĩnh: bản này cần máy chủ Python.
Cài Python 3 và chạy trong thư mục này:
  python -m pip install -r requirements.txt
macOS/Linux:
  export HY_ADMIN_PASSWORD='thay-bang-mat-khau-rieng-rat-manh'
  export HY_PUBLIC_ORIGIN='http://localhost:8080'
  python server.py
Windows PowerShell:
  $env:HY_ADMIN_PASSWORD='thay-bang-mat-khau-rieng-rat-manh'
  $env:HY_PUBLIC_ORIGIN='http://localhost:8080'
  python server.py
Trang khách: http://localhost:8080/
Trang quản trị: http://localhost:8080/admin
Tên đăng nhập mặc định: admin. Mật khẩu là biến môi trường đã đặt, không ghi trong mã nguồn.

Triển khai Internet: cần host chạy Python, HTTPS qua reverse proxy, giới hạn truy cập và tốc độ đăng nhập tại proxy; đặt HY_PUBLIC_ORIGIN là URL HTTPS chính thức (không có dấu / cuối), PORT theo host, HY_DATA_DIR là thư mục ổ đĩa bền vững. Không mở trực tiếp HTTP Basic Auth trên Internet không mã hóa. Không dùng filesystem tạm của hosting cho dữ liệu. Sao lưu thư mục data thường xuyên. Máy chủ Python kèm theo là bản nền để kiểm thử, cần kiểm thử giao diện và rà soát bảo mật trước khi công khai.
Dữ liệu seed.json là kho gốc từ HTML V2.3; các thay đổi chỉ từng lưu trong IndexedDB máy cũ chưa được nhập. data/state.json sẽ được tạo khi Admin lưu; ảnh tải thêm nằm trong data/images. Khách tải lại trang sẽ nhận dữ liệu mới. Không có đồng bộ đẩy tức thời vào tab đang mở.
HD/VA chưa có thời gian giao chính thức; chất liệu/kiểu in một số dòng chưa được cung cấp. Có thể sửa trong Admin. Ẩn 3 mẫu đầy tháng/mừng thọ, không xóa khỏi kho. Giá hiện theo mốc 300, phụ kiện tính riêng.
SEO: ảnh Open Graph lấy từ ảnh mẫu dập nổi, URL chính thức lấy từ HY_PUBLIC_ORIGIN. Chưa xác minh preview thực tế Zalo/Facebook. API đã thử đọc, từ chối truy cập không xác thực, ghi có xác thực và đọc lại thay đổi. Kiểm tra cú pháp JS đã đạt, kiểm thử trình duyệt tự động chưa thực hiện được do chính sách môi trường chặn truy cập localhost.
