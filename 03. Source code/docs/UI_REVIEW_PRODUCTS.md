# Đối chiếu sản phẩm — Prompt 2

## Kiểm tra bổ sung 14/11/2026

Đã xem lại toàn bộ A2.* và kiểm tra A2.1 ở 393 × 873: đơn vị cố định `kg`, không sửa được; server bỏ qua giá trị đơn vị giả mạo. Không tràn ngang. Mã mới theo tên có dạng `CA001`/`MUC01`, mã cũ không đổi. Đây là các điều chỉnh theo phản hồi mới, thay thế mặc định cũ. Ảnh kiểm tra tại `artifacts/product-order-fixes/A2.1-fixed-kg.png` (không đưa vào Git). Toàn bộ 145 test đạt.

Ngày: 13/11/2026. Đã mở **tất cả 20 ảnh A1.*, A2.*, A3.*** trong `docs/screens/` trước khi viết màn hình. Kiểm tra trên Chrome 156, viewport **393 × 873**, DPR 1; font Inter tải thành công. Cột desktop đã kiểm tra rộng tối đa 480 px.

## Phạm vi ảnh

| Ảnh | Trạng thái đã triển khai và mở đối chiếu |
|---|---|
| A1.1 | Danh sách, thẻ sản phẩm, ba nút Chủ, phân trang |
| A1.2 | Tìm tên gần đúng, không phân biệt hoa/thường Unicode |
| A1.3 | Không tìm thấy, viền đỏ ô tìm và thông báo bên dưới |
| A1.4 | Lỗi tải danh sách, thông báo đỏ ở đáy |
| A1.5 | Chi tiết Chủ, đủ giá nhập và bốn giá bán |
| A1.6 | Chi tiết NVBH, không truy vấn/đưa giá nhập vào context |
| A2.1 | Form thêm, mã chỉ đọc, bố cục hai cột |
| A2.2 | Bỏ trống trường bắt buộc, lỗi từng trường |
| A2.3 | Trùng tên, giá không hợp lệ, ngưỡng sỉ không hợp lệ |
| A2.4 | Lưu lỗi, giữ dữ liệu, thông báo trên thanh nút |
| A2.5 | Thêm thành công, sản phẩm mới đứng đầu, thông báo vàng |
| A3.1_form-sua-nut-luu-vo-hieu | Form sửa, nút Lưu vô hiệu khi chưa đổi |
| A3.2_da-chinh-sua-nut-luu-bat | Đổi giá, bật nút Lưu |
| A3.3_nhap-sai-thong-tin | Trùng tên, trống đơn vị, giá không phải số |
| A3.4_loi-ket-noi-khi-luu | Lưu sửa thất bại, giữ dữ liệu |
| A3.5 | Cập nhật thành công, thông báo vàng |
| A3.1_xac-nhan-xoa | Hộp xác nhận, nút Hủy / Đồng ý |
| A3.2_xoa-thanh-cong | Ẩn sản phẩm xóa mềm và thông báo thành công |
| A3.3_san-pham-trong-don-dang-xu-ly | Hộp chặn xóa, nút Đóng |
| A3.4_loi-ket-noi-khi-xoa | Giữ danh sách khi xóa lỗi, thông báo đỏ |

## Các mốc đã đo và sửa

- App bar: cao 80 px theo ảnh sản phẩm, dù mô tả chung ghi 66 px. Tiêu đề ở x=54 trên danh sách, x=52 trên màn hình con.
- Thẻ tìm kiếm: y=96, cao 100 px; nút Tìm kiếm y=206, cao 44 px.
- Danh sách: thẻ đầu y=302, các thẻ tiếp theo y=398/494/590; cao 86 px, cách 10 px.
- Chi tiết: thẻ Chủ y=96, cao 414 px; thẻ NVBH cao 378 px. Giá trị canh x≈196.
- Form: mã ở y=118; tên y=200; dòng hai cột y=282; các ô cao 42 px. Đã chỉnh độ cao dòng lỗi để A2.2 có các dòng nhập y=200/301/402/503/604.
- Thanh nút đáy y=783, cao 90 px; nút Hủy rộng 118 px và Lưu rộng 231 px ở khung 393 px.
- Thông báo: cao 46 px; danh sách y=805, form y=725. Đã sửa chiều cao thông báo và vị trí so với thanh nút.
- Hộp xóa: x=36, y=330, rộng 321 px, cao 142 px. Đã chỉnh bo góc, khoảng cách nút và dùng mũi tên quay lại dạng nét ngang theo ảnh.
- Không tràn ngang ở 20 ảnh và các trạng thái kiểm tra bổ sung.

## Kiểm tra tương tác và lỗi

Ngoài ảnh render từ view thật, đã kiểm tra trên trang đang chạy:

