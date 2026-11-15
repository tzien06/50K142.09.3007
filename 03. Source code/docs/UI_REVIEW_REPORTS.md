# Đối chiếu báo cáo — UC_03

Đã mở đủ 11 ảnh C.* trước khi triển khai. HTML được render bằng view thật và CSDL test biệt lập; chụp Chrome ở 393 × 873 px và xem lại từng trạng thái. Kiểm tra bổ sung 320/360 px không tràn ngang; bản in A4 được tạo thành PDF bằng Chrome và kiểm tra CSS in.

| Ảnh đã đối chiếu | Trạng thái |
|---|---|
| C.01 | Mặc định Tháng, tất cả sản phẩm/nhóm, hướng dẫn, Hủy/Xem báo cáo |
| C.02, C.03 | Tuần, Quý được chọn |
| C.04 | Khoảng ngày cụ thể, quay lại chọn kỳ |
| C.05, C.06 | Dropdown sản phẩm/nhóm, mục chọn tô vàng |
| C.07 | Điều kiện đã chọn, chưa truy vấn kết quả |
| C.08 | Tóm tắt kỳ, ba thẻ VNĐ, bảng triệu VNĐ một chữ số thập phân, tổng và Excel |
| C.09 | Nhận file Excel và thông báo Xuất file thành công |
| C.10 | Ba thẻ và dòng tổng bằng 0, thông báo không có dữ liệu, không có nút xuất |
| C.11 | Hủy về mặc định, thông báo Hủy thành công |

Đã chỉnh sau đối chiếu: vị trí chữ thanh tiêu đề, chiều cao khung lọc, khoảng cách nhãn nhóm, font tiêu đề bảng, bo góc hàng tiêu đề, vị trí bảng/nút Excel. Không thêm nút vào khoảng trống của ảnh; in bằng Ctrl+P. Menu Báo cáo mở lại bộ lọc.

Khác biệt còn lại:

- Tên/lượng sản phẩm và số liệu phụ thuộc CSDL thật. Mẫu C.05 có ba tên minh họa; ứng dụng chọn từng sản phẩm thật, gồm cả sản phẩm ngừng kinh doanh để tra cứu lịch sử. Chưa tự gộp tên thành Cá đét/Cá bò/Mực khô vì không có bảng loại sản phẩm.
- Tuần/tháng/quý là kỳ hiện tại theo giờ Việt Nam; ảnh minh họa tháng 10/2026. Dùng khoảng ngày cụ thể để xem kỳ trước.
- Một số nét font/SVG và đường viền có thể khác khoảng 1–2 px tùy trình duyệt; không khẳng định khớp từng pixel. Bố cục, màu token, chữ và vị trí các khối đã đối chiếu.

Kiểm thử: bộ mẫu năm dòng tính tay cho doanh thu **84.500.000**, chi phí **61.200.000**, lợi nhuận **23.300.000 VNĐ**. Có test quyền CH/BH/KHO và Excel trực tiếp, dữ liệu không gửi cho nhân viên; chỉ đơn hoàn tất; ngày đầu/cuối theo Việt Nam; tuần/quý/tháng nhuận; lọc sản phẩm/nhóm snapshot; đổi giá nhập/nhóm hiện tại không đổi lịch sử; làm tròn Decimal/lợi nhuận âm; ngày sai/không dữ liệu/lỗi CSDL/lỗi xuất; Excel số tiền thật, tên không bị coi thành công thức; hủy/CSRF và tra cứu chỉ đọc.

`manage.py check` sạch, toàn bộ **126 test** qua; không có migration mới. Môi trường kiểm thử Python 3.13/Django 5.2; chưa chạy lại Python 3.12 mục tiêu.

Tái tạo: chạy `python tools/render_reports_review.py`, sau đó `node tools/reports_ui_review.mjs` (Django cổng 8000, Chrome DevTools 9222). Bộ dựng ảnh dùng CSDL riêng, không ghi đơn/giá/tồn thật. HTML/PNG, log, Excel đối chiếu và PDF nằm ở `artifacts/reports/` (bỏ qua Git). Script browser kiểm tra chuyển kỳ/khoảng ngày, bộ lọc ngày sai, hủy, thông báo nhận Excel, lỗi mạng tiếng Việt, nhân viên nhận 403 và CSS in. Không có URL giả lập thành công/lỗi trong ứng dụng.

Các mặc định cần xác nhận được ghi ở `docs/OPEN_QUESTIONS.md`, mục Prompt 7, đặc biệt kỳ báo cáo theo ngày lập đơn thay vì ngày thanh toán và cách gộp sản phẩm.
