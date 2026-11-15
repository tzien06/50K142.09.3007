# Đối chiếu khách hàng — Prompt 4

Ngày: 13/11/2026. Đã mở **toàn bộ 50 ảnh D.* trong docs/screens/** trước khi viết màn hình: 18 ảnh tra cứu/chi tiết, 11 ảnh thêm, 14 ảnh sửa và 7 ảnh phân loại. Đã mở bản dựng từng trạng thái ở **393 × 873**, Chrome 156, DPR 1, Inter tải thành công; kiểm tra bổ sung 320/360 px.

## Trạng thái đã đối chiếu

| Ảnh | Trạng thái |
|---|---|
| D.1.01–D.1.04 | Danh sách Chủ, gõ tên/SĐT chưa tìm, mở dropdown bốn nhóm |
| D.1.05–D.1.08 | Kết quả tên/SĐT/nhóm và không có kết quả |
| D.1.09–D.1.10 | Lỗi tải ban đầu và lỗi tìm kiếm Chủ |
| D.1.11 | Chi tiết Chủ, có SĐT và tổng đơn/doanh thu |
| D.1.12–D.1.17 | Danh sách/tìm tên/trạng thái trống/lỗi của NVBH, không có SĐT |
| D.1.18 | Chi tiết NVBH: tên, địa chỉ, ghi chú, nhóm; một nút Sửa |
| D.2.01–D.2.02 | Form thêm trống và đã nhập; nhóm mặc định Khách lẻ chỉ đọc |
| D.2.03–D.2.07 | Trống tên/SĐT/cả hai, sai độ dài và trùng SĐT |
| D.2.08–D.2.09 | Thêm thành công theo hai vai trò, thông báo nâu |
| D.2.10–D.2.11 | Nút Hủy được nhấn/hover và trở về danh sách |
| D.3.01–D.3.02 | Form sửa Chủ và NVBH với mặt nạ SĐT cố định |
| D.3.03–D.3.08 | Các lỗi trống/sai/trùng dữ liệu theo quyền |
| D.3.09–D.3.10 | Cập nhật thành công, quay về chi tiết theo quyền |
| D.3.11–D.3.14 | Hủy sửa, không lưu thay đổi, quay lại chi tiết |
| D.4.01 | Nhóm hiện tại được chọn, Xác nhận vô hiệu |
| D.4.02–D.4.03 | Chọn Lẻ thân thiết/Sỉ, Xác nhận bật |
| D.4.04–D.4.05 | Đổi nhóm thành công hoặc lỗi, nhóm cũ giữ nguyên khi lỗi |
| D.4.06–D.4.07 | Hủy/đóng hộp, chi tiết giữ nguyên |

## Các mốc đã đo và sửa

- App bar cao **66 px**; tiêu đề danh sách x≈56, màn hình con x≈48.
- Thẻ tìm kiếm y=80, cao 196 px; ô tên y=114, nhóm y=170, nút tìm y=220. Dropdown có đủ bốn nhóm và lựa chọn Tất cả nhóm, không dùng thư viện UI.
- Thẻ danh sách đầu y=332; Chủ cao 112 px, NVBH cao 88 px. Đã chỉnh chiều cao thẻ và phân trang NVBH theo ảnh.
- Form thêm: thẻ y=80, cao 463 px; các ô tên/SĐT/địa chỉ y=146/220/294, ghi chú y=368 cao 72 px; nhóm mặc định y=472. Đã bỏ tay nắm resize của textarea và chỉnh khoảng cách trường.
- Khi trống tên, SĐT dịch đến y=242 và các trường sau dịch tương ứng; lỗi có viền và chữ đúng theo ảnh. SĐT trùng không hiển thị tên/nhóm khách đang giữ số đó.
- Sửa: các vị trí nhập như form thêm; NVBH có dòng giải thích dưới mặt nạ SĐT, địa chỉ y≈323. Đã tăng đệm đáy riêng form sửa theo ảnh.
- Chi tiết: thẻ y=80, cao tối thiểu 320 px; nhãn x≈29, giá trị x≈150. Các trường bí mật của NVBH không tồn tại trong dữ liệu render.
- Hộp phân loại: x=30, y=150, rộng 333 px, cao 462 px với tên mẫu. Đã chỉnh khoảng cách tiêu đề/tóm tắt/radio, màu nền radio và nút vô hiệu. Tên dài được xuống dòng.
- Thông báo nâu/đỏ ở y=790, cao 44 px; biểu tượng bên trái. D.3/D.4 hiển thị trên thanh nút như ảnh.
- Không tràn ngang trong 50 trạng thái, cũng không tràn ở 320/360 px. Cột desktop kế thừa max-width 480 px từ base.

## Kiểm thử và quyền dữ liệu

**82/82 test đạt**, gồm **20 test khách hàng**. `manage.py check` sạch; `makemigrations --check --dry-run` không có thay đổi. Migration mới `customers.0002_customer_name_key` đã áp dụng; không sửa migration cũ.

Test kiểm tra SQL, context và HTML của NVBH ở danh sách/chi tiết/sửa: không chọn cột phone, không truy vấn Order để tính tổng và không có đối tượng Customer đầy đủ trong context. POST giả mạo phone/group/totals không thay được các trường bị cấm. Nháp được lọc lại theo vai trò, kể cả tài khoản Chủ bị đổi thành NVBH sau khi đã có nháp chứa SĐT.

Khi NVBH thêm khách, server dùng SĐT để kiểm tra/lưu rồi bỏ khỏi form context và HTML trả lỗi; JS chỉ giữ số người dùng vừa gõ trong bộ nhớ. Test đảm bảo lỗi trùng không lộ tên/nhóm khách giữ số. Không lưu SĐT vào nháp thêm hoặc localStorage; nháp sửa có SĐT chỉ Chủ được đọc/ghi.

Test quyền, CSRF, bắt buộc/độ dài, trùng SĐT loại trừ chính khách sửa, race trùng khóa, rollback, hủy, tổng hợp, đổi nhóm không cập nhật Order/OrderItem cũ. Giá bán/giá nhập/nhóm snapshot của đơn cũ giữ nguyên; đơn tạo với nhóm hiện tại sau thay đổi nhận nhóm mới. UC_06 chưa được triển khai trong phạm vi này.

Trình duyệt kiểm tra vô hiệu/bật/vô hiệu lại khi chọn nhóm hiện tại/khác/hoàn nguyên; response trùng SĐT của NVBH không chứa số đã gửi, trong khi ô nhập vẫn giữ số ở bộ nhớ client; kiểm tra thông báo sau AJAX thêm/sửa/đổi nhóm bằng phản hồi HTML từ view thật với fetch giả lập, không ghi Customer/Order vào CSDL đang chạy.

## Sai khác còn lại và mặc định cần chốt

1. Font raster hóa và một số nét SVG trên Windows/Chrome còn khác PNG khoảng 1–2 px. Đây là đối chiếu trực quan và đo DOM, chưa phải so sánh pixel tự động.
2. Dữ liệu thật sắp theo tên Unicode và phân trang theo số dòng thật. Một số ảnh gốc minh họa thứ tự không theo tên hoặc số trang cố định. Bộ ảnh dựng dùng dữ liệu test riêng để đối chiếu bố cục; D.1.07 có thể khác thứ tự hai tên vì cách sắp xếp thực tế.
3. D.2.09 minh họa 3 dòng NVBH, ứng dụng giữ 4 dòng/trang thống nhất D.1.12. D.3.14 minh họa thẻ NVBH co thấp; ứng dụng giữ chiều cao tối thiểu 320 px như D.1.18/D.3.10. Không đổi bố cục chỉ vì vừa bấm Hủy.
4. Địa chỉ NVBH được giữ theo D.1.18/D.3.02; SĐT/tổng đơn/doanh thu bị loại hoàn toàn theo quyền. Cách tính tổng: đếm đơn chưa xóa, doanh thu chỉ đơn hoàn tất. Cần nhóm xác nhận các mặc định trong [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md), mục Prompt 4.

## Tái tạo

```powershell
.venv/Scripts/python.exe tools/render_customers_review.py
node tools/customers_ui_review.mjs
```

Lệnh đầu dùng view thật với Django test client trên **CSDL test biệt lập**, dựng đủ 50 trạng thái và lỗi CSDL giả lập. Lệnh thứ hai dùng Chrome DevTools cổng 9222 và Node built-ins, không cài thư viện. PNG/HTML/manifest/log nằm trong `artifacts/customers/` (gitignore), tên trùng ảnh nguồn.

Môi trường thực tế: Python **3.13.0**, Django **5.2.19**. Cần kiểm thử lại trên Python 3.12 trước khi chốt triển khai.
