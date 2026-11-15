# DESIGN.md: Quy chuẩn giao diện NT Dried Seafood

Nguồn: file Figma "NT Dried Seafood" (mọi màn hình là khung điện thoại **393 × 873 px**) và bộ ảnh PNG trong `docs/screens/`.
Giá trị màu lấy từ chính file thiết kế. Kích thước là giá trị đo trên khung 393 px, làm tròn.

**Nguyên tắc số một: giao diện web phải giống ảnh trong `docs/screens/`.** Nếu `DESIGN.md` và ảnh khác nhau, ảnh đúng.
Không dùng giao diện Bootstrap mặc định, không đổi màu, không thêm bóng đổ hay hiệu ứng mà ảnh không có.

---

## 1. Màu (khai báo thành CSS variables trong `static/css/theme.css`)

| Biến | Giá trị | Dùng cho |
|---|---|---|
| `--bg` | `#FFF7E3` | Nền toàn trang (kem) |
| `--surface` | `#FFFFFF` | Thẻ, ô nhập, hộp thoại |
| `--brand` | `#8C4227` | Thanh tiêu đề, nút chính, chữ tiêu đề và nhãn (nâu) |
| `--accent` | `#EFAC3D` | Nút phụ (Sửa, Xem tất cả), nhãn "Sắp hết", viền thẻ vàng |
| `--soft` | `#FCE9A4` | Thẻ tìm kiếm, khối thông tin, ô biểu tượng, nhãn mã/nhóm (vàng nhạt) |
| `--border` | `#EDCD98` | Viền ô nhập, thẻ trắng, đường kẻ, phân trang |
| `--muted` | `#796455` | Chữ phụ, placeholder, ghi chú nhỏ |
| `--danger` | `#AE2C2A` | Nút Xóa, nhãn "Hết hàng", chữ và viền lỗi |
| `--danger-soft` | `#FBE0DC` | Nền thông báo lỗi, nhãn "Đã xóa" |
| `--disabled-bg` | `#E5E0D9` | Nút bị vô hiệu |
| `--disabled-text` | `#999488` | Chữ trên nút bị vô hiệu |
| `--overlay` | `rgba(0,0,0,.5)` | Lớp phủ phía sau hộp thoại |

Chữ chính trên nền sáng luôn là `--brand`. Chữ trên nền nâu là trắng. Chữ phụ là `--muted`.

## 2. Chữ

- Font: **Inter** (400, 700). Riêng dòng "CỬA HÀNG HẢI SẢN KHÔ" ở trang đăng nhập dùng **Be Vietnam Pro** 700.
- Tải font bằng Google Fonts hoặc tự lưu trong `static/fonts/`; luôn có fallback `system-ui, sans-serif`.
- Cỡ chữ: tiêu đề trang đăng nhập 36/700; lời chào "Xin chào!" 32/700; tên thanh tiêu đề 20/700 (trắng); tiêu đề mục 17/700; nội dung và nhãn trường 15 (nhãn đậm 700, nội dung thường 400); chữ phụ và nhãn nhỏ 12; nhãn trạng thái 12/700.
- Giá trị tiền, số lượng trong khối thông tin hiển thị đậm (700), nhãn bên trái thường (400, `--muted`).

## 3. Bố cục chung

- Thiết kế là **một cột dọc theo điện thoại**. Lề hai bên 16 px; thẻ rộng ≈ 361 px khi màn hình 393 px.
- Trên màn hình lớn: giữ **cột giữa rộng tối đa 480 px**, canh giữa, nền hai bên là `--bg`. Riêng báo cáo (UC_03) được rộng tới 720 px.
- **Thanh tiêu đề** (app bar): nền `--brand`, cao 66 px, chữ trắng 20/700 cách lề trái ≈ 48–54 px. Biểu tượng bên trái:
  - màn hình danh sách, tổng quan: biểu tượng **≡** (mở menu chức năng theo vai trò, có thêm "Đăng xuất");
  - màn hình con (chi tiết, form, kết quả): mũi tên quay lại **‹**.
- **Thanh nút cố định ở đáy** cho form và màn chi tiết: nền `--bg`, đường kẻ trên 1 px `--accent`, hai nút cạnh nhau (nút phụ bên trái, nút chính bên phải).
- Khoảng cách dọc giữa các thẻ: 10–12 px.

## 4. Thành phần

**Thẻ trắng** (danh sách sản phẩm, khách hàng, đơn hàng): nền `--surface`, viền 1 px `--border`, bo 12 px, đệm 13 px.

**Thẻ tìm kiếm / khối thông tin vàng**: nền `--soft`, viền 1 px `--accent`, bo 12 px, đệm 15 px, tiêu đề 17/700 `--brand`, nhãn trường 12/700.

