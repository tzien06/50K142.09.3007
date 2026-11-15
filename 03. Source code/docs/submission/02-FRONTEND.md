# 02. Frontend và giao diện

## Màn hình đã triển khai

| Nhóm | Màn hình/trạng thái | Template/assets |
|---|---|---|
| H/I | Login mặc định/bỏ trống/sai tài khoản, ba trang chủ, xác nhận/hủy/lỗi logout, notice nháp | templates/accounts, templates/core, auth.css, app.js |
| A | Danh sách/tìm/không thấy/lỗi tải, detail hai quyền, thêm/sửa/xóa, lỗi/confirm/success | templates/catalog, catalog.css/js |
| B | Danh sách nhân viên, thêm/xóa tabs, radio chọn/bỏ chọn, form lỗi, modal xóa, thành công | templates/accounts, accounts.css/js |
| D | Tra cứu/chọn nhóm, detail chủ/BH, thêm/sửa/đổi nhóm, privacy/error/cancel | templates/customers, customers.css/js |
| E/G | Xem tồn/tra cứu, không thấy/không tải, overview cảnh báo, nhập thêm và token confirmation | templates/inventory, inventory.css/js |
| F | Overview, lọc đơn, tạo đơn/chọn khách/picker/quote, sửa dòng, xóa/pay modal, read-only states | templates/orders, orders.css/js |
| C | Tuần/tháng/quý/khoảng ngày, dropdown sản phẩm/nhóm, ba tổng/bảng triệu VNĐ, Excel/no-data/print | templates/reports, reports.css/js |

Source inventory thực tế có 64 HTML templates, 9 CSS và 12 JavaScript ứng dụng. Danh sách chính xác được trích ở artifacts/integration-10d/source-inventory.json; chỉ mục 165 ảnh là danh sách trạng thái, không đồng nghĩa 165 template riêng.

## Thành phần chung

`templates/base.html` sở hữu metadata, shell, fonts và thứ tự defer. `templates/partials/` cung cấp appbar, SVG icons, inputs/buttons, cards, badges, pagination, dialogs/messages và bottom actions. `static/css/theme.css` sở hữu tokens màu/chữ/bo góc; components.css và auth.css cùng CSS domain quản lý layout. Không dùng Bootstrap/Tailwind.

Màn hình tham chiếu Samsung 393 × 873; desktop kiểm định ở 1280 × 873. Đây là mô phỏng viewport Chrome, chưa chứng nhận thiết bị Samsung vật lý/Samsung Internet. Font từ Google Fonts có fallback; offline có thể khác raster/chữ.

## Ranh giới JavaScript

| File | Trách nhiệm |
|---|---|
| http.js | renderHTML, replacePage, POST draft với CSRF/keepalive; adapter giữ mapping lỗi |
| money-input.js | Dấu chấm hàng nghìn realtime, caret/paste/delete, FormData canonical; không áp cho SĐT/số lượng/mã |
| date-input.js | Nhập 8 chữ số thành dd/mm/yyyy, hỗ trợ giá trị form; server vẫn validate ngày lịch |
| form-drafts.js | Generic draft, local/server restore, dirty/queue/flush/retire/online |
| order-drafts.js | Cart/picker draft lifecycle riêng, giữ namespace nt-order |
| app.js | Password toggle, login AJAX giữ password trong memory, menu, focus/Escape dialog |
| accounts/catalog/customers/inventory/orders/reports.js | DOM/controller, dropdown/modal/search/quote/submit/export theo domain |

Tiền hiển thị `230.000`, FormData gửi `230000`; database vẫn Decimal. Product unit editable, giá trị mặc định hiển thị Kg; unit editor trong đơn readonly. Không sửa tên unit trong DB chỉ để đổi cách viết. Các nút bị vô hiệu, loading và network error giữ dữ liệu đang nhập; server vẫn quyết định giá/tồn/quyền.

## Kiểm định

Thực hiện browser automation hiện có cho các domain, tiền/caret/dán/xóa/giữa chuỗi, date/footer/single-button/logout, unit, autocomplete khách và quote không gọi lặp khi giỏ rỗng. Generic/order nháp có bài riêng cho fast navigation, offline, đăng xuất và khôi phục.

165 trạng thái được dựng bằng view thật trong Django test DB và chụp ở 393 × 873 qua full_ui_review; phản hồi lỗi của fixture có mock. Chúng kiểm layout/states, không thay thế E2E ghi DB thật. Kết quả và giới hạn Figma xem [07](07-TESTING.md). Không redesign hoặc sửa CSS/template trong 10D.
