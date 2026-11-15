# Rà soát phi chức năng — Prompt 8, 14/11/2026

| Mục 7 SRS | Kết quả và bằng chứng | Giới hạn |
|---|---|---|
| Tra cứu, hiện tồn khi chọn sản phẩm | Tìm/lọc có phân trang ở sản phẩm/khách/đơn; picker hiện tồn và chặn vượt tồn ngay, server kiểm tra lại | Đã thử dữ liệu demo; chưa có phép đo tải lớn/SLA trên máy triển khai |
| Đồng thời và toàn vẹn | Bộ test đặt đồng thời lượng tồn cuối, rollback khi lỗi giữa giao dịch, sửa/xóa/thanh toán không trừ/hoàn hai lần | SQLite không hỗ trợ khóa hàng thực; tranh chấp ghi được xử lý trả lỗi và rollback |
| Điện thoại/máy tính/in | Đã mở tất cả 165 ảnh nguồn và dựng 165 trạng thái ở 393 × 873; cột tối đa 480 px; CSS in báo cáo có sẵn | Chrome mô phỏng, chưa chạy trên thiết bị Samsung thật; xem bảng từng ảnh |
| Phân quyền và dữ liệu riêng | Decorator phía server; các test quyền và response không lộ giá nhập/SĐT/tổng đơn/doanh thu; lọc lại nháp khi đọc | Nháp local theo tài khoản, không phải cơ chế bảo vệ trên máy dùng chung đã bị truy cập trái phép |
| Mật khẩu | Django hash; không đưa mật khẩu vào nháp local/server; nháp cũ cũng lọc trường lạ khi đọc | Mật khẩu vừa nhập chỉ nằm trong bộ nhớ form khi báo lỗi |
| Nhật ký bắt buộc | Test thực hiện đủ `logout`, `inventory_update`, `product_update`, `order_update`, `order_delete`, `payment_confirm`, kiểm tra actor/thời điểm/đối tượng | Không thêm màn xem nhật ký vì chưa có màn thiết kế/yêu cầu quyền cho chức năng đó |
| Tự lưu nháp | Tạo/sửa sản phẩm, tài khoản, thêm/sửa khách, tạo/sửa đơn, picker, cập nhật tồn: khóa theo user/form/sản phẩm/đơn; khôi phục khi đăng nhập lại | SĐT form thêm khách và mật khẩu không lưu theo chính sách riêng tư đã chốt; chưa có đồng bộ xung đột nhiều thiết bị |
| Mất mạng | Ghi local ngay khi nhập; server debounce 350 ms; chờ lưu trước điều hướng; retry khi online; pagehide keepalive; không hiện I2.1 cho nháp rỗng | Khi chưa có mạng, nháp chỉ có trên trình duyệt đó; thiết bị khác chỉ lấy được bản đã đến server |
| Sao lưu định kỳ | `backup_db`, manifest SHA-256, kiểm tra toàn vẹn, test WAL/khôi phục/retention; script lịch hằng ngày và hướng dẫn [BACKUP.md](BACKUP.md) | Lệnh đã chạy, lịch OS chưa cài; bản sao cùng ổ chưa bảo vệ được khi hỏng ổ |
| Xóa mềm/lịch sử | Bộ test sản phẩm/tài khoản/đơn xóa mềm; lịch sử giá/tồn và snapshot đơn giữ nguyên; giao dịch khách/đổi nhóm có rollback | Không cần migration mới trong Prompt 8 |

Các lỗi đã sửa: không bắt được thao tác nhập trước khi tải nháp xong; rời form trong 350 ms làm mất thay đổi; flush chỉ hủy timer; lưu chậm làm mất cờ dirty; thiếu retry khi online; nháp trống vẫn báo đã lưu; form thành công có nguy cơ lưu lại nháp cũ. Nháp tài khoản lọc trường mật khẩu cả khi đọc record cũ. Giao diện sửa D.3.14, biểu tượng I2.1, cảnh báo tồn, màu chữ và focus hộp thoại.

## Kiểm chứng

- `python manage.py check`: không có lỗi.
- `python manage.py test --noinput`: **134 test qua** (bao gồm 8 test bổ sung độ tin cậy/nhật ký/sao lưu/riêng tư/thẻ sau Hủy).
- Browser thật với CSDL riêng `artifacts/reliability/ui.sqlite3`, cổng 8001: 6 form lưu ngay rồi rời trang trước debounce → đăng xuất → xóa localStorage → đăng nhập → khôi phục từ server; cả 6 qua mất mạng/retry. Đơn hàng qua chọn khách, picker, rời ngay, đăng xuất/xóa local/đăng nhập, còn giỏ hàng; bản giỏ chỉ lưu local lúc mất mạng cũng tự gửi lên server sau tải lại. Kết quả `artifacts/reliability/browser-results.json`.
- 165 trạng thái được tạo bằng real Django views trên test DB riêng; lỗi được inject trong test/render, không thêm URL lỗi vào sản phẩm. Browser fixture mock transport nháp/quote/export để không ghi dữ liệu nghiệp vụ vào CSDL đang dùng. Excel thực và luồng nghiệp vụ kiểm tra bởi test riêng.
- Bản chụp `artifacts/full-review/`, manifest kiểm tra đúng kích thước, không tràn ngang, không thông báo lỗi mạng ngoài dự kiến. [Bảng đối chiếu từng ảnh](UI_AUDIT_ALL.md).
- Kết quả hình thức: **161 đã khớp / 4 còn lệch nhỏ / 0 chưa làm**. D.3.12 cho địa chỉ dài xuống dòng; F2.1/F2.3/F2.6 còn khác nét bút/khoảng cách so với ảnh raster. Không khẳng định trùng từng pixel.

## Chạy lại

```powershell
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py test --noinput
.venv/Scripts/python.exe tools/render_foundation_review.py
.venv/Scripts/python.exe tools/render_catalog_review.py
.venv/Scripts/python.exe tools/render_accounts_review.py
.venv/Scripts/python.exe tools/render_customers_review.py
.venv/Scripts/python.exe tools/render_inventory_review.py
.venv/Scripts/python.exe tools/render_orders_review.py
.venv/Scripts/python.exe tools/render_reports_review.py
node tools/full_ui_review.mjs
.venv/Scripts/python.exe tools/build_ui_audit.py
```

Browser runner cần Django cổng 8000 và Chrome DevTools 9222; chỉ chạy một runner CDP mỗi lần. Chạy `tools/draft_reliability_review.mjs` riêng với server 8001 trỏ đúng CSDL thử, vì script có ghi/xóa nháp và đăng xuất. Không chạy script này trên CSDL thật. Python môi trường hiện tại 3.13; chưa có runtime 3.12 để xác minh.
