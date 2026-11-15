# Đối chiếu giao diện — Prompt 1

Ngày kiểm tra: 13/11/2026. Chrome 156 headless, viewport **393 × 873**, deviceScaleFactor=1. Font Inter tải thành công. Kiểm tra thêm viewport 1280 px: cột ứng dụng rộng đúng 480 px.

## Ảnh đã xem và đối chiếu

- UC_08: H1.1, H1.2, H1.3 (mặc định, trống hai trường, sai thông tin).
- Trang chủ: H1.4 Chủ, H1.5 Kho, H1.6 Bán hàng; đủ chức năng, đúng thứ tự và chip vai trò.
- UC_09: I1.1, I1.2, I1.3, I2.1, I2.2, I2.3, I2.4. Trạng thái lỗi I2.2 được render từ view thật bằng Django test client và giả lập DatabaseError; không thêm URL giả lập lỗi vào ứng dụng.
- Tham chiếu thành phần chung: A1.1, E2, G2.5. Chưa triển khai nghiệp vụ của những màn hình này.

## Kết quả và điều chỉnh

| Thành phần | Kết quả ở 393 px |
|---|---|
| Khung thương hiệu đăng nhập | Cao 132 px |
| Ô SĐT / mật khẩu | y=328 / 450, cao 52 px |
| Nút Đăng nhập | y=594, cao 52 px ở cả ba trạng thái |
| Lỗi trống / sai thông tin | Viền lỗi, nội dung và vị trí khớp cấu trúc ảnh |
| Đầu trang chủ | Cao 175 px |
| Thẻ chức năng đầu | y=234, cao 59 px; cách nhau 11 px |
| Nút đăng xuất Chủ / Kho / Bán hàng | y=783 / 368 / 650, cao 50 px |
| Hộp xác nhận đăng xuất | Nền kem theo ảnh; khoảng y=331, rộng 345 px |
| Bản nháp trong hộp xác nhận | Khối nâu, chỉ hiện khi tài khoản có Draft |
| Tràn ngang | Không có trên các ảnh chụp 393 px |

Đã sửa: khoảng cách nút đăng xuất riêng theo ba ảnh; độ tối overlay đăng xuất theo I1.x; vị trí tiêu đề đăng nhập; mũi tên thẻ; tên chức năng dài của Chủ bị xuống dòng. Script kiểm tra thêm tên chức năng không xuống dòng ở 393 px, ẩn/hiện mật khẩu, giữ mật khẩu trong bộ nhớ trình duyệt khi sai thông tin, và giới hạn cột desktop.

Mật khẩu không được trả lại trong HTML từ server. JS giữ giá trị đã gõ ở trình duyệt để trạng thái lỗi vẫn có dấu chấm như H1.3. Khi tắt JS, mật khẩu được xóa sau lần gửi lỗi.

## Chỗ còn lệch

- SVG được vẽ lại, một số nét biểu tượng người/cửa hàng/điện thoại khác nhẹ với vector Figma.
- Raster hóa chữ của Chrome/Windows khác PNG Figma; một số đường chữ và khoảng cách có sai khác khoảng 1–2 px. Thẻ cuối trang Chủ có thể thấp hơn ảnh khoảng 1 px do làm tròn khoảng cách.
- Khối bản nháp và biểu tượng dấu kiểm chưa trùng từng pixel với I2.1; bố cục, nội dung và trạng thái đã có.
- Font phụ thuộc Google Fonts; khi không có mạng sẽ dùng system-ui và có thể lệch thêm.

Đây là đối chiếu trực quan và đo DOM, chưa phải phép so sánh pixel tự động. Không khẳng định khớp tuyệt đối.

## Tái kiểm tra

Chạy server và Chrome headless với cổng DevTools 9222 (profile riêng trong `.browser-profile/`), rồi:

```powershell
.venv/Scripts/python.exe tools/render_error_fixture.py
node tools/ui_review.mjs
```

Script dùng Node built-ins và Chrome DevTools Protocol, không cài thêm thư viện. Ảnh chụp nằm trong `artifacts/H1.1.png` … `artifacts/I2.4.png` (thư mục artifacts bị gitignore). Chỉ chạy trên CSDL demo vì script đăng nhập/đăng xuất và tạo/xóa một bản nháp của tài khoản demo.

## Xác minh kỹ thuật

Python kiểm thử thực tế: **3.13.0**, Django **5.2.19**. Python 3.12 chưa có trên máy này, cần chạy lại trên 3.12 trước khi chốt môi trường triển khai. Dự án có `.python-version` là 3.12.

Kết quả cuối: `manage.py check` không có lỗi; `manage.py test` đạt **22/22**; `makemigrations --check --dry-run` báo không có thay đổi. Kiểm tra seed lặp được bao phủ bởi test. Mọi thay đổi schema sau migration đã áp dụng đều dùng migration mới.

## Chỉnh trang chủ theo phản hồi về nút Đăng xuất

Đã đối chiếu lại H1.4–H1.6. Trên màn hình thấp hơn 850 px, trang chủ Chủ thu gọn chiều cao đầu trang/thẻ và khoảng cách để nút Đăng xuất hiển thị đầy đủ, không bị cắt dưới khung nhìn. Ở 393 × 873 px vẫn dùng kích thước gốc. Màn hẹp giảm cỡ chữ tên chức năng bằng token sẵn có để tránh xuống dòng.

Đã kiểm tra nút nằm trọn trong khung nhìn tại 393 × 873, 393 × 800, 360 × 800 và 360 × 740 px với Chủ; kiểm tra thêm trang chủ Bán hàng/Kho ở 393 × 873. Không tràn ngang. Chạy `node tools/home_layout_review.mjs` để chụp lại qua Chrome DevTools 9222 và Django 8000; ảnh/log tại `artifacts/home-review/`. Màn hình thấp có khoảng cách gọn hơn ảnh gốc theo yêu cầu hiển thị nút đầy đủ; không đổi thao tác xác nhận đăng xuất.
