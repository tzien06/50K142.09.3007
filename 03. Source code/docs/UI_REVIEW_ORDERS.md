# Đối chiếu đơn hàng — Prompt 6

## Kiểm tra bổ sung 14/11/2026

- Đã xem lại F2.*, F3.* và F1.10; kiểm tra Chrome 393 × 873 bằng HTML render từ view thật với CSDL test riêng.
- F2.1 → bút chì → F2.2 → “−” → F2.1: đạt, giữ nguyên sản phẩm/giỏ hàng.
- Nút Sửa/Xóa của đơn hoàn tất và đã xóa hiển thị đúng lý do tại cuối trang; kiểm tra cả bàn phím Enter. Thao tác ghi vẫn bị server chặn.
- F1.10: nút ‹ dẫn tới `/don-hang/tra-cuu/`. Không tràn ngang trong các trạng thái kiểm tra.
- Ảnh kiểm tra: `artifacts/product-order-fixes/` (không đưa vào Git). Dấu “−” là bổ sung theo yêu cầu mới; biểu tượng bút vẫn là SVG dựng lại như ghi chú trước.
- `manage.py check`: đạt; toàn bộ 145 test: đạt; kiểm tra migrations: không có thay đổi.

Đã mở đủ 32 ảnh F* trước khi triển khai, theo `SCREENS_INDEX.md`. HTML được render qua view thật với CSDL test riêng; Chrome chụp ở 393 × 873 px. Đã xem ảnh chụp các trạng thái, chỉnh lại thẻ, khoảng cách tìm kiếm, nhãn, hộp xác nhận, thông báo và tổng tiền ở màn sửa. Có kiểm tra thêm 320/360 px không tràn ngang.

| Ảnh đã đối chiếu | Trạng thái |
|---|---|
| F_quan-ly-don-hang | Hai lối tắt, ba số tổng hợp, bốn đơn gần nhất |
| F1.1, F1.2, F1.3, F1.4 | Form đầu, tìm/chọn khách, đã chọn, không tìm thấy và lối thêm khách |
| F1.5, F1.6 | Màn chọn nhiều sản phẩm, checkbox, số lượng, Xong; lỗi lượng |
| F1.7, F1.8, F1.9, F1.10 | Đủ trường/tổng tiền, bỏ trống, lỗi lưu, tạo thành công và nút thanh toán |
| F2.1, F2.2, F2.3, F2.4 | Trước sửa, mở một dòng, nhập mới, lượng không hợp lệ |
| F2.5, F2.6, F2.7 | Đơn hoàn tất bị chặn, lỗi lưu, sửa thành công |
| F3.1, F3.2, F3.3, F3.4 | Chặn xóa đơn hoàn tất, xác nhận, lỗi xóa, trạng thái đã xóa/thành công |
| F4.1, F4.2, F4.3, F4.4 | Danh sách 3 dòng/trang, dropdown trạng thái, kết quả, chi tiết |
| F4.5, F4.6, F4.7 | Bộ lọc ngày sai, không tìm thấy, không tải được danh sách |
| F5.1, F5.2, F5.3 | Xác nhận thanh toán, thành công, lỗi giữ nguyên trạng thái |

Đã sửa qua kiểm tra: khoảng cách thẻ tạo đơn, khe giữa hai dòng sản phẩm, chiều cao khung lọc và thẻ danh sách, phân trang giữ bộ lọc, hộp xóa và hộp thanh toán có vị trí riêng, thông báo chặn thao tác nền đỏ nhạt, tổng tiền cố định trên thanh nút của màn sửa. Mở sửa dòng rồi tính lại giá vẫn giữ ô đang nhập/focus.

Các khác biệt có chủ đích:

- Tồn kho bổ sung trong màn chọn sản phẩm theo yêu cầu Prompt 6; ảnh F1.5 chỉ có đơn vị. Hiển thị mọi sản phẩm còn kinh doanh phù hợp, cuộn dọc; không cố định năm dòng như ví dụ.
- Đã bỏ nút Chọn sản phẩm ở màn sửa theo phản hồi; dùng biểu tượng sửa từng dòng để đổi sản phẩm/số lượng. Có điều khiển đổi khách trên thẻ khách đã chọn ở màn tạo.
- Tổng tiền/dòng cập nhật theo số lượng thật, không giữ tổng cũ như ảnh F2.3/F2.6. Khách/nhóm của đơn sửa giữ nguyên snapshot. Sau sửa thành công không có thanh nút Đóng/thanh toán, theo F2.7 và phản hồi.
- Mã/ngày/tên/số lượng đơn và số tổng hợp phụ thuộc dữ liệu thật. Trang tổng quan không cố định 120/85/35 hoặc tạo số trang rỗng. Thời gian hiện theo Việt Nam.
- Nét SVG và một số khoảng cách/font có thể khác vài pixel; không khẳng định khớp từng pixel. Đã đối chiếu màu CSS token, chữ và thứ tự thành phần.

Kiểm tra tự động bao gồm quyền CH/BH/KHO, CSRF, ma trận bốn giá và ngưỡng, làm tròn tiền bằng Decimal, chặn vượt tồn/giới hạn, snapshot nhóm/giá bán/giá nhập, sửa theo chênh lệch, xóa mềm hoàn tồn một lần, thanh toán không đổi tồn, rollback khi lỗi giữa chừng hoặc AuditLog lỗi, phiên bản sửa cũ, chống tạo trùng khi gửi lại, tra cứu chỉ đọc, lọc ngày/tên/mã/trạng thái, response nhân viên không chứa giá nhập/SĐT/tổng đơn/doanh thu khách. Test hai luồng đồng thời mua sản phẩm còn 1 Kg cho đúng một đơn thành công, tồn cuối 0.

Kết quả: `python manage.py check` sạch, `python manage.py test` qua 113 test; `makemigrations --check --dry-run` không có thay đổi còn thiếu. Kiểm tra browser fixture và luồng CSDL riêng đều qua.

Ngoài ảnh fixture, `tools/orders_flow_review.mjs` chạy luồng ghi thật trên server cổng 8001 trỏ vào `artifacts/orders/ui.sqlite3`: tạo → chọn sản phẩm → sửa → hủy thanh toán → thanh toán → chặn sửa đơn hoàn tất; tạo đơn khác → xóa. Luồng đã qua; không ghi vào db.sqlite3 đang dùng.

Tái tạo ảnh: `python tools/render_orders_review.py`, sau khi lệnh kết thúc chạy `node tools/orders_ui_review.mjs` (Django 8000, Chrome DevTools 9222). HTML/PNG và log trong `artifacts/orders/`, bỏ qua Git. Mock lỗi chỉ nằm trong test/tool, không có URL giả lập lỗi trong ứng dụng. Hướng dẫn CSDL test browser và dùng dữ liệu mẫu ở README.

Mặc định nghiệp vụ cần nhóm xác nhận tại `docs/OPEN_QUESTIONS.md`, mục Prompt 6: quy tắc áp giá SI/SITT dưới ngưỡng, chính sách tính lại giá khi sửa, quyền tra cứu mọi đơn và bán vượt tồn. Môi trường đang dùng Python 3.13/Django 5.2; mục tiêu Python 3.12 chưa có để kiểm chứng lại.

Bổ sung theo phản hồi: lỗi F1.6 luôn một dòng; nhập vượt tồn báo ngay trên dòng sản phẩm và chặn Xong, server vẫn kiểm tra lại. Biểu tượng sửa chuyển sang bút nghiêng theo mẫu. Đã thêm test trường hợp tồn 40/nhập 50 và phân biệt màn sửa thành công với chi tiết thông thường.