- Nút Lưu bắt đầu vô hiệu, bật khi đổi giá và vô hiệu lại khi hoàn nguyên.
- Giả lập `fetch` mất mạng khi lưu: thông báo lỗi hiện, giá đã nhập vẫn còn.
- NVBH chỉ có một nút Xem chi tiết trên mỗi thẻ; chi tiết không có Giá nhập.
- Các test kiểm tra SQL sản phẩm của NVBH không chứa cột `cost_price`, đồng thời kiểm tra HTML và context.
- CSDL lỗi, tạo tồn kho lỗi, ghi lịch sử/AuditLog lỗi đều có test; các thay đổi liên quan rollback cùng giao dịch.
- Xóa kiểm tra lại đơn Đang xử lý ở lúc xác nhận, giữ các đơn/tồn/lịch sử khi xóa mềm.
- Phân trang giữ từ khóa và chỉ hiện tối đa ba số trang liền nhau khi dữ liệu có nhiều trang.

## Sai khác và điểm cần chốt

1. **A1.2** vẽ ba trang dù chỉ có hai kết quả: ứng dụng hiển thị số trang thật, nên trường hợp hai kết quả không có thanh phân trang. Đã ghi mặc định trong OPEN_QUESTIONS.
2. Font raster hóa trên Chrome/Windows và nét SVG có sai khác nhỏ khoảng 1–2 px so với PNG Figma; chưa khẳng định khớp từng pixel. Khi không tải được Google Fonts sẽ dùng system-ui.
3. Dữ liệu demo và mã cấp mới phụ thuộc CSDL thực tế, nên tên/thứ tự/mã có thể khác dữ liệu minh họa. Bộ ảnh đối chiếu dùng dữ liệu test cố định để tách việc so bố cục khỏi dữ liệu thật.
4. Theo yêu cầu bổ sung, form thêm sinh mã khi nhập xong tên: hai chữ đầu của từ đầu tiên, bỏ dấu (Cá → CA, Mực → MU, Tôm → TO) + ba số. Mã cũ giữ nguyên; dãy mã có thể có khoảng trống khi hủy. Form sửa giữ nguyên ngưỡng sỉ theo ảnh. Xem [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).

## Tái kiểm tra

```powershell
.venv/Scripts/python.exe tools/render_catalog_review.py
node tools/catalog_ui_review.mjs
```

Lệnh đầu dùng view thật với Django test client trên **CSDL test biệt lập**, không sửa dữ liệu demo đang chạy. Lỗi được giả lập ở tầng dịch vụ/truy vấn; không đưa đường dẫn giả lập lỗi vào ứng dụng. Lệnh thứ hai cần server cục bộ và Chrome DevTools cổng 9222, dùng Node built-ins, không cài thư viện thêm.

Ảnh và manifest nằm trong `artifacts/catalog/` (gitignore), tên PNG trùng tên ảnh nguồn; các trạng thái được mở ở 393 × 873. Log đo DOM: `artifacts/catalog/ui-review.log`. Đây là kiểm tra trực quan và đo DOM, không phải kiểm tra sai khác pixel tự động.

Python thực tế trên máy là 3.13.0; Django 5.2.19. Cần xác minh lại trên Python 3.12 trước khi chốt môi trường triển khai. Prompt 2 không thay đổi model/schema nên không tạo hoặc sửa migration.

Kết quả sau sửa lỗi: `manage.py check` không có lỗi; `manage.py test` đạt **47/47**; `makemigrations --check --dry-run` báo không có thay đổi.

## Sửa lỗi khi người dùng kiểm tra trên Samsung

- Bỏ quy tắc xuống hàng tiêu đề/nút thêm ở màn hình ≤360 px. Điều chỉnh chữ và đệm nút ở màn hình hẹp; giữ cùng hàng ở 320/360/384/393 px, không tràn ngang.
- Sửa luồng AJAX: fetch đã theo redirect và tiêu thụ thông báo Django ở GET đầu, nên không điều hướng GET lần hai. Hiển thị HTML kết quả đã nhận và cập nhật URL, giữ thông báo vàng cuối trang. Bọc script trong hàm riêng để nạp lại trang kết quả không lỗi khai báo biến toàn cục.
- Thêm endpoint POST cấp mã theo tên, yêu cầu quyền Chủ và CSRF; không cấp mã khi vừa mở form. Cùng tiền tố dùng lại mã giữ chỗ, đổi tiền tố cấp lại, server kiểm tra lại theo tên khi lưu.
- Đã kiểm tra script trình duyệt `tools/catalog_regressions.mjs`: bố cục 4 độ rộng, tên Cá/Mực/Tôm, thông báo cập nhật/xóa sau AJAX. Phần phản hồi thành công trong trình duyệt dùng HTML từ view thật với fetch giả lập để không sửa sản phẩm người dùng đang kiểm tra; luồng ghi dữ liệu thật được kiểm tra trong Django test database.
- Ảnh kiểm tra: `artifacts/catalog/regression-*.png`; log: `artifacts/catalog/regressions.log`.
