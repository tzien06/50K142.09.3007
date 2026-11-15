# AGENTS.md

Dự án: web quản lý bán hàng **NT Dried Seafood** (bài SRS nhóm 50K142.09.3007). Đây là bản làm lại từ đầu.
Mục tiêu: một web Django chạy thật, **giao diện giống thiết kế Figma** và hành vi đúng SRS.

## Thứ tự nguồn sự thật (khi mâu thuẫn, nguồn đứng trước thắng)
1. `docs/screens/*.png`: ảnh thiết kế Figma (393 × 873 px) cho mọi màn hình và trạng thái. **Giao diện.**
2. `docs/DESIGN.md`: màu, chữ, kích thước, thành phần, định dạng dữ liệu.
3. `docs/SCREENS_INDEX.md`: ảnh nào thuộc use case nào.
4. `docs/SRS_SUMMARY.md`: vai trò, quyền, quy tắc nghiệp vụ, CSDL, thông báo. **Hành vi.**
5. `docs/SRS_FULL.md`: SRS đầy đủ dạng văn bản, tra khi cần chi tiết use case.

## Công nghệ (đã chốt, không tự đổi)
- Python 3.12, Django 5.2, SQLite khi phát triển (đọc `DATABASE_URL` bằng `dj-database-url` nếu có), `gunicorn` + `whitenoise` để triển khai, `openpyxl` cho xuất Excel.
- Giao diện: **Django templates + CSS tự viết** (`static/css/theme.css` + CSS theo thành phần) + JS thuần tối thiểu.
- **Không dùng Bootstrap, Tailwind, hay thư viện UI có sẵn.** Chúng làm giao diện lệch Figma. Biểu tượng là SVG nội tuyến hoặc file trong `static/icons/`.
- Không thêm thư viện nào khác nếu chưa hỏi.

## Quy tắc về giao diện (quan trọng nhất)
- Trước khi làm **bất kỳ** màn hình nào: mở và xem **tất cả ảnh** của use case đó trong `docs/screens/` (tra `SCREENS_INDEX.md`). Mỗi ảnh là một trạng thái khác nhau; làm đủ các trạng thái.
- Nếu bạn không xem được ảnh, **dừng lại và nói rõ** để người dùng đính kèm ảnh. Không đoán giao diện.
- Mọi màu, cỡ chữ, bo góc lấy từ biến CSS trong `theme.css` (khai báo theo `DESIGN.md`). Không viết mã màu rải rác trong template.
- Dùng đúng chữ trong ảnh: tên nút, tiêu đề, nhãn, placeholder, thông báo (khớp mục 8 của `SRS_SUMMARY.md`).
- Dùng chung các thành phần: một `base.html`, các partial cho thanh tiêu đề, thẻ, nhãn trạng thái, phân trang, hộp thoại, thông báo. Không sao chép CSS giữa các trang.
- Sau mỗi use case, tự kiểm tra ở độ rộng 393 px theo mục 9 của `DESIGN.md` và liệt kê chỗ còn lệch.

## Quy tắc về hành vi và dữ liệu
- Giao diện và thông báo bằng **tiếng Việt**.
- Đăng nhập bằng số điện thoại 10 chữ số (custom user model). Mật khẩu băm bằng cơ chế của Django.
- **Phân quyền ở phía server** (decorator/mixin theo vai trò). Dữ liệu bị ẩn (giá nhập, SĐT khách, tổng đơn/tổng doanh thu đối với nhân viên) **không được đưa vào context, template hay response** của người không có quyền.
- Tiền dùng `Decimal`. Tồn kho tính bằng kg.
- Lưu đơn + trừ/hoàn tồn kho dùng `transaction.atomic()` và `select_for_update`.
- Xóa sản phẩm, đơn hàng, tài khoản là **xóa mềm**. Giá và nhóm khách của đơn được lưu tại thời điểm tạo đơn; giá nhập cũng lưu để tính lợi nhuận.
- Ghi `AuditLog` cho: đăng xuất, cập nhật tồn kho, sửa/xóa đơn, sửa sản phẩm, xác nhận thanh toán.
- Khi SRS/ảnh không nói rõ: **không tự bịa quy tắc**. Ghi câu hỏi và mặc định bạn chọn vào `docs/OPEN_QUESTIONS.md`, nêu trong báo cáo cuối.

## Cách làm việc
- **Một nhóm use case mỗi lần**, theo thứ tự người dùng giao. Không làm trước nhóm khác.
- Mỗi nhóm: model/migration (nếu cần) → logic → view/template → test → kiểm tra giao diện → hướng dẫn chạy thử.
- Test tối thiểu cho: quyền truy cập, ràng buộc dữ liệu, luồng lỗi, và việc dữ liệu bị ẩn không xuất hiện trong response.
- Chạy `python manage.py check` và `python manage.py test` trước khi báo xong. Không sửa migration đã áp dụng.
- Dữ liệu mẫu: `python manage.py seed_demo` (chạy lại được nhiều lần). Dữ liệu cho bản chạy thật: `python manage.py bootstrap_prod`.
- Cuối mỗi lần làm, báo cáo ngắn gọn: đã làm gì, file nào đổi, cách chạy thử, ảnh nào đã đối chiếu, chỗ còn lệch, điểm cần xác nhận.
