# 11. Kịch bản trình diễn NT Dried Seafood

Kịch bản khoảng 15–20 phút, dùng dữ liệu demo **local riêng**, không dùng database/tài khoản production. Người trình bày và phân công do nhóm tự điền ở [09](09-TEAM-RESPONSIBILITIES.md); không gán tên hoặc đóng góp giả.

## Chuẩn bị trước buổi demo

1. Giải nén bản nộp, mở thư mục NT_Dried_Seafood. Đọc [README](../../README.md), kiểm Python, cài requirements và chạy check/tests trước buổi học. Nếu package index không có pinned dependencies, giải quyết trước hoặc dùng môi trường đã kiểm chứng; không đổi phiên bản tùy tiện ngay khi trình diễn.
2. Trên Windows chạy `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_test.ps1`. Script dùng artifacts/manual-test/db.sqlite3 riêng; cổng mặc định 8000, có thể chọn -Port 8010. Không trỏ DATABASE_URL vào dữ liệu thật.
3. Kiểm font/mạng, server và cổng; mở Chrome viewport 393 × 873, chuẩn bị thêm desktop. Không mở .env, token, console quản trị hoặc bảng dữ liệu thật khi chia sẻ màn hình.
4. Chuẩn bị các tab tài liệu: kiến trúc [06](06-SYSTEM-ARCHITECTURE.md), ERD [05](05-DATABASE.md), API [04](04-API.md), QA [07](07-TESTING.md), nghiệm thu [10](10-FINAL-ACCEPTANCE.md). Ảnh Figma ở docs/screens, không cần truy cập file Figma online.
5. Dùng nhãn demo nhận biết như “Cá demo buổi nộp”, “Khách demo buổi nộp”; chọn số khách thử chưa trùng trong database demo. Chạy seed lại không reset nội dung đã có hoặc đổi password.

## Tài khoản local

| Vai trò | SĐT | Mật khẩu chỉ dành cho dữ liệu demo local |
|---|---|---|
| Chủ | 0900000001 | Demo@12345 |
| Bán hàng | 0900000002 | Demo@12345 |
| Kho | 0900000003 | Demo@12345 |

Đây là credentials công khai do seed_demo tạo trong DB thử, không phải credentials production. Không thử chúng trên site PythonAnywhere. Nếu demo local cũ có mật khẩu đã đổi thì dùng thông tin local của người vận hành; không đặt lại password ngoài phạm vi đã được phép.

## Trình tự trình diễn

| Thời gian | Thao tác | Kết quả cần giải thích |
|---|---|---|
| 0–2 phút | Giới thiệu mục tiêu, sơ đồ FE → Views/Services/Selectors → ORM → SQLite | 7 app, Django MVT, frontend templates/JS; không REST hóa/QR; quyền ở server |
| 2–3 phút | Login để trống rồi nhập đúng tài khoản Chủ | Errors tiếng Việt, username SĐT10số; mật khẩu hash; dashboard theo role |
| 3–5 phút | Chủ → Sản phẩm → Thêm; nhập tên, rời ô tên, nhập giá 230000 | Mã CAxxx/MUCxx tự sinh đủ5ký tự; giá hiển thị230.000; unit mặc địnhKg, editable; lưu tạoStock0 |
| 5–6 phút | Tìm sản phẩm vừa thêm → Xem chi tiết → Sửa giá → Lưu | Tìm gần đúng, phân trang; nút Lưu thay đổi theo dirty state; lịch sử/audit |
| 6–7 phút | Khách hàng → Thêm → Tìm tên → Chi tiết | Nhóm mặc định Khách lẻ; duplicate SĐT báo lỗi không lộ khách đang giữ số; Chủ xem totals |
| 7–9 phút | Logout có Hủy rồi xác nhận; login Kho → Nhập kho sản phẩm demo | Hủy giữ session; Kho chỉ thấy UC_07; nhập10, Lưu chỉ mở modal trước/sau, xác nhận mới ghi; minimum20%lần nhập |
| 9–12 phút | Login Bán hàng → Tạo đơn → tìm/chọn khách → chọn sản phẩm, nhập2 → Xong → Xác nhận | Tồn hiện trong picker, giá server, cart rỗng total0 không gọi lỗi lặp; lưu trừ tồn2 trong transaction |
| 12–13 phút | Mở chi tiết → hủy modal thanh toán một lần rồi xác nhận | Trạng thái Đã hoàn tất, không trừ tồn lần nữa; tiền mặt/chuyển khoản đều xác nhận tay, không có kết nối ngân hàng |
| 13–14 phút | Tạo thêm một đơn đang xử lý → Xóa xác nhận | Xóa mềm, hoàn tồn đúng một lần; đơn hoàn tất/đã xóa không sửa/xóa tiếp |
| 14–16 phút | Login Chủ → Báo cáo khoảng ngày hôm nay hoặc tháng hiện tại → lọc sản phẩm/nhóm → Excel | Chỉ completed; lợi nhuận từ cost snapshot; bảng triệuVNĐ, Excel VNĐ; không ghép số mẫu vào dữ liệu thật |
| 16–18 phút | BH thử URL /bao-cao/ và /tai-khoan/; Kho thử /don-hang/ | HTTP403 server; BH xem sản phẩm không có giá nhập và khách không có phone/totals |
| 18–20 phút | Form nháp/validation, đổi viewport, giới thiệu tests và backup | Gõ tiền/dán/xóa/giữa chuỗi, ngày8số; logout/login khôi phục nháp; kết quả kiểm thử có phạm vi/giới hạn |