**Ô nhập**: nền trắng, viền 1 px `--border`, bo 10 px, cao 42 px, chữ 15, placeholder `--muted`. Ô chỉ đọc có nền `--disabled-bg`. Khi có lỗi: viền `--danger`. Bắt buộc có dấu `*` sau nhãn. Ô tiền có đơn vị "VNĐ" nằm bên phải trong ô (700, 12).

**Nút** (chữ 15/700, bo 10):

| Loại | Nền / chữ / viền | Ví dụ |
|---|---|---|
| Chính | `--brand` / trắng | Tìm kiếm, Lưu, Xem chi tiết, Xác nhận |
| Phụ | `--accent` / `--brand` | Sửa, Xem tất cả |
| Nguy hiểm | `--danger` / trắng | Xóa, Xác nhận xóa |
| Viền | trắng / `--brand` / viền 1 px `--brand` (hoặc `--accent` ở thanh đáy form) | Hủy, Đóng, Đăng xuất |
| Vô hiệu | `--disabled-bg` / `--disabled-text` | Sửa/Xóa khi đơn đã hoàn tất, Lưu khi chưa đổi gì |

Chiều cao: nút trong thẻ danh sách 30 px; nút tìm kiếm full width 44 px; nút đăng nhập 52 px; nút ở thanh đáy ≈ 44 px.

**Nhãn nhỏ (badge)**, bo 8–10 px, chữ 12/700, đệm ngang 8–9 px:
- Mã sản phẩm, nhóm khách hàng: nền `--soft`, viền `--accent`, chữ `--brand`.
- Trạng thái tồn kho: **Còn đủ** nền `--soft` chữ `--brand`; **Sắp hết** nền `--accent` chữ `--brand`; **Hết hàng** nền `--danger` chữ trắng.
- Trạng thái đơn: **Đang xử lý** nền `--soft` viền `--accent` chữ `--brand`; **Đã hoàn tất** nền `--disabled-bg` chữ `--muted`; **Đã xóa** nền `--danger-soft` chữ `--danger`.
- Trạng thái sản phẩm "Đang kinh doanh": nền trắng, viền `--accent`, chữ `--brand`.

**Phân trang**: `‹ 1 2 3 ›` canh giữa, ô vuông 34 px, bo 8; ô hiện tại nền `--brand` chữ trắng; ô khác nền trắng viền `--border`.

**Hộp thoại xác nhận**: lớp phủ `--overlay` che cả thanh tiêu đề; hộp trắng bo ≈ 20 px, viền 1 px `--soft`, đệm ≈ 18 px, rộng ≈ 345 px, canh giữa dọc. Tiêu đề 17/700 `--brand` (canh giữa với hộp xác nhận, canh trái với hộp xóa tài khoản). Khối tóm tắt bên trong dùng nền `--soft`, mỗi dòng cách nhau bằng đường kẻ 1 px `--border`, giá trị cuối cùng (ví dụ "Tồn sau cập nhật") đậm và to hơn. Hai nút ngang nhau: **Hủy** (viền) trái, **Xác nhận** (chính, hoặc nguy hiểm khi xóa) phải.

**Thông báo thành công**: hoặc thanh `--brand` dưới cùng có dấu ✓ trắng và chữ trắng đậm (ví dụ "Cập nhật tồn kho thành công!"), hoặc khối `--soft` chữ `--brand` đậm canh giữa (ví dụ "Xác nhận thanh toán thành công!"). Làm theo đúng ảnh của từng chức năng.

**Thông báo lỗi**: khối nền `--danger-soft`, viền 1 px `--danger` (khi nằm ở đáy trang), bo 11 px, chữ `--danger` 14/700 kèm biểu tượng ⓘ đỏ. Lỗi từng trường: viền ô nhập đỏ và dòng chữ đỏ nhỏ bên dưới.

**Trạng thái rỗng / không tìm thấy / không tải được**: chữ canh giữa `--muted` 12–15 px (có ảnh riêng cho từng màn hình, làm theo ảnh).

**Biểu tượng**: dạng đường nét mảnh (1.5 px) màu `--brand`, kiểu Lucide/Feather. Nhúng dưới dạng SVG nội tuyến hoặc file trong `static/icons/`. Không tải biểu tượng từ CDN.

## 5. Màn hình đăng nhập (H1.x)

