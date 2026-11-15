# Đối chiếu tồn kho — Prompt 5

Đã mở toàn bộ 29 ảnh E/G trước khi triển khai; dựng HTML bằng view thật với CSDL test biệt lập, chụp Chrome ở 393 × 873 px và xem ảnh chụp để sửa giao diện. Kiểm tra thêm 320/360 px không tràn ngang. Không thêm thư viện hay URL giả lập lỗi.

| Ảnh đã đối chiếu | Trạng thái thực hiện |
|---|---|
| E1 | Chưa tìm, lời hướng dẫn |
| E2, E3 | Xem tất cả, tìm tên; nhãn/lượng tồn/thời gian cập nhật |
| E4 | Lỗi truy vấn, thông báo đỏ ở đáy |
| E5, E6 | Bỏ trống, từ khóa không hợp lệ |
| E7 | Không có kết quả, kính lúp |
| G_quan-ly-ton-kho | Tra cứu/Cập nhật, cảnh báo, ba thẻ số liệu, sản phẩm cần chú ý |
| G1.1, G1.2 | Danh sách ban đầu, mở lựa chọn ba trạng thái |
| G1.3 | Chọn một sản phẩm, lượng tồn và định mức |
| G1.4, G1.5 | Tìm trạng thái/từ khóa |
| G1.6, G1.8 | Lỗi truy vấn/lỗi tải danh sách |
| G1.7 | Không có kết quả |
| G1.9, G1.10 | Chưa nhập/chọn, từ khóa sai |
| G2.1, G2.2 | Chọn sản phẩm, tìm khi nhập hoặc Enter |
| G2.3, G2.4 | Form trống, form có dữ liệu/ghi chú |
| G2.5 | Xác nhận tồn trước / nhập thêm / tồn sau, hủy và xác nhận |
| G2.6 | Danh sách và thông báo thành công ở đáy |
| G2.7, G2.8, G2.9 | Lỗi tải, từ khóa sai, không có kết quả |
| G2.10, G2.11 | Số lượng sai, lỗi lưu giữ dữ liệu nhập |

Đã sửa khoảng trắng đầu template, nút tìm thừa ở màn chọn sản phẩm, chiều cao thẻ kết quả, vị trí hộp thoại và tiêu đề kết quả thừa khi UC_05 lỗi kết nối. Kiểm tra browser: số lượng sai, mở/hủy xác nhận, fetch mất mạng, thông báo thành công sau redirect AJAX (không GET lần hai làm mất message). Browser không thay tồn thật; giao dịch ghi được test trong CSDL test.

Khác ảnh còn lại:

- Tên/số sản phẩm, thứ tự, ngày giờ và số tổng quan phụ thuộc dữ liệu thật. Demo 10 sản phẩm có 1 hết hàng/3 sắp hết, khác ví dụ 30/2/2. Script ảnh dùng sáu sản phẩm mực để kiểm tra thẻ; không cố định số liệu tổng quan.
- G2.6 hiển thị tồn mới 42 Kg sau nhập 10 vào tồn 32, thay vì giữ 32 như ảnh minh họa. Dùng kg theo SRS, kể cả thẻ G minh họa đơn vị gói.
- Đường nét SVG, font và một số khoảng cách còn có thể khác khoảng 1–3 px tùy trình duyệt; chưa khẳng định khớp từng pixel. Bố cục, màu token, chữ và thứ tự thành phần đã đối chiếu.

Tái tạo: `python tools/render_inventory_review.py`, rồi `node tools/inventory_ui_review.mjs` khi Django cổng 8000 và Chrome DevTools cổng 9222 đang chạy. HTML/PNG và log vị trí trong `artifacts/inventory/` (bỏ qua Git). Render dùng CSDL riêng và rollback sau ảnh thành công.

Kiểm tra nghiệp vụ: quyền từng đường dẫn, Decimal dương/giới hạn, định mức/biên trạng thái, tra cứu chỉ đọc, không đưa giá nhập vào response, xóa mềm, chữ ký bị sửa/tồn đổi/gửi lại xác nhận, lịch sử/AuditLog và rollback, nháp tách sản phẩm và quyền. `manage.py check` và toàn bộ 95 test qua trên Python 3.13/Django 5.2 của môi trường hiện tại; Python 3.12 mục tiêu chưa có để chạy lại.

Các mặc định cần xác nhận được ghi tại `docs/OPEN_QUESTIONS.md`, mục Prompt 5. Không cần migration mới vì Stock/StockHistory/AuditLog đã đủ trường.
