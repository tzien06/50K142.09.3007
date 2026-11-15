# 03. Backend Django

## Apps và lớp xử lý

| App | Trách nhiệm và entry points |
|---|---|
| accounts | User/Role; LoginForm; auth views; management_views; employee services; permissions |
| catalog | Product/PriceHistory; ProductForm/MoneyField; constants; safe selectors; reserve_code; create/update/delete_product |
| customers | Customer/CustomerGroup; CustomerForm/GroupForm; constants GROUPS; safe detail/list selectors; create/update/change_group |
| inventory | Stock/StockHistory; ReceiptForm/keyword; stock_rows/filter_rows/overview_data; receive atomic |
| orders | Order/OrderItem; views form/picker/actions/JSON; selectors; quoting.quote; parse_cart/prices/create/update/delete/pay services |
| reports | ReportFilterForm; build_report/period_label; XLSX exporter; HTML/Excel views; không có models |
| core | AuditLog/Draft/IdentifierSequence; menu/text/validators; draft policy/read/write/HTTP; transactions; management commands |

View nhận request, kiểm quyền/method, bind validation, gọi selectors/services và trả HTML/JSON/redirect. Forms kiểm đầu vào, không ghi đơn/tồn. Selectors trả safe projections, không viết database. Services sở hữu write transactions; quote dùng cùng prices với ghi đơn; exporter chỉ render report đã tính.

## Auth và privacy

Django session authentication với USERNAME_FIELD=phone, mật khẩu hash. roles_required bọc login_required và chặn role/active ở server; RoleRequiredMixin tồn tại nhưng không phải cơ chế chính của các view hiện tại. Tài khoản xóa mềm không đăng nhập và không dùng tiếp phiên cũ.

CH được quản lý nhân viên/sửa sản phẩm/đổi nhóm khách/báo cáo. BH không được các thao tác đó; KHO chỉ UC_07. CH/BH dùng UC_05. Kiểm trực tiếp URL và POST/JSON là gate bắt buộc, không dựa menu.

Catalog detail của BH không SELECT/serialize cost_price. Customer response/context/query của BH không có phone, total_orders/total_revenue; form sửa hiện mặt nạ và backend bỏ qua sửa phone/group trái quyền. Quote/order detail không trả cost snapshot hoặc phone. Dữ liệu nội bộ service được đọc để tính nhưng không được phản chiếu vào response ngoài quyền.

## Invariants nghiệp vụ

- Giá: LE/LETT dùng lẻ/lẻ thân thiết; SI/SITT đạt ngưỡng mới áp sỉ tương ứng. Tiền Decimal, HALF_UP theo code. Cùng dòng/cùng lượng lúc sửa giữ giá bán cũ, đổi lượng tính theo rule và nhóm snapshot.
- Tạo đơn lưu nhóm/giá bán/cost, UUID chống gửi lại; ghi Order/OrderItem/tồn/history/nháp trong cùng atomic_write. Edit kiểm version và tồn delta. Xóa mềm hoàn tồn một lần. Pay chỉ trạng thái/actor/time/audit, không trừ tồn.
- SQLite Orders dùng write_atomic, BEGIN IMMEDIATE ở ngoài cùng và savepoint nested, giữ retry/compare-update guard. Không coi select_for_update là row lock thật trên SQLite.
- Nhập kho >0, expected quantity và signed token 900 giây gắn actor/code/qty/note/before; minimum=20% lần nhập gần nhất, history/audit/nháp cùng transaction.
- Report chỉ đơn hoàn tất, ngày lập theo timezone Việt Nam; doanh thu subtotal, chi phí cost snapshot × lượng, không lấy giá hiện tại.
- Draft schemas lọc cả đọc/ghi theo role; policy độc lập menu. Cho phép nhập dở; không validate nháp như đơn thật. Không lưu password; thêm khách không lưu phone vào nháp.

## Error handling và 10D

ValidationError/Http404/PermissionDenied và DatabaseError được map theo từng HTTP adapter; không đổi mọi lỗi sang JSON chung. JSON400/503 chỉ ở các nhánh đã có contract. Form lỗi vẫn HTML giữ input phù hợp quyền; không có endpoint tạo lỗi giả cho người dùng.

10D chỉ tối ưu `orders.selectors.order_data`: lấy items trực tiếp bằng OrderItem.order_id thay vì tải lại Order đầy đủ. Detail từ 3 xuống 2 SELECT, không đổi projection/404/response; regression so một và nhiều dòng. Test đầu dùng sai payload thanh toán action=confirm đã được sửa theo contract confirm=1, không sửa nghiệp vụ để chạy theo test. Chi tiết [07](07-TESTING.md).
