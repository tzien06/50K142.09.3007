# 01. Tổng quan dự án NT Dried Seafood

Bộ hồ sơ nghiệp vụ/kiến trúc 01–10 được nghiệm thu ở Prompt 10D và chốt tại commit `3ee177d`; Prompt 11 bổ sung kịch bản demo, manifest và báo cáo bản nộp. Đây là website quản lý bán hải sản khô phục vụ đồ án đại học, không phải hệ thống thương mại tải lớn. Trạng thái production trên PythonAnywhere do người dùng cung cấp; các lượt kiểm định/đóng gói không truy cập tài khoản hosting hoặc dữ liệu production.

## Mục tiêu và phạm vi

Quản lý sản phẩm, nhân viên, khách hàng, tồn kho, đơn hàng và báo cáo doanh thu/lợi nhuận; hỗ trợ nhập liệu trên điện thoại và desktop, lưu nháp, lịch sử và sao lưu SQLite. Thanh toán tiền mặt hoặc chuyển khoản đều được nhân viên xác nhận thủ công sau khi kiểm tra; không có QR, webhook, đối soát ngân hàng hoặc trường lưu kênh thanh toán.

| Vai trò | Chức năng |
|---|---|
| Chủ cửa hàng — CH | Toàn bộ chức năng; tạo/xóa nhân viên, thay đổi sản phẩm, phân loại khách, xem báo cáo/giá nhập |
| Nhân viên bán hàng — BH | Xem sản phẩm không giá nhập, khách theo quyền riêng tư, đơn hàng, xem tồn UC_05 |
| Nhân viên kho — KHO | Tổng quan/tra cứu/nhập thêm tồn UC_07; không truy cập sản phẩm có giá hoặc đơn/báo cáo |

Tên đăng nhập là SĐT 10 chữ số. Quyền được kiểm tại server; ẩn nút không thay thế authorization. Khách mới thuộc nhóm LE; bốn nhóm LE/LETT/SI/SITT quyết định giá theo quy tắc hiện có.

## Công nghệ và tổ chức

Python mục tiêu 3.12, Django 5.2.19, SQLite, Django Templates, CSS tự viết, JavaScript thuần, openpyxl, WhiteNoise và Gunicorn cho môi trường Linux thích hợp. Môi trường kiểm định thực tế là Python 3.13.0 trên Windows; chưa chứng nhận runtime 3.12/Linux của hosting.

Bảy app: accounts, catalog, customers, inventory, orders, reports, core. Giữ Django MVT; không tách repository thành các thư mục FE/BE/API/DB hình thức. Không thêm thư viện UI, REST framework hoặc thư viện kiểm thử mới.

## Nguồn yêu cầu

Giao diện: [165 ảnh Figma](../screens/), [chỉ mục](../SCREENS_INDEX.md), [DESIGN](../DESIGN.md). Hành vi: [SRS tóm tắt](../SRS_SUMMARY.md), [SRS đầy đủ](../SRS_FULL.md), [các mặc định và quyết định](../OPEN_QUESTIONS.md). Các yêu cầu bổ sung của người dùng đã được code thực hiện có ưu tiên so với ảnh cũ: BH có mục sản phẩm cuối menu, unit sản phẩm editable/mặc định Kg, unit sửa đơn readonly, nhập tiền và ngày định dạng tự động, footer trắng.

Không mô tả tính năng ở phạm vi SRS tương lai như thể đã có. Đơn hoàn tất mới tính doanh thu; cost snapshot là nguồn tính lợi nhuận. Tồn bị trừ lúc lưu đơn, xác nhận thanh toán không trừ lần hai.

## Các tài liệu bàn giao

[Frontend](02-FRONTEND.md) · [Backend](03-BACKEND.md) · [API](04-API.md) · [Database/ERD](05-DATABASE.md) · [Kiến trúc](06-SYSTEM-ARCHITECTURE.md) · [Kiểm thử](07-TESTING.md) · [Triển khai](08-DEPLOYMENT.md) · [Phân công](09-TEAM-RESPONSIBILITIES.md) · [Nghiệm thu cuối](10-FINAL-ACCEPTANCE.md).

Bổ sung Prompt 11: [Kịch bản demo](11-DEMO-SCRIPT.md) · [Submission manifest](12-SUBMISSION-MANIFEST.md) · [Báo cáo bản nộp](13-FINAL-SUBMISSION-REPORT.md). Kết quả 10D được giữ là lịch sử; trạng thái ZIP/cài sạch mới nhất nằm ở tài liệu13.