- Khung đầu cao 132 px nền `--brand`, canh giữa: dòng "CỬA HÀNG HẢI SẢN KHÔ" (`--accent`, Be Vietnam Pro 14/700, cách chữ 1 px) và "NT DRIED SEAFOOD" (trắng 26/700).
- Tiêu đề "Đăng nhập" 36/700 `--brand`; dưới là "Nhập thông tin tài khoản để tiếp tục." `--muted` 15.
- Hai trường "Tên đăng nhập" (có biểu tượng điện thoại, dòng gợi ý "Tên đăng nhập là số điện thoại.") và "Mật khẩu" (biểu tượng khóa bên trái, nút ẩn/hiện bên phải). Ô cao 52 px, bo 11 px, viền trắng khi bình thường.
- Nút "Đăng nhập" cao 52 px, chữ 17/700, bo 11 px.
- Lỗi: hai ô viền `--danger` và khối lỗi "Tên đăng nhập hoặc mật khẩu không đúng" nằm giữa ô mật khẩu và nút. Khi bỏ trống, xem ảnh H1.2.
- Cuối trang: đường kẻ `--border`, biểu tượng ⓘ và hai dòng 12 px `--muted`: "Sử dụng tài khoản do Chủ cửa hàng cấp." / "Liên hệ Chủ cửa hàng khi cần hỗ trợ."

## 6. Trang chủ theo vai trò (H1.4 – H1.6)

- Khung đầu cao ≈ 175 px nền `--brand`: "Xin chào!" 32/700 trắng; chip vai trò (bo tròn, nền `--accent` 16% trong suốt, viền `--accent` 60% trong suốt, chữ `--accent` 13/700, có biểu tượng người); dòng "Chúc bạn một ngày làm việc hiệu quả." `--soft` 15/700.
- Tiêu đề mục "Công việc của bạn" 17/700 `--brand`.
- Mỗi chức năng là một thẻ trắng cao ≈ 59 px, viền `--soft`, bo 15: ô biểu tượng 41 px nền `--soft` bo 10, tên chức năng 15/700 `--brand`, mũi tên **›** bên phải.
- Dưới danh sách: ⓘ "Các chức năng được hiển thị theo quyền của tài khoản." (12 `--muted`); nút "Đăng xuất" viền `--brand`, cao 50, bo 13, có biểu tượng thoát.

| Vai trò | Chip | Danh sách chức năng (đúng thứ tự trong Figma) |
|---|---|---|
| Chủ cửa hàng | Chủ cửa hàng | Quản lý sản phẩm · Quản lý tài khoản và phân quyền · Báo cáo doanh thu / lợi nhuận · Quản lý khách hàng · Xem số lượng tồn kho · Quản lý đơn hàng · Quản lý tồn kho |
| Nhân viên bán hàng | Nhân viên bán hàng | Xem số lượng tồn kho · Quản lý đơn hàng · Thêm khách hàng · Tra cứu khách hàng · Sửa thông tin khách hàng |
| Nhân viên kho | Nhân viên kho | Quản lý tồn kho |

## 7. Định dạng dữ liệu hiển thị

- Tiền: dấu chấm phân cách hàng nghìn. Giá sản phẩm: `180.000 VNĐ`. Trong đơn hàng: `3.870.000 đ`, giá bán `1.300.000 đ/Kg`. Báo cáo: thẻ tổng hiển thị `84.500.000` kèm "VNĐ"; bảng chi tiết tính theo **triệu VNĐ** với một chữ số thập phân, dấu phẩy thập phân (`20,4`).
- Ngày: `dd/mm/yyyy`; ngày giờ: `dd/mm/yyyy HH:mm`.
- Số lượng tồn: `60 Kg` (có khoảng trắng và chữ K hoa).
- Mã sản phẩm: 5 ký tự, chữ cái + số (ví dụ `CA001`, `MUC01`). Mã đơn hàng: `DH` + 5 số (ví dụ `DH00130`). Ô mã sản phẩm trong form thêm là chỉ đọc, tự sinh (ví dụ `CA005`).
- Số điện thoại hiển thị liền, không dấu cách: `0912345678`.

## 8. Quy ước khi ảnh không có trạng thái

Nếu một trạng thái không có ảnh riêng (ví dụ lỗi 403), dùng đúng bộ thành phần ở mục 4: thanh tiêu đề nâu, thẻ trắng, thông báo lỗi theo mẫu `--danger-soft`. Không tự sáng tạo phong cách mới.

## 9. Kiểm tra độ giống thiết kế (bắt buộc sau mỗi nhóm màn hình)

1. Mở trang ở độ rộng **393 px** (DevTools, chế độ điện thoại) và đặt cạnh ảnh Figma tương ứng.
2. So từng điểm: màu nền, màu nút, cỡ chữ, bo góc, khoảng cách, vị trí biểu tượng, thứ tự các thành phần, nội dung chữ.
3. Liệt kê chỗ còn lệch và sửa, rồi mới báo xong. Không bỏ qua trạng thái lỗi và trạng thái trống.
