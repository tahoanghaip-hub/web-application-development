# NovelStudio

NovelStudio là không gian viết tiểu thuyết cá nhân trên Windows. Tác giả quản lý tác phẩm, chương và lịch sử bản thảo ở Trạm Sáng Tác. Khách đọc các phiên bản tác giả đã chọn xuất bản. Trang Thống kê tổng hợp dữ liệu của tài khoản đang đăng nhập.

## Sản phẩm bàn giao cuối kỳ (PROG2008 — Nhóm 4)

- **Giảng viên hướng dẫn:** Ngô Việt Anh · **Nhóm thực hiện:** Nhóm 4 (Tạ Hoàng Hải — `BIT250125`, Hoàng Thiên Bảo — `BIT250044`, Nguyễn Xuân Bách — `BIT250037`)

| STT | Sản phẩm (Rubric) | Nội dung & Liên kết trực tiếp |
|---:|---|---|
| 1 | **Source code** | Toàn bộ mã nguồn Frontend & Backend trực tiếp tại kho lưu trữ này (`frontend/`, `services/`, `gateway/`, `compose.yaml`, `.env.example`) |
| 2 | **Database & dữ liệu mẫu** | [ops/init.sql](ops/init.sql), migrations (`services/identity/migrations/`, `services/studio/migrations/`), script nạp dữ liệu demo [ops/Seed-Demo.ps1](ops/Seed-Demo.ps1) / [tests/seed_demo.py](tests/seed_demo.py), dữ liệu mẫu [examples/legacy-demo.json](examples/legacy-demo.json) |
| 3 | **Báo cáo cuối kỳ** | [Báo cáo PDF (xem trực tiếp)](submission/Bao_cao_cuoi_ky_NovelStudio_Nhom_4.pdf) · [Báo cáo Word (.docx)](submission/Bao_cao_cuoi_ky_NovelStudio_Nhom_4.docx) |
| 4 | **Tài liệu hướng dẫn** | [Hướng dẫn cài đặt & sử dụng (PDF)](submission/Huong_dan_cai_dat_va_su_dung_NovelStudio.pdf) và hướng dẫn chi tiết bên dưới |
| 5 | **Slide thuyết trình** | [Slide thuyết trình (.pptx)](submission/Slide_thuyet_trinh_NovelStudio_Nhom_4.pptx) |
| 6 | **Video demo** | [Xem trên Google Drive](https://drive.google.com/drive/folders/1HTVkTfyKD8m_Jn5MhCqfF1N6qpFYOxgY?usp=sharing) · [Chi tiết & mốc thời gian](submission/VIDEO_DEMO.md) |

## Khởi động từ máy mới (ứng dụng chính)

### Yêu cầu môi trường

- **Docker Desktop** (bật Linux containers và khởi động Docker Engine; lần build đầu cần Internet để tải image nền, gói Python và thư viện giao diện).
- **PowerShell** (có sẵn trên Windows) để chạy các script cấu hình và vận hành trong `ops/`.
- **Python 3** (khuyến nghị 3.12+, gọi qua `py` trên Windows) nếu cần chạy script nạp dữ liệu demo (`ops/Seed-Demo.ps1` / `tests/seed_demo.py`) hoặc bộ kiểm thử tự động (`tests/`).
- Tất cả trang web, phông chữ, biểu đồ và API sau khi build được phục vụ cùng origin qua Nginx gateway.

Nếu PowerShell báo không tìm thấy `docker`, kiểm tra Docker Desktop đã được cài, sau đó mở một PowerShell mới. Nếu chọn WSL 2 và Windows báo thiếu WSL, mở PowerShell với quyền quản trị và chạy `wsl --install --no-distribution`. Khởi động lại nếu Windows yêu cầu, rồi cài và mở Docker Desktop. Đợi `docker version` hiển thị cả Client và Server trước khi chạy Compose. [Cài Docker Desktop trên Windows](https://docs.docker.com/desktop/setup/install/windows-install/) · [Lệnh WSL](https://learn.microsoft.com/windows/wsl/reference)

Mở PowerShell tại thư mục gốc chứa `compose.yaml` (sau khi chạy `git clone https://github.com/tahoanghaip-hub/web-application-development.git` hoặc giải nén mã nguồn tải từ GitHub) và chạy lần lượt các lệnh sau:

```powershell
docker version
docker compose version
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\ops\New-Environment.ps1
docker compose config --quiet
docker compose --profile mailpit up -d --build --wait
docker compose ps
Start-Process http://127.0.0.1:8080
Start-Process http://127.0.0.1:8025
```

- **Trang web chính:** `http://127.0.0.1:8080`
- **Mailpit (hộp thư kiểm thử OTP đăng ký):** `http://127.0.0.1:8025`

Lệnh `ops/New-Environment.ps1` dùng lại `.env` nếu file đã tồn tại. Với máy mới hoặc thư mục giải nén mới, lệnh sao chép `.env.example` sang `.env` và tự sinh ba mật khẩu PostgreSQL (`POSTGRES_PASSWORD`, `IDENTITY_DB_PASSWORD`, `STUDIO_DB_PASSWORD`) cùng khóa `VERIFICATION_HMAC_KEY` ngẫu nhiên độc lập. Bạn cũng có thể sao chép `.env.example` thành `.env` rồi tự điền các giá trị giữ chỗ này (tuyệt đối không đưa `.env` thật lên Git). Volume PostgreSQL mới được khởi tạo bằng `ops/init.sql`, và mỗi dịch vụ API tự chạy Alembic migration trước khi nhận yêu cầu. Sau khi đã có volume, nếu đổi mật khẩu trong PostgreSQL thì phải đổi đồng bộ trong `.env`.

## Dựng và nạp dữ liệu mẫu cho môi trường demo riêng

Nếu muốn dựng nhanh một môi trường trình chiếu tách biệt hoàn toàn với dữ liệu mẫu (10 truyện công khai, 7 truyện riêng tư để kiểm thử phân trang, 3 tài khoản tác giả và 1 tài khoản admin) mà không ảnh hưởng đến project chính ở cổng `8080`, chạy script `ops/Seed-Demo.ps1` (yêu cầu có Docker và Python 3):

```powershell
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\ops\Seed-Demo.ps1
```

- **Project Compose riêng:** `novelstudio-qa-demo` (cấu hình lưu tại `.env.demo`, volume riêng `novelstudio-qa-demo_pgdata`, an toàn khi chạy lại nhiều lần — không nhân đôi dữ liệu).
- **Cổng truy cập môi trường demo:**
  - **Ứng dụng web NovelStudio:** `http://127.0.0.1:18083` (`http://127.0.0.1:18083/index.html`)
  - **Mailpit (xem OTP đăng ký):** `http://127.0.0.1:28083`
- **Xác nhận seed thành công:**
  1. Script `ops/Seed-Demo.ps1` kết thúc với mã thoát `0`, log in ra `PASS guest sees all 10 demo novels ...`, `PASS after pagination: public=10, author totals=[11, 3, 3]`, `account demo-admin: ... (users=4)`, cùng 2 dòng địa chỉ `Home page` và `Mailpit`.
  2. Mở `http://127.0.0.1:18083/index.html` thấy đủ 10 truyện công khai; đọc *Con đò sông Hương Mộng* thấy chương *Chuyến đò sương* (chương riêng tư bị ẩn) và *Lữ khách trong gương* chỉ hiện bản đã xuất bản (không lộ *BẢN NHÁP MỚI*).
  3. Mở `http://127.0.0.1:28083` thấy giao diện Mailpit chứa các email OTP xác minh tài khoản demo.
- **Tài khoản mẫu và nơi lấy mật khẩu (không ghi mật khẩu trong README):**
  - Toàn bộ mật khẩu ngẫu nhiên của môi trường demo được script sinh cục bộ trong file `.env.demo` (nằm cạnh `compose.yaml`, đã được `.gitignore` loại trừ). Mở `.env.demo` để lấy giá trị các biến mật khẩu tương ứng:

| Vai trò | Tên đăng nhập | Email đăng nhập | Bút danh | Biến chứa mật khẩu trong `.env.demo` |
|---|---|---|---|---|
| Author | `demo-minhanh` | `demo-minhanh@example.com` | Minh Anh | `DEMO_PASSWORD_1` |
| Author | `demo-quanghuy` | `demo-quanghuy@example.com` | Quang Huy | `DEMO_PASSWORD_2` |
| Author | `demo-thuytien` | `demo-thuytien@example.com` | Thủy Tiên | `DEMO_PASSWORD_3` |
| Admin | `demo-admin` | — *(dùng tên đăng nhập)* | `demo-admin` | `DEMO_ADMIN_PASSWORD` |

- Để xóa hoàn toàn project demo và volume dữ liệu mẫu của nó (chỉ ảnh hưởng `novelstudio-qa-demo`):

```powershell
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\ops\Seed-Demo.ps1 -Reset
```

## Email xác minh đăng ký

Khi nâng cấp checkout đã có `.env`, thêm `VERIFICATION_HMAC_KEY` vào file đó. Dùng một khóa ngẫu nhiên riêng cho mỗi môi trường, ví dụ tạo bằng `python -c "import secrets; print(secrets.token_hex(32))"`. Thay khóa sẽ làm mất hiệu lực các mã đang chờ.

- **Máy phát triển** dùng cấu hình SMTP trong `.env.example` và profile `mailpit` như lệnh khởi động ở trên. Mở hộp thư tại `http://127.0.0.1:8025`. Biến `MAILPIT_PORT` chọn cổng giao diện. SMTP của Mailpit chỉ dùng bên trong Docker.
- **Máy gửi thư thật** điền `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM`, `SMTP_USERNAME` và `SMTP_PASSWORD` theo nhà cung cấp trong `.env`. Chọn `SMTP_SECURITY=starttls` (thường là cổng 587) hoặc `ssl` (thường là 465), rồi chạy `docker compose up -d --build --wait`. Chế độ `plain` dành cho Mailpit.
- Mã gồm bốn chữ số, có hiệu lực năm phút. Có thể gửi lại sau 60 giây. Các yêu cầu dùng cùng email chia sẻ hạn mức năm lần nhập sai trong cửa sổ 15 phút. Gửi lại thành công thay thế mã cũ.

## Viết, xuất bản và quản trị

1. Mở **Trạm Sáng Tác → Đăng nhập để mở không gian cá nhân**. Chọn **Đăng ký**, điền tên đăng nhập, email và mật khẩu, rồi chọn **Gửi mã xác nhận**. Nhập mã từ email. Sau khi xác minh, đăng nhập bằng email hoặc tên đăng nhập và mật khẩu. Tài khoản cũ tiếp tục dùng tên đăng nhập. Menu tài khoản cho phép đổi bút danh và đăng xuất.
2. Chọn **Thêm tác phẩm**, nhập thông tin và hạn hoàn thành. Mở nút hình ngòi bút ở hàng vừa tạo, thêm chương, soạn nội dung và chọn **Lưu phiên bản**. Có thể lọc danh sách theo từ khóa, trạng thái, mức ưu tiên và chuyển trang.
3. Chờ thông báo **Đã lưu phiên bản**. Nếu mất kết nối, giữ tab mở và bấm lưu lại. Nếu phiên đã hết hạn, đăng nhập lại cùng tài khoản trong menu rồi thử lưu. Bản đang gõ nằm trong bộ nhớ tab cho đến khi server xác nhận. Tải lại hoặc đóng tab có thể làm mất phần chưa lưu.
4. Chọn **Khôi phục** ở một bản cũ để tạo bản mới từ nội dung đó. Chọn **Xuất bản** ở phiên bản muốn chia sẻ. Tên chương, thông tin tác phẩm tại thời điểm xuất bản và nội dung bản được chọn sẽ xuất hiện ở trang chủ. Mỗi chương có tối đa một bản công khai. Muốn thu hồi, chọn **Gỡ chương công khai**. Đánh dấu tác phẩm hoàn thành chỉ cập nhật tiến độ.
5. Mở **Thống kê** để xem số tác phẩm, chương, phiên bản, tỷ lệ hoàn thành và phân bố ưu tiên.

Tạo một tài khoản Admin mới bằng lệnh tương tác sau. Mật khẩu được nhập ẩn.

```powershell
docker compose exec identity python -m app.admin
```

Admin đăng nhập rồi mở **Tài khoản → Danh sách tài khoản**. Thư viện bản thảo của Admin cũng chịu cùng điều kiện sở hữu như Author.

## Chuyển thư viện localStorage cũ

Mở đúng trình duyệt, hồ sơ, giao thức, host và cổng đã dùng với bản tĩnh. Ở dashboard cũ, bấm **Xuất JSON**. Nếu phiên bản mới chạy ngay trên origin cũ, dashboard có nút **Xuất JSON từ thư viện cũ trên trình duyệt này** khi tìm thấy khóa `novelStudio_data`. Nút này tải nguyên chuỗi đang lưu. Thao tác xuất có thể thực hiện trước khi đăng nhập. Ví dụ, `localhost:5500` và `127.0.0.1:8080` là hai origin khác nhau.

Giữ nguyên file nguồn để đối chiếu. Đăng nhập trên máy chủ mới, chọn **Nhập JSON**, rồi mở chương đối chiếu nội dung, số phiên bản và thời điểm. Dữ liệu được thêm vào thư viện hiện có và luôn bắt đầu ở chế độ riêng tư. Server cấp ID mới, giữ thứ tự chương, thứ tự lịch sử, nội dung, ghi chú và thời điểm. Giờ hiển thị phụ thuộc múi giờ người đọc. Cùng một bản sao lưu đã nhập vào cùng tài khoản sẽ trả về số tác phẩm thêm bằng 0, kể cả khi hai yêu cầu đến đồng thời. Bản sao khác nội dung được coi là lần nhập khác. Xóa toàn bộ thư viện cũng xóa dấu nhập của tài khoản. Gateway nhận tối đa 32 MiB mỗi yêu cầu.

Có thể dùng [file mẫu giả lập](examples/legacy-demo.json) để thử. Trang chủ và thư viện mới bắt đầu rỗng.

## Vận hành bằng PowerShell

```powershell
docker compose logs --tail 100 -f gateway identity studio db
docker compose stop
docker compose up -d --wait
docker compose exec identity alembic current
docker compose exec studio alembic current
docker compose run --rm identity alembic upgrade head
docker compose run --rm studio alembic upgrade head
docker compose up -d --build --no-deps studio
docker compose restart identity
docker compose down
```

Chạy migration khi service tương ứng đang dừng hoặc trong thời gian bảo trì. `down` giữ volume PostgreSQL. Tùy chọn `down -v` xóa volume của project. GitHub chứa mã nguồn, migrations và dữ liệu mẫu. Dữ liệu tác phẩm, tài khoản và phiên thật nằm trong volume `pgdata` của project trên máy chủ. Bản sao lưu nằm ở nơi chủ máy lưu trữ.

### Sao lưu và diễn tập phục hồi

Trong cửa sổ bảo trì, dừng gateway để ngăn yêu cầu mới, chờ các thao tác đang lưu hoàn tất rồi chạy script. Hai file định dạng custom của PostgreSQL được sao chép bằng `docker compose cp` để giữ nguyên byte trên Windows PowerShell. Manifest SHA-256 được ghi sau khi có đủ hai dump.

```powershell
docker compose stop gateway
try {
    powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\ops\Backup.ps1
    if ($LASTEXITCODE) { throw "Backup failed" }
} finally {
    docker compose start gateway
}
```

Mỗi lần sao lưu tạo một thư mục riêng ở `ops/backups/`. Giữ thêm bản sao ở thiết bị riêng. Nếu đã chạy với project name tùy chọn, truyền `-Project ten-project` cho Backup.ps1. Dump identity chứa hash mật khẩu và thông tin phiên, còn dump studio chứa toàn bộ bản thảo.

Thử phục hồi từ một cặp dump vào project mới với volume riêng. Thay đường dẫn dưới đây bằng thư mục vừa sao lưu.

```powershell
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\ops\Restore-Test.ps1 -Backup .\ops\backups\THU-MUC-VUA-TAO -Port 18080
```

Script kiểm tra cả hai checksum, tạo project tên ngẫu nhiên, khởi động riêng DB, restore bằng role sở hữu từng database rồi chạy migrations và gateway localhost. Các phiên được sao chép sẽ hết hiệu lực trong bản thử. Dùng cửa sổ riêng tư để đăng nhập lại, đối chiếu số liệu và mở một phiên bản cũ. Script in tên project và lệnh dừng để có thể kiểm tra lại sau này.

### Ba mức truy cập

| Phạm vi | Khi chủ máy muốn sử dụng |
|---|---|
| Máy chủ | Mặc định gateway bind `127.0.0.1:8080`. Mở `http://127.0.0.1:8080`. |
| LAN riêng | Đặt `GATEWAY_BIND` thành IPv4 LAN của máy chủ trong `.env`. Chạy `docker compose up -d gateway`. Chỉ khi cần, cho phép TCP cổng gateway trên firewall profile Private từ LocalSubnet. Thiết bị cùng mạng mở `http://IP-LAN:8080`. HTTP truyền thông tin đăng nhập không mã hóa, chỉ sử dụng mạng tin cậy. |
| Liên kết HTTPS tạm | Giữ `GATEWAY_BIND=127.0.0.1`, đặt `COOKIE_SECURE=true` rồi chạy `docker compose up -d identity gateway`. Khi muốn chia sẻ, chạy `cloudflared tunnel --url http://127.0.0.1:8080` trên máy chủ. Dùng URL HTTPS ngẫu nhiên do cloudflared in ra, kể cả khi chưa mua tên miền. |

Máy cá nhân cần bật, có kết nối tới người dùng và các container đang chạy. Tunnel cần Internet và tiến trình cloudflared hoạt động. Quick Tunnel phù hợp với demo, địa chỉ thay đổi khi mở phiên tunnel mới. Dừng bằng Ctrl+C. Khi trở lại localhost HTTP, đưa `COOKIE_SECURE` về `false` rồi tạo lại identity. Nếu đã bật LAN, đưa bind về localhost và tạo lại gateway để thu hẹp truy cập. PostgreSQL và hai API luôn ở mạng riêng Compose. [Hướng dẫn Quick Tunnels của Cloudflare](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)

## Kiểm chứng và tài liệu

Để chạy lại kiểm thử trên một project thử với volume mới, dùng cổng localhost riêng. Các bài thử tạo tài khoản giả. Bài API chờ hơn sáu phút để kiểm tra hạn gửi lại và hạn dùng mã theo đồng hồ thật. Có thể đặt thêm `TEST_LEGACY_USERNAME` và `TEST_LEGACY_PASSWORD` của tài khoản thử đã tồn tại ở migration 0001, với tên đăng nhập dạng email, để kiểm tra cả xung đột định danh sau nâng cấp.

```powershell
# Chạy trong cửa sổ PowerShell riêng cho kiểm thử
foreach ($key in 'POSTGRES_PASSWORD','IDENTITY_DB_PASSWORD','STUDIO_DB_PASSWORD','VERIFICATION_HMAC_KEY') {
    [Environment]::SetEnvironmentVariable($key, (py -c "import secrets; print(secrets.token_hex(32))"), 'Process')
}
$env:GATEWAY_PORT = '18081'
$env:GATEWAY_BIND = '127.0.0.1'
$env:MAILPIT_PORT = '18025'
$env:MAILPIT_URL = 'http://127.0.0.1:18025'
$env:TEST_URL = 'http://127.0.0.1:18081'
docker compose --env-file .env.example --profile mailpit -p novelstudio-qa up -d --build --wait
py tests/api_smoke.py
# Bài thử UI dùng Chrome đã cài trên Windows và Python Playwright
py -m venv .venv
.\.venv\Scripts\python -m pip install playwright
.\.venv\Scripts\python tests/browser_smoke.py
# Dọn project và volume chứa dữ liệu giả vừa tạo
docker compose --env-file .env.example --profile mailpit -p novelstudio-qa down -v
```

Tài liệu thiết kế (Use Case, kiến trúc, ERD 8 bảng, API) và kết quả kiểm thử bản chốt nằm tại [Báo cáo cuối kỳ (PDF)](submission/Bao_cao_cuoi_ky_NovelStudio_Nhom_4.pdf). Các tệp trong `docs/` (gồm [full-stack.md](docs/full-stack.md), [verification.md](docs/verification.md) và các báo cáo frontend giai đoạn đầu) được giữ lại làm tài liệu lịch sử phát triển.
