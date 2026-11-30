# Video Demo — NovelStudio (Nhóm 4 · PROG2008)

- **Học phần:** Phát triển ứng dụng Web (`PROG2008`) — Trường Đại học CMC
- **Đề tài:** Nền tảng quản lý sáng tác truyện (**NovelStudio**)
- **Nhóm thực hiện:** Nhóm 4 (Tạ Hoàng Hải — `BIT250125`, Hoàng Thiên Bảo — `BIT250044`, Nguyễn Xuân Bách — `BIT250037`)

## Liên kết xem Video Demo

- **Liên kết Google Drive:** *(Đang cập nhật — nhóm sẽ dán link Google Drive chế độ "Bất kỳ ai có đường liên kết đều xem được" vào đây sau khi hoàn tất quay dựng)*

## Nội dung trình bày dự kiến trong Video Demo (8 phút)

| Mốc thời gian | Phân đoạn | Nội dung chính |
|---|---|---|
| `00:00–00:30` | Giới thiệu đề tài | Giới thiệu nhóm, bài toán quản lý sáng tác truyện và tổng quan giao diện NovelStudio |
| `00:30–01:25` | Tài khoản & Xác thực | Đăng ký với mã OTP 4 số qua Mailpit, đăng nhập và cập nhật bút danh trong hồ sơ |
| `01:25–02:15` | CRUD tác phẩm & Validation | Tạo tác phẩm mới, kiểm tra ràng buộc đầu vào, chỉnh sửa thông tin và lưu xuống PostgreSQL |
| `02:15–03:10` | Tìm kiếm, Lọc, Phân trang & Thống kê | Tìm kiếm từ khóa, trạng thái rỗng, lọc đa tiêu chí, phân trang 10 mục/trang và biểu đồ Chart.js |
| `03:10–04:55` | Kiểm soát phiên bản (V1/V2) & Xuất bản | Lưu V1 và V2, xuất bản chọn lọc V1, bật công khai và kiểm chứng Khách chỉ đọc đúng V1 |
| `04:55–05:40` | Responsive & Bình luận 1 cấp | Kiểm tra giao diện điện thoại `390px`, gửi bình luận theo chương và kiểm tra góc nhìn Khách |
| `05:40–06:25` | Phân quyền Admin, Xóa & Đăng xuất | Xem danh sách tài khoản với vai trò `Admin`, xóa tác phẩm thử và kiểm tra chặn truy cập sau đăng xuất |
| `06:25–07:35` | Kiến trúc, CSDL & Triển khai | Đối chiếu kiến trúc Nginx → Identity/Studio → PostgreSQL (8 bảng), REST API và Docker Compose |
| `07:35–08:00` | Tổng kết | Tổng kết kết quả kiểm thử (`16 PASS, 0 FAIL, 1 NOT RUN` trên `localhost`) |