Không sửa/xóa tài khoản đang đăng nhập để minh họa; nếu muốn demo quản lý nhân viên hãy tạo tài khoản **local thử** qua giao diện Chủ rồi xóa mềm tài khoản thử đó. Không truy cập API direct để ghi vào production.

## Ca nhập liệu/validation ngắn

- Product: để trống một giá, nhập tên trùng; lỗi giữ giá hiển thị có dấu chấm, không sửa DB khi form sai.
- Picker: chọn lượng0 hoặc lớn hơn tồn; báo lỗi, không tạo đơn/trừ tồn. Unit sửa dòng readonly giữ màu giao diện.
- Ngày báo cáo: gõ 10112026 →10/11/2026; thử từ ngày sau đến ngày và quan sát validation. Dùng ngày thực hiện demo cho báo cáo có dữ liệu.
- Nhóm khách: chỉ Chủ đổi; chọn lại nhóm hiện tại thì Xác nhận vô hiệu. Đơn cũ không đổi nhóm/giá snapshot.
- Nháp: nhập một tên/giá ở form, quay lại home rồi logout/login và mở lại form. Không dùng password/SĐT thêm khách làm minh chứng nháp vì chúng không được lưu.

## Khi gặp lỗi trong buổi trình diễn

| Hiện tượng | Xử lý an toàn |
|---|---|
| Cổng đang dùng | Chọn -Port khác hoặc dừng đúng server demo đã mở; không tắt tiến trình không rõ nguồn |
| Không login demo | Kiểm đang dùng DB demo/cổng nào; seed không reset password cũ; chuyển sang môi trường demo đã chuẩn bị |
| Chưa có số liệu | Kiểm kỳ lọc và đơn đã hoàn tất, không ép total/dữ liệu để giống ảnh |
| Mất mạng/font/Excel download | Giữ server local, dùng fallbackfont/ảnh PNG, kiểm popup/download; không bấm gửi liên tục |
| Lỗi form/API | Ghi bước tái hiện và thông báo, giữ dữ liệu; không đổi DB/schema hoặc tắt quyền để diễn tiếp |
| PythonAnywhere không truy cập được | Dùng localhost đã chuẩn bị; không thay secret/password/DB hosting ngay trên màn hình |

## Checklist trước và sau

Trước: check/tests qua, database demo riêng, tài khoản đúng, có tồn, kỳ báo cáo đúng ngày, viewport chuẩn, Excel được phép tải, không lộ secret. Sau: logout, dừng đúng runserver bằng Ctrl+C, giữ dữ liệu demo để truy vết nếu có lỗi, không copy DB thử đè DB thật, không để cửa sổ/ảnh ghi lại credentials ngoài demo. ZIP không được tạo lại bằng cách nén cả thư mục đang chạy.
