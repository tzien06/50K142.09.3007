# Đối chiếu tài khoản và phân quyền — Prompt 3

Ngày: 13/11/2026. Đã mở **tất cả 10 ảnh B1.1–B1.10 trong docs/screens/** trước khi triển khai. Kiểm tra bằng Chrome 156, viewport **393 × 873**, DPR 1, font Inter tải thành công; kiểm tra thêm 320 và 360 px để tránh tràn tiêu đề/menu.

## Trạng thái đã làm và đối chiếu

| Ảnh | Kết quả |
|---|---|
| B1.1 | Danh sách nhân viên, nhãn vai trò, radio, hai nút thêm/xóa cùng hàng |
| B1.2 | Form thêm: SĐT, mật khẩu ẩn/hiện, tên nhân viên, hai lựa chọn vai trò |
| B1.3 | Bốn lỗi bắt buộc, viền đỏ và thông báo đúng dưới trường |
| B1.4 | Trùng tên đăng nhập, giữ tên/SĐT/vai trò, mật khẩu chỉ giữ ở bộ nhớ trình duyệt |
| B1.5 | Lỗi lưu, thông báo đỏ dưới hai nút Hủy/Lưu |
| B1.6 | Thêm nhân viên cuối danh sách, cập nhật số tài khoản và thông báo vàng |
| B1.7 | Chọn radio tô vàng; nút Thêm vô hiệu |
| B1.8 | Hộp xóa hiện tên/SĐT, mô tả dữ liệu giữ nguyên, Hủy/Xác nhận |
| B1.9 | Xóa mềm, bỏ nhân viên khỏi danh sách và thông báo thành công |
| B1.10 | Hủy đóng hộp, danh sách không đổi và bỏ lựa chọn |

## Đo và điều chỉnh

- Thanh tiêu đề cao **66 px**; hai nút đầu y=85, cao 46 px.
- Thẻ nhân viên y=184/294/403, cao 96 px. Đã sửa khoảng cách dọc và chiều cao theo ảnh.
- Thẻ form y=150; ô SĐT y=195, mật khẩu y=308, tên y=399, radio vai trò y=490/546; ô nhập cao 50 px.
- Khi bỏ trống: tên nhân viên y=417, radio y=525/581, thẻ kết thúc y=682. Đã chỉnh khoảng cách dòng lỗi riêng cho trạng thái B1.3.
- Hủy/Lưu ở đáy cao 53 px, y≈796. Khi có lỗi lưu, hai nút được đẩy lên, thông báo đỏ y=798, cao 51 px.
- Hộp xóa đặt y=352 thay vì giữa màn hình để theo B1.8; rộng 345 px, cao khoảng 279 px. Lớp phủ che cả app bar.
- Không tràn ngang ở 393, 360 và 320 px. Cột lớn vẫn dùng max-width 480 px của base.

## Kiểm thử hành vi

**62/62 test toàn dự án đạt**, gồm 15 test riêng UC_02. `manage.py check` không có lỗi; `makemigrations --check --dry-run` báo không có thay đổi.

Đã kiểm tra quyền tất cả URL/POST; CSRF; trường bắt buộc; SĐT sai/trùng, kể cả đã xóa; giả mạo vai trò Chủ/is_staff/is_superuser; băm mật khẩu; lỗi lưu và rollback; hộp xác nhận/hủy; xóa mềm giữ Order, PriceHistory, StockHistory, AuditLog; tài khoản bị xóa không đăng nhập và phiên cũ bị chặn. Nháp chỉ cho Chủ, không nhận trường password.

Tạo tài khoản dùng `force_insert` để trùng khóa ở thời điểm ghi luôn bị từ chối, không cập nhật nhầm bản ghi có sẵn khi hai yêu cầu đồng thời. Test bỏ qua bước kiểm tra trùng ở form rồi thực hiện ghi thật để xác minh mật khẩu tài khoản cũ vẫn giữ nguyên. JavaScript gửi xóa bằng thuộc tính `action` HTML thay vì thuộc tính DOM bị trường ẩn cùng tên che khuất.

Script trình duyệt kiểm tra chọn radio → mở xác nhận → hủy, lỗi bỏ trống/trùng tên, giữ mật khẩu trong bộ nhớ sau lỗi và nút ẩn/hiện, radio vai trò lưu/khôi phục đúng từ nháp, không lưu mật khẩu trong localStorage. Phản hồi AJAX thành công được kiểm tra bằng HTML từ view thật với fetch giả lập để không tạo/xóa người dùng trong CSDL đang chạy.

## Sai khác còn lại và mặc định

- Raster hóa chữ trên Windows/Chrome và vài nét SVG có thể lệch khoảng 1–2 px so với PNG. Chưa khẳng định trùng từng pixel; một vài vị trí chữ/nút trong hộp xóa có sai khác nhỏ do line-height.
- Tên, số lượng và thứ tự nhân viên phụ thuộc CSDL thật. Dữ liệu trong bộ ảnh đối chiếu được dựng riêng theo Figma, không thay dữ liệu demo/người dùng.
- Mặc định chưa có ảnh cho danh sách rỗng, chưa chọn tài khoản, lỗi tải/xóa: dùng thành phần và thông báo chung. Xem [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) mục Prompt 3.
- Mật khẩu chưa có quy tắc độ mạnh riêng trong UC_02 nên chỉ bắt buộc theo SRS; không lưu vào nháp. Nếu tắt JS, phải nhập lại mật khẩu sau lỗi.

## Tái tạo

```powershell
.venv/Scripts/python.exe tools/render_accounts_review.py
node tools/accounts_ui_review.mjs
```

Lệnh đầu dùng Django test client và **CSDL test biệt lập**; lệnh thứ hai cần server cục bộ và Chrome DevTools cổng 9222. Không cài thêm thư viện, không thêm URL giả lập lỗi vào ứng dụng. Ảnh PNG/HTML/manifest/log ở `artifacts/accounts/` (gitignore), tên ảnh trùng tên nguồn.

Python kiểm thử thực tế **3.13.0**, Django **5.2.19**; Python 3.12 chưa có trên máy này. Model Prompt 1 đã đủ trường xóa mềm/người/thời điểm nên Prompt 3 không cần migration và không sửa migration đã áp dụng.
