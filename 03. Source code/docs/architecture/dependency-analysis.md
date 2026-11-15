# Phân tích coupling và trách nhiệm chồng lấn

## Kết quả xử lý 10C

Đã tháo services → forms lấy constants; orders → inventory.forms lấy helper; core draft → menu FEATURES; views → các read queries đã tách; catalog.views → services.OrderItem; reports calculation → workbook rendering; app/orders controller → draft lifecycle; HTML replacement/POST draft lặp → http.js.

Selectors không import views. Quote dùng một nguồn services.prices, không write/reserve tồn. Exporter không ORM. Draft policy không bị thay quyền khi đổi menu. Các imports cũ có compatibility aliases/wrapper.

Giữ có chủ đích: Orders → Product/Customer/Stock/Audit/Draft cùng transaction; Catalog → OrderItem; Customers/Reports đọc Order/OrderItem; forms duplicate lookups; Http404 hiện có trong service; lazy allocator wrappers theo ngoại lệ 10A. Không phát sinh cycle khởi tạo module từ các modules mới; không chuyển lazy imports lên đầu file hoặc đổi callable paths của migrations.

Orders view giữ workflow/filter validation/error contexts. Orders JS giữ cart/preview/autocomplete/picker/render cùng state, đã tách transport và nháp. Không gom định dạng VNĐ/VND/đ/triệu gây đổi chữ. Lỗi SQLite concurrency đã tái hiện và xử lý bằng core.transactions.write_atomic (BEGIN IMMEDIATE trên SQLite ngoài cùng, giữ retry/savepoints). [Báo cáo](refactor-10c-report.md) ghi các lượt lỗi trước sửa và test lặp sau sửa; không tuyên bố chứng nhận tải lớn.

## Snapshot phân tích trước refactor

Nhận định/số dòng dưới đây lưu lý do refactor tại HEAD 10A, không thay bảng kết quả 10C ở trên.

Phân tích tĩnh tại HEAD `9bc2869`: đọc URL/view/form/service/model/selector, JS/template và các công cụ. Nhận định bên dưới là ứng viên refactor, không phải thay đổi đã thực hiện hoặc kết luận đã có lỗ hổng khai thác.

## 1. Những phụ thuộc có lý do nghiệp vụ

| Bên gọi | Bên được dùng | Lý do |
|---|---|---|
| orders.services | catalog.Product, customers.Customer, inventory.Stock/StockHistory, core.AuditLog/Draft | Một giao dịch bán hàng cần sản phẩm, nhóm khách, tồn và audit |
| catalog.services | inventory.Stock, orders.OrderItem | Tạo tồn cùng sản phẩm; chặn xóa sản phẩm trong đơn đang xử lý |
| customers.selectors | orders.Order | Tổng đơn/doanh thu theo khách cho Chủ |
| reports.services | orders.OrderItem | Báo cáo từ snapshot đơn hoàn tất |
| models nghiệp vụ | AUTH_USER_MODEL/core.codes | Actor, lịch sử và định danh |

Không nên loại mọi import chéo bằng microservices, event bus hoặc repository chung. Monolith/SQLite phù hợp quy mô môn học. Chỉ gom logic về nơi sở hữu rõ ràng, giữ nguyên transaction của đơn và nhập kho.

## 2. Điểm cần ưu tiên

| Mức | Bằng chứng cụ thể | Hệ quả / hướng tách |
|---|---|---|
| Cao | `orders/views.py` 303 dòng: order_list_context, quote, draft_payload, form, picker, action | HTTP, lọc/parse ngày, truy vấn an toàn, workflow và nháp lẫn nhau; đưa query sang selectors, quote sang service query dùng chung, chỉ thêm form ở nơi có hợp đồng đầu vào rõ |
| Cao | `core/views.py:draft_view` dựa `core.navigation.FEATURES`, phân tích prefix và import models của 4 app | Đổi menu có thể làm đổi quyền API nháp; tách policy nháp khỏi nhãn/icon/menu, giữ đủ key cũ và quyền |
| Cao | `static/js/orders.js` 67 dòng nhưng nhiều câu rất dài: render HTML/SVG, fetch quote, autocomplete, cart, picker, nháp, actions | LOC nhỏ không có nghĩa ít trách nhiệm; lỗi state/DOM ảnh hưởng nhiều luồng; tách từng controller/helper sau test hành vi, không viết lại SPA |
| Vừa | `catalog/views.py` 322 dòng: list_context, product_detail, money, add/edit exception mapping, JSON reservation | Query, safe projection và formatting nằm cùng HTTP orchestration; catalog chưa có selectors |
| Vừa | `customers/views.py` 268 dòng: list_context/detail_context/clean_post/form_view/group/cancel | Privacy, query, labels và form lỗi dễ bị thay lệch khi nhóm làm song song; giữ redaction ở server khi tách |
| Vừa | `inventory/views.py` lọc list Python, đếm overview và ký/kiểm receipt token | Context/validation/confirmation đan xen; chuyển query/summary từng phần, giữ token salt/payload/900 giây và kiểm expected |
| Vừa | `reports/services.py` gồm build_report, period_label, workbook_bytes/style | Tính toán và xuất file cùng module; có thể tách exporter thuần nhận report đã tính, không nhân đôi công thức |
| Vừa | `static/js/app.js` 130 dòng: auth AJAX, password/menu/dialog và generic draft | Nền dùng chung phụ thuộc màn cụ thể; tách nháp khỏi hành vi UI theo bước nhỏ |
| Vừa | `core/codes.py` allocator generic và wrappers import PriceHistory/StockHistory/OrderItem bên trong hàm | Core biết app cấp trên; thay đổi import khi tách models có thể sinh vòng khởi tạo |

Các số dòng là snapshot để định vị, không là tiêu chí duy nhất đánh giá thiết kế. `orders/services.py` 201 dòng chứa transaction nhất quán; không tách nhỏ bằng mọi giá làm mất ranh giới atomic.

## 3. Chiều phụ thuộc chưa hợp lý

- `catalog/services.py → catalog/forms.py`: ADD_FIELDS, EDIT_FIELDS, PRICE_FIELDS là hợp đồng domain nhưng đang sống trong module form/widget. Service không cần import forms để biết trường được ghi.
- `customers/services.py → customers/forms.py` và `reports/forms.py`, `reports/services.py → customers/forms.py`: GROUPS là hằng số nhóm dùng chung. Lưu trong forms làm business/report phụ thuộc presentation adapter. Bản bootstrap cũng khai báo lại 4 nhóm.
- `orders/views.py`, `orders/selectors.py → inventory/forms.py:search_key`: chuẩn hóa tìm kiếm không thuộc riêng form nhập kho. Di chuyển helper thuần sang một module rõ mục đích sau khi khóa hành vi NFC/casefold/dấu gạch; không đổi sang tìm không dấu.
- `catalog/views.py` đọc `services.OrderItem` để kiểm trạng thái đơn. Đây là dùng tên re-export tình cờ qua import của service; nên có helper truy vấn rõ ràng, không để view đi xuyên namespace service tới ORM.
- `catalog/services.py`, `accounts/services.py`, `customers/services.py` dùng `django.http.Http404`; domain service biết HTTP. Có thể chuyển dần sang exception domain và map ở view, giữ 404 hiện tại. Chưa cần xây hệ exception/framework chung.
- Services trực tiếp xóa Draft, ghi AuditLog: coupling có chủ đích để thành công nghiệp vụ đồng bộ với nháp/audit. Nếu tách helper vẫn gọi trong transaction cũ; không đưa audit sang tác vụ bất đồng bộ.

## 4. Lặp lại và nơi không nên “tối ưu” cơ học

| Hiện trạng | Đánh giá |
|---|---|
| Pagination cửa sổ 3 số ở catalog/customers/orders views | Lặp nhỏ, có thể helper thuần khi giữ q/group/start/end/status và encode đúng |
| Chuẩn hóa tên trong Product/Customer save, forms và các query | Một phần là bảo vệ từng ranh giới; tách hàm NFC/casefold chung nhưng không bỏ constraint/save normalization |
| Định dạng tiền ở catalog.views.money, customers.views.money, order_display.money, reports.millions và JS | Đơn vị VNĐ/VND/đ/triệu khác nhau theo thiết kế; không gộp làm đổi chữ/rounding |
| `Stock.status` và `inventory.selectors.stock_rows` phân loại tồn giống nhau | Dễ lệch ranh giới bằng định mức; helper domain dùng chung được, badge màu là presentation |
| `core.views.draft_view` lọc fields theo loại rồi lọc lại allowed_fields; `orders.views.draft_payload` có allowlist riêng | Có thể drift schema; hợp nhất contract có test cả nháp cũ/role downgrade trước khi bỏ lọc nào |
| `app.js` và `orders.js` có hai transport nháp, hai key prefix localStorage | Có lý do cart/picker đặc thù; tách transport trước, giữ adapter/state và key cũ để không mất nháp |
| Mỗi JS submit/error thay HTML bằng document.open/write, một số dùng DOMParser | Lặp orchestration; DOM/session/listener lifecycle khác nhau, chỉ gom sau characterization test |
| `orders.views.quote` và ghi đơn đều dùng services.prices | Đây là tái sử dụng đúng; không viết lại công thức ở endpoint/JS khi refactor |

## 5. Forms, model và template

Forms kiểm tra bắt buộc, định dạng, duplicate tồn tại là phù hợp Django; constraint và bắt IntegrityError vẫn cần để chống race. CustomerForm.redact_phone là chính sách response/privacy đang lẫn với form input/widget: ứng viên chuyển thành safe response boundary nhưng phải giữ server không echo số thật, cả khi lỗi. ReportFilterForm.clean tính first/last theo lịch; có thể helper thuần nếu nhiều caller cần, không cần service class chỉ cho một hàm.

Model không import template/JS/views và không biết kích thước Figma. Stock.status dùng nhãn tiếng Việt (domain + display wording), Product/Order dùng status strings; đây không phải phụ thuộc trực tiếp vào HTML. Models có save/delete/cấp mã/normalization, vì thế không chỉ là cấu trúc bảng. Model Order.delete cố ý chặn xóa ngoài service. Không bỏ hành vi này khi đổi tổ chức thư mục.

Template nhiều điều kiện/partial, một số nén thành dòng dài, nhưng chưa thấy công thức quyết định giá, transaction, ORM hay kiểm tồn ghi dữ liệu trong template. UI sử dụng flags do server chuẩn bị (editing, owner, editable, confirm, errors). Cặp `orders/item.html` và chuỗi HTML trong orders.js dễ lệch markup/icon khi chỉ sửa một nơi. `base.html` tải auth.css ở mọi trang: coupling tài nguyên nhỏ, chưa phải lý do đổi pipeline asset.

## 6. JavaScript và tính đúng dữ liệu

`orders.js` gọi preview để nhận giá/tổng; không tự chọn giá theo nhóm hay ngưỡng sỉ. Client có Number/regex để kiểm số lượng, so với `data-available`, cộng lượng khi đổi món, format tiền và khóa nút. Đây chỉ là phản hồi sớm; snapshot tồn có thể cũ. Server picker/services vẫn kiểm tra Decimal, tồn và delta trong transaction. Không xem client check là nguồn tin cậy; cũng không xóa UX validation vì “business chỉ được ở backend”.

`catalog.js` gọi `/san-pham/cap-ma/`, không tự cấp namespace. `inventory.js` gửi form/token; không tự quyết định tồn đã ghi. `reports.js` nhận workbook, không tính doanh thu/lợi nhuận. Client nháp có ưu tiên local theo code hiện tại; thay key/đồng bộ có thể mất hoặc khôi phục bản cũ, cần test offline/reload/user isolation.

## 7. Quyền server và API

Các route nghiệp vụ công khai đều đi qua decorators owner/sales/warehouse; helper không decorator như `form_view`, `listing`, `quote` không được đăng ký trực tiếp trong URLs. Draft dùng login_required + kiểm FEATURES/role/resource + schema. Không thấy csrf_exempt trong code ứng dụng đã rà; POST/DELETE dùng middleware CSRF.

Chưa thống nhất quyền ở service: orders/receive tự kiểm actor, catalog/accounts/customers thường dựa view đã chặn; `change_group` và `delete_product` không nhận actor. Đây là rủi ro khi sau này gọi service từ command/API mới, không phải khẳng định nhân viên đang vượt được HTTP decorators. Nếu muốn bổ sung service permission, đó là thay đổi hợp đồng cần riêng một PR/test, không thực hiện trong đợt refactor thuần cấu trúc.

RoleRequiredMixin chưa được dùng; decorator có kiểm `is_active`, mixin không có điều kiện active tường minh. Django backend còn kiểm active khi lấy user/session; không kết luận mixin là lỗ hổng đang hoạt động. Cần quyết định hợp đồng trước khi áp mixin vào view mới.

Privacy hiện được thực hiện trước template/JSON bằng projection/redaction, không chỉ CSS. Quote có thể lấy Product/OrderItem gồm giá nhập nội bộ để tính nhưng chỉ serialize safe_lines. Đừng nhầm “backend đọc được giá nhập” với “response được phép chứa giá nhập”. API lỗi quyền/login có thể là HTML/redirect, không có một envelope JSON thống nhất; xem inventory API.

## 8. Circular imports: phân biệt module và domain

Đã đọc import AST của Python runtime trong accounts/catalog/customers/inventory/orders/reports/core/config (không migrations/tests để kết luận luồng runtime), gồm relative imports và `from . import services/selectors`.

- Không thấy chu trình import module ở cấp đầu file trong tập đã rà.
- Khi tính cả import bên trong hàm: `catalog.models → core.codes → catalog.models`, tương tự `inventory.models` và `orders.models`. Chiều quay lại nằm trong `price_history_code`, `stock_history_code`, `order_item_code`, nên không đồng nghĩa lỗi circular import lúc khởi động hiện tại.
- Ở cấp app có chiều hai hướng: core dùng domain qua wrappers/nháp, domain dùng core; catalog dùng orders để chặn xóa và orders dùng catalog để lập đơn. App-level cycle không tự chứng minh Python module import lỗi.
- FK dạng chuỗi/AUTH_USER_MODEL và migration dependencies là loại phụ thuộc khác, không được bỏ qua chỉ vì graph Python không có cycle đầu file. Phân tích tĩnh không chứng minh mọi import động qua Django app registry an toàn trong mọi đường chạy.

## 9. Rủi ro QA/deployment

Các test và render tool import/mock tên hàm cụ thể (`orders.views.quote`, service functions, `stock_rows`...) nên di chuyển tên có thể làm test fail vì patch sai đích, không phải lỗi nghiệp vụ mới. Giữ wrapper tương thích trong giai đoạn chuyển tiếp; cập nhật patch targets trong cùng PR nếu cần.

Các CDP runner lặp helper kết nối, hardcode port và account demo; có runner cũ gửi schema nháp không còn hợp lệ. Cần kiểm tra/nhóm lại tài liệu chạy, không thực thi hết trên server thật. `check_deployment.py` là test env, không là production secret hay chứng nhận TLS/volume đã cấu hình. Backup command dùng hàm nội bộ Django SQLite `_functions.register`; dependency framework cần recheck khi nâng phiên bản, chưa đổi Django 5.2.19 trong kế hoạch.
