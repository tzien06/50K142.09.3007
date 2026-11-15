# Module boundaries và hợp đồng refactor — Prompt 10B

## Trạng thái 10C

C1–C6 đã triển khai: constants/text; selectors; orders/quoting.py; core/draft_policy.py, draft_selectors.py, draft_services.py, draft_views.py; reports/exporters.py; static/js/http.js, form-drafts.js, order-drafts.js. Contract và bằng chứng tại [báo cáo 10C](refactor-10c-report.md). Các cụm “đề xuất/chưa tạo” phía dưới lưu quyết định **tại thời điểm 10B**.

Baseline mới có quote(customer_code, cart, order=None, units=None), nháp orders có units và update_order optional units. Các contracts này được giữ. Product unit editable/mặc định Kg; unit sửa đơn readonly; không đổi dữ liệu để đổi chữ hiển thị. Giữ 6 URL cùng methods/input/output/status.

Điều chỉnh persistence được kiểm chứng trong 10C: atomic_write vẫn 6 attempts/backoff cũ và toàn bộ rollback boundary, nhưng dùng core.transactions.write_atomic để SQLite ngoài cùng BEGIN IMMEDIATE trước đọc. Lý do là lỗi khóa tái hiện; không tăng retry/đổi test expected. Context không nhận request, trả context manager, có thể ném OperationalError; mode connection luôn khôi phục, nested atomic vẫn savepoints. Regression kiểm SQL/mode/rollback và 5 vòng last-stock cạnh tranh.

Đối chiếu source HEAD `669ee2b` sau commit 10A. Đã đọc [hiện trạng](current-architecture.md), [trách nhiệm](module-responsibilities.md), [coupling](dependency-analysis.md), [API](api-inventory.md) và [kế hoạch 10A](refactor-plan.md). Tài liệu này chỉ chốt contract; **chưa tạo các module/hàm đề xuất, chưa refactor**. Không thay thế đặc tả SRS/Figma bằng quy tắc mới.

## 1. Ranh giới lớp

| Lớp | Chịu trách nhiệm | Không chịu trách nhiệm / chiều phụ thuộc |
|---|---|---|
| Frontend | Django Templates, CSS, form widgets/labels, JS interactions, render trạng thái, localStorage, gọi HTTP | Không chọn giá chính thức, trừ tồn, quyết định quyền; không coi nút ẩn là bảo mật |
| Views / HTTP | Request/method/CSRF/auth/role, bind forms, gọi selectors/services, map exceptions, context/HTML/JSON/redirect/messages | Không sở hữu công thức giá hoặc tự ghi một phần giao dịch đơn; context labels/pagination links có thể giữ tại đây |
| Services / Business | Quy tắc nghiệp vụ, phép tính thuần, thao tác ghi và transaction | Không import template/menu UI/forms để lấy constants; không nhận HttpRequest trong module mới. ORM/Decimal/domain models được phép |
| Selectors / Read | Query/filter/order, safe projection, đọc tái sử dụng | Không save/update/delete, không cấp sequence, không audit/ghi nháp hoặc reserve tồn. QuerySet đọc có thể lazy; caller phải hiểu nơi DatabaseError có thể phát sinh |
| Forms / Validation | Parse/normalize/bắt buộc/giới hạn/duplicate lookup, errors và widget presentation | Không ghi đơn/tồn/audit/cấp mã; constants business dùng chung không thuộc forms. Duplicate query được phép, vẫn cần DB constraint/transaction chống race |
| API | Hợp đồng của các view JSON hiện có, auth/input/output/status/header | Là HTTP adapter của monolith, không app REST mới, không công thức giá riêng hoặc auth token mới |
| Persistence | Django Models/ORM/SQLite, PK/FK/constraints, save/delete hooks, migrations lịch sử | Không biết menu/template/Figma; không đổi labels/tables/schema chỉ để chia module |

Services gồm hai loại: phép tính không side effect (`sale_price`, `prices`) và lệnh ghi có transaction (`create_order`, `receive`). Selectors chỉ đọc; preview có thể phối hợp selector + phép tính, không nhất thiết nhét toàn bộ preview vào selector. Privacy phải được đảm bảo trước context/serialization; code nội bộ tính giá được đọc cost nhưng không được trả cost cho nhân viên.

Forms hiện có widgets, labels, CustomerForm.redact_phone và ReportFilterForm.clean tính kỳ: đây là hiện trạng được giữ khi trích code, không lý do viết lại tất cả Forms. Một số service/selector hiện ném Http404; giữ mapping/hợp đồng tương thích ở bước đầu, chưa tự đổi exception hoặc policy.

## 2. C1 — Business constants và chuẩn hóa tìm kiếm

- **Module hiện tại:** [catalog/forms.py](../../catalog/forms.py), [customers/forms.py](../../customers/forms.py), [inventory/forms.py](../../inventory/forms.py); caller trong catalog/customers services và orders/reports forms/selectors/views.
- **Trách nhiệm hiện tại:** PRICE_FIELDS/EDIT_FIELDS/ADD_FIELDS và GROUPS dùng cho cả form lẫn business; search_key là helper nằm trong form kho. keyword có validation và thông báo riêng, không đồng nhất với search_key.
- **Sau refactor đề xuất:** `catalog/constants.py`, `customers/constants.py` giữ giá trị domain; `core/text.py` giữ search_key thuần. Forms tiếp tục import/re-export tên cũ khi caller/test còn dùng. Không gom Role model, statuses, regex và mọi giới hạn vào một constants.py toàn cục.
- **Functions/classes liên quan:** ProductForm, MoneyField, CustomerForm, GroupForm, ReportFilterForm; search_key(value), keyword(value). `catalog.services.create_product/update_product` dùng field sets; `customers.services.change_group`, `reports.services.build_report` dùng GROUPS.
- **Input/output:** PRICE_FIELDS là tuple 5 giá, EDIT_FIELDS = name/unit + 5 giá, ADD_FIELDS thêm wholesale_threshold; GROUPS là list thứ tự LE/LETT/SI/SITT và đúng nhãn hiện tại. search_key(str) → str NFC/casefold, đổi en/em dash thành `-`; không bỏ dấu tiếng Việt, không tự trim khác code hiện tại. keyword tiếp tục chuẩn hóa/trim, kiểm tối đa 100 ký tự và regex riêng.
- **Side effects:** constants/search_key không đọc/ghi CSDL, không auth. Không thay kiểu list thành set làm mất thứ tự hoặc sửa constants tại runtime.
- **Exceptions:** hằng số không có exception nghiệp vụ; keyword vẫn ValidationError với nguyên thông báo. Không mở rộng helper để âm thầm nhận None/số thay string.
- **Quyền:** không quyết định quyền; form/view/service caller giữ kiểm quyền hiện có.
- **Test bảo vệ:** catalog `test_invalid_money_and_threshold`, `test_edit_no_change_no_audit_and_immutable_fields`; customers `test_search_unicode_owner_phone_group_and_staff_name_only`; inventory `test_stock_search_empty_invalid_all_unicode`; reports `test_hand_calculated_totals_and_detail`; orders `test_list_filters_and_read_only`. Nếu thiếu kiểm kiểu/thứ tự/helper độc lập thì thêm characterization test trong đợt được phép refactor, không giả định các test này bao phủ hết.

## 3. C2 — Selectors và safe read projections

- **Module hiện tại:** [customers/selectors.py](../../customers/selectors.py), [inventory/selectors.py](../../inventory/selectors.py), [orders/selectors.py](../../orders/selectors.py); list_context/product_detail của catalog.views, list_context của customers.views, listing/overview của inventory.views, order_list_context/home của orders.views còn ORM.
- **Trách nhiệm hiện tại:** đọc an toàn đã có một phần; view còn kết hợp query/filter/pagination với labels/context/return URL.
- **Sau refactor đề xuất:** mở rộng selectors theo app; chỉ tạo `catalog/selectors.py` khi trích query catalog. Query nhận filter đã parse, page/role/user cần thiết, không nhận request. View giữ messages/labels/links/render. Không đổi SQL/Python filtering và pagination trong cùng commit chỉ để tối ưu.
- **Functions/classes liên quan:** customer_data(code,user), stock_rows(), orders.selectors.customers(query), products(), order_data(code), Paginator trong các list_context. Chưa có tên selector mới bắt buộc; API nội bộ mới phải được ghi cụ thể trong PR, không đổi wrapper hiện hành trước khi chuyển caller.
- **Input/output phải giữ:**

| Hàm/vùng | Đọc vào | Trả về hiện tại / giới hạn |
|---|---|---|
| customer_data | code, user | dict code/name/address/note/group_id/group__name; CH thêm phone/total_orders/total_revenue; BH không lấy và không trả các trường đó |
| stock_rows | không tham số | list dict code/product_id/product__name_key/name/quantity/minimum/updated_at/status/badge; Decimal/datetime chưa phải JSON string; không có giá |
| orders.customers | query string | tối đa 20 dict code/name/group_id/group__name; tìm tên, không phone; name_key bị loại khỏi row trả về |
| orders.products | không tham số | list code/name/unit/stock__quantity, chỉ sản phẩm đang kinh doanh, thứ tự created_at/code |
| order_data | code | dict thông tin đơn + items và editable; items không có cost_price_at_sale; không có phone khách |
| List trong views | q/group/start/end/status/page tùy app | catalog 4 dòng; khách CH 3/BH 4; đơn 3; thứ tự và cửa sổ trang giữ nguyên, query string không mất filter |

- **Side effects:** chỉ SELECT/đánh giá QuerySet; không cập nhật updated_at, Draft hoặc IdentifierSequence, không đặt chỗ tồn. Overview count là dữ liệu đọc, badge là projection để UI dùng; nếu tách classifier thì cả Stock.status và projection phải giữ cùng ranh giới `quantity <= minimum`.
- **Exceptions:** customer_data/order_data đang Http404 khi không tìm thấy; DatabaseError đi lên caller; catalog detail không thấy hiện map 404 ở view. Giữ chỗ bắt lỗi và status hiện tại, không bọc mọi exception thành list rỗng.
- **Quyền:** view chặn role trước query; selector cần user để chọn safe fields vẫn phải nhận user/role rõ ràng, không lấy từ biến global. Không phải mọi selector hiện tự authorize; không tuyên bố service/selector là endpoint bảo mật độc lập.
- **Test bảo vệ:** catalog `test_sales_context_response_and_sql_never_include_cost`, `test_unicode_search_pagination_newest_first_and_read_only`; customers `test_owner_detail_has_totals_with_completed_revenue_only`, `test_staff_projection_html_context_sql_and_no_aggregates`, `test_list_order_pagination_and_read_only`; inventory `test_read_only_and_prices_never_projected`, `test_lookup_status_boundaries_and_initial_selection`; orders `test_staff_privacy_in_all_responses`, `test_list_filters_and_read_only`. Giữ cả kiểm SQL/context/response hiện có.

## 4. C3 — Order quote / pricing và ranh giới ghi đơn

- **Module hiện tại:** [orders/views.py](../../orders/views.py):quote/preview/form; [orders/services.py](../../orders/services.py):parse_cart/sale_price/prices và write services; selectors cho order/products/customer.
- **Trách nhiệm hiện tại:** quote đọc khách/đơn/sản phẩm, dùng cùng hàm prices với ghi đơn rồi tạo safe_lines; HTTP preview map errors; form SSR cũng dùng quote.
- **Sau refactor đề xuất:** trích quote sang `orders/quoting.py` (hoặc helper dịch vụ đọc rõ tên), giữ `orders.views.quote` wrapper tương thích giai đoạn đầu; pricing vẫn một nguồn trong services. Không thêm lớp quote DTO/repository hoặc công thức JS.
- **Functions/classes và input/output:**

| Hàm hiện tại | Input | Output |
|---|---|---|
| parse_cart(value) | chuỗi JSON hoặc dict, mã string, quantity str/int không bool | dict mã → Decimal, không rỗng, tối đa 100 dòng, lượng >0, <=9999999.99 và tối đa 2 số lẻ |
| sale_price(product,group,quantity) | Product, mã nhóm, Decimal quantity | Decimal giá bán; SI/SITT đủ ngưỡng mới dùng giá sỉ; loyalty LETT/SITT |
| prices(cart,group,products,old=None) | cart Decimal, product map, item map cũ khi sửa | `(lines,total)`; lines nội bộ có Product/cost_price_at_sale, không phải response an toàn |
| quote(customer_code,cart,order=None) | customer code/cart; order dict từ order_data khi sửa | `{customer,items,total}`; quantity/sale_price/subtotal/total thành string; không cost/phone |

Khách của quote mới có group_id; quote sửa chỉ code/name/group__name từ snapshot, không thêm group_id cho “đồng nhất”. Quote cho cart rỗng → items=[] và total='0' khi có khách hợp lệ; parse_cart đơn lẻ vẫn từ chối cart rỗng. `prices` giữ sale_price cũ nếu cùng sản phẩm và **cùng lượng**; lượng đổi áp giá hiện hành theo nhóm snapshot. Cost của dòng cũ giữ cost_price_at_sale; dòng mới lấy product.cost_price. Subtotal làm tròn HALF_UP đơn vị 1 VNĐ; tổng <=999999999. Không tự đổi chính sách định giá/đơn vị thành snapshot khác hành vi hiện tại.

- **Side effects:** sale_price/prices chỉ tính trên dữ liệu đã nhận, không ghi DB; quote có SELECT nhưng không write/khóa/giữ tồn/audit/nháp. Preview không bảo đảm món còn đủ khi bấm Lưu. Ghi đơn vẫn dùng atomic_write: create_order/update_order/delete_order/pay_order kiểm quyền, stock_changes, snapshot/version/idempotency, lịch sử/audit/nháp trong transaction cũ; không trích một phần ghi ra ngoài.
- **Exceptions:** parse_cart/prices/quote ném ValidationError nguyên thông báo; đọc model có thể phát sinh DatabaseError/DoesNotExist; order_data 404. Preview bắt ValidationError → JSON400, DatabaseError → JSON503; không sửa đột ngột exception chưa bắt. Không serialize model/traceback trong lỗi.
- **Quyền:** preview/form chỉ CH/BH; orders.services.permitted tự kiểm active/role trong write operations. Quote không tự nhận actor/authorize ở code hiện tại; caller phải qua cửa quyền. Không thêm quyền xem đơn theo creator vì hiện không có quy tắc giới hạn đó.
- **Test bảo vệ:** orders `test_price_matrix_threshold_and_rounding`, `test_create_snapshot_and_idempotency`, `test_edit_deltas_snapshot_and_stale_version`, `test_missing_invalid_overstock_and_forged_price`, `test_creation_rollback_midway`, `test_pay_no_double_stock_and_finalized_block`, `test_two_people_purchase_last_stock`; reports `test_snapshot_prices_and_customer_group_not_current_values`; thêm characterization shape hai preview nếu thiếu, đặc biệt cart rỗng và group_id.

## 5. C4 — Draft policy / services / HTTP

- **Module hiện tại:** [core/views.py](../../core/views.py):draft_view, [core/drafts.py](../../core/drafts.py):allowed_fields/has_content, core.navigation.FEATURES; orders.views.draft_payload/picker và services ghi/xóa Draft; accounts.views.logout_view đọc nháp notice.
- **Trách nhiệm hiện tại:** schema đã tách nhưng auth/key/resource validation/read/write còn trộn trong view, quyền dựa menu. Orders có đường đọc/ghi nháp qua form/picker khác endpoint JSON.
- **Sau refactor đề xuất:** `core/draft_policy.py` giữ key/role/schema/resource rules; `core/draft_services.py` ghi/xóa, selector/hàm đọc an toàn chỉ đọc; HTTP adapter giữ status/CSRF/JSON. Các file mới là đề xuất. Tên nội bộ gợi ý `read_draft(user,key) -> dict`, `save_draft(user,key,payload) -> None`, `delete_draft(user,key) -> None`; không phải hàm đã tồn tại. Nếu áp dụng, wrapper view vẫn trả đúng payload/ok như cũ. Không ép form/picker đi qua giới hạn endpoint JSON mới làm đổi hành vi đang có.
- **Functions/classes liên quan:** draft_view(request,form_key), allowed_fields(key,role), has_content(key,payload), draft_payload(request,key), Draft, logout_view, các service xóa nháp sau thành công. Giữ allowlist lần đọc, không chỉ lần lưu.
- **Input/output:** khóa `(user, form_key)`; các key/prefix/alias và role theo bảng dưới; payload scalar hiện chấp nhận str/int/float/null, bool lọt isinstance(int) vẫn là hiện trạng; cart là chuỗi JSON. Endpoint POST tối đa 32768 bytes. Không kiểm nháp như đơn đã lưu: cho phép nhập dở/sai để khôi phục; không nhận fields ngoài schema. has_content bỏ unit/product_code/version/submission_key khi xác định rỗng; đơn dùng cart/customer_code. READ trả dict an toàn hoặc `{}`; save rỗng xóa record; delete idempotent.

| Key chính | Vai trò | Ràng buộc đặc biệt |
|---|---|---|
| products / product-edit-code | CH | Không cho BH dù menu products cho BH; edit phải là sản phẩm đang kinh doanh |
| accounts | CH | Không password |
| customer-add / customer-edit-code | CH, BH | Thêm không lưu phone; sửa chỉ CH có phone, customer phải tồn tại |
| inventory-update-code | CH, KHO | Stock gắn sản phẩm đang kinh doanh; quantity/note |
| orders / order-edit-code | CH, BH | cart/customer_code/version/submission_key; edit chỉ đơn đang xử lý |

Giữ alias customers/customer-edit/inventory và hành vi key FEATURES không có schema ở [API 10A](api-inventory.md). Không tự xóa alias/đổi lỗi chỉ vì hiện frontend không gọi.

- **Side effects:** read không sửa updated_at; save/delete chỉ Draft của đúng user/key, không tác động bảng nghiệp vụ. Xóa nháp do save nghiệp vụ phải còn trong transaction nghiệp vụ; helper không tự commit ngoài transaction bao quanh. GET logout chỉ kiểm notice, không “đồng bộ” nháp mới từ client. Generic/order local keys, ưu tiên local, debounce 350 ms, offline retry giữ nguyên.
- **Exceptions:** PermissionDenied/Http404 vẫn map HTML403/404; payload không hợp lệ map JSON400 tại HTTP. Draft view hiện không bắt DatabaseError thành JSON503; không âm thầm chuẩn hóa envelope. Không bổ sung enum exception framework trong refactor đầu tiên.
- **Quyền:** policy riêng thay phụ thuộc menu nhưng phải cho cùng ma trận; user lấy từ session, không tin user_id trong payload; không được đưa raw Draft.payload vào template nếu chưa lọc theo role mới nhất.
- **Test bảo vệ:** core `test_draft_survives_logout_and_is_isolated`, `test_draft_validation_and_permissions`, `test_csrf_for_auth_and_draft_mutations`; core.test_reliability `test_round_trip_after_logout_for_each_editable_form`, `test_empty_drafts_do_not_claim_data_saved`, `test_legacy_draft_reads_strip_passwords_and_private_fields`; customers `test_cancel_draft_isolation_and_role_downgrade_filters_private_phone`; browser draft_reliability trên DB riêng. Characterization bổ sung cần phân biệt endpoint JSON với picker form.

## 6. C5 — Report exporter

- **Module hiện tại:** [reports/services.py](../../reports/services.py):build_report/period_label/workbook_bytes; reports.views.report_context/export; ReportFilterForm; reports.js nhận XLSX hoặc JSON lỗi.
- **Trách nhiệm hiện tại:** đọc+tổng hợp báo cáo, nhãn kỳ, style/serialization workbook trong cùng services.py.
- **Sau refactor đề xuất:** `reports/exporters.py` chứa workbook_bytes(report,summary), nhận report đã tính; giữ wrapper tên cũ tạm thời cho mock/caller. build_report vẫn chỉ một nguồn tính doanh thu/chi phí/lợi nhuận; exporter không tự query/tính lại giá.
- **Functions/classes liên quan:** build_report(data), period_label(data), workbook_bytes(report,summary), ReportFilterForm.clean/parameters, export(request), openpyxl.Workbook.
- **Input/output:** build_report nhận first/last date và product/group optional, trả rows và Decimal revenue/cost/profit. workbook_bytes nhận những keys đó và summary string → bytes XLSX. Tên sheet, header, đơn vị VNĐ, row/group/product order, numeric cells, format/style, freeze/filter/print settings giữ nguyên. Giao diện bảng vẫn triệu VNĐ, không đổi số workbook thành đơn vị triệu.
- **Side effects:** build_report SELECT các OrderItem đơn hoàn tất; lọc ngày lập đơn theo múi giờ Việt Nam; nhóm snapshot; cost từ quantity × cost_price_at_sale, làm tròn theo code hiện tại. workbook_bytes chỉ tạo workbook/BytesIO trong RAM, không ghi DB/file đích, không tải network. Chuỗi bắt đầu `=` được giữ cell type text, không công thức.
- **Exceptions:** export hiện bắt DatabaseError/OSError/ValueError → JSON503; filter/no-data → JSON400; thành công trả XLSX attachment, private/no-store/nosniff. Không đổi sang JSON success. Không cam kết xử lý mọi lỗi openpyxl nếu code hiện tại chưa bắt.
- **Quyền:** CH tại view, exporter thuần không nhận request/user; caller chỉ được gọi sau authorization và safe report construction.
- **Test bảo vệ:** reports `test_hand_calculated_totals_and_detail`, `test_excel_matches_exact_money_and_filters`, `test_excel_product_names_are_not_formulas`, `test_completed_only_and_inclusive_vietnamese_dates`, `test_database_and_export_errors`, `test_owner_only_all_routes_no_private_data_to_staff`, `test_print_and_no_cache`. So workbook semantic/cells/styles, không yêu cầu bytes ZIP giống hệt do metadata thời gian.

## 7. C6 — JavaScript modules và presentation adapters

- **Module hiện tại:** [static/js/app.js](../../static/js/app.js), [static/js/orders.js](../../static/js/orders.js), adapters accounts/catalog/customers/inventory/reports; template base và data attributes.
- **Trách nhiệm hiện tại:** app.js gồm auth/menu/dialog/password/nháp generic; orders.js gồm cart/picker/quote/render HTML/SVG/autocomplete/actions/nháp riêng; các adapter fetch HTML, thay document và báo lỗi.
- **Sau refactor đề xuất:** tách helper transport nháp rồi controller theo form/picker, giữ adapter tại entry cũ; JS thuần, không bundler/framework/thư viện mới. Tên file/helper mới chưa chốt, không tự tạo trong 10B. Không dùng một bộ generic form engine thay mọi flow ngay một lượt.
- **Functions/classes liên quan:** app.js readFields/saveLocal/queueSave/changed, form.flushDraft()/retireDraft(), draft-restored/draft-save-error; orders.js read/save/queue/clearDraft/refresh/renderItems/validatePickerRow/replace; catalog.js updateCode/dirty; reports.js export handler. Các hàm phần lớn trong IIFE, không phải public ES exports hiện có.
- **Input/output:** DOM/form dataset hiện tại, csrf token, field values và response HTML/JSON/blob; kết quả là DOM/state/Promise và sự kiện hiện tại. `flushDraft()` trả Promise chờ restore/save; `retireDraft()` ngừng autosave cũ, không đồng nghĩa tự DELETE server. Local keys `nt-draft:<user>:<key>` và `nt-order:<user>:<key>` giữ nguyên, không trộn hai namespace.
- **Side effects:** timers, listeners, fetch, history/location, localStorage, document replacement, blob download. Phải bind đúng một lần trên document mới, không để form cũ save lại sau success. HTML dòng item và orders/item.html phải giữ cùng chữ/DOM/icon/layout. Không tự chép Product.cost_price vào browser state, không chọn giá theo nhóm ở client. Kiểm lượng/stock trên client vẫn chỉ UX, server tái kiểm lúc lưu.
- **Exceptions:** lỗi network được catch và giữ dữ liệu, bật feedback; HTML lỗi form không coi là JSON, redirect login không coi như success JSON; Promise failure không được xóa nháp. Giữ escaping tên sản phẩm/khách khi dựng innerHTML và lifecycle focus.
- **Quyền:** server session/CSRF quyết định; frontend không mở thêm endpoint hoặc dùng role chip làm policy. Không lưu password vào nháp, không lộ phone/cost qua HTML dựng mới.
- **Test bảo vệ:** node --check, browser draft_reliability/orders_flow và các browser domain trên SQLite riêng; full_ui_review so 165 trạng thái ở 393 × 873; Django privacy/CSRF và production static smoke. Các runner mock chỉ kiểm UI không thay real flow. Chưa có JS unit test framework trong repo; không xem syntax check là test behavior đầy đủ.

## 8. HTTP/API contract được đóng băng

| URL | Method | Role | Input → output |
|---|---|---|---|
| /nhap/<slug:form_key>/ | GET/POST/DELETE | Theo C4 | JSON fields → payload hoặc ok, không đổi schema/key |
| /san-pham/cap-ma/ | POST | CH | JSON name/code_token → code/code_token; tăng IdentifierSequence, không tạo Product |
| /don-hang/khach-hang/ | GET | CH/BH | q cắt tối đa 100 → rows tối đa 20, không phone |
| /don-hang/tinh-tien/ | POST | CH/BH | form customer_code/cart → quote mới |
| /don-hang/<str:code>/tinh-tien/ | POST | CH/BH | form cart và code → quote snapshot sửa |
| /bao-cao/excel/ | GET | CH | filter query → XLSX hoặc JSON lỗi |

Đây là 6 mẫu URL/5 view, không thêm app api/REST. Login bằng session; anonymous 302 tới login, role sai HTML403, CSRF HTML403, method sai 405 khi qua cửa auth. Giữ JSON400/503 được bắt theo từng view, 404 HTML, Cache-Control và attachment; không thống nhất tất cả về một error envelope mới. Đọc [api-inventory.md](api-inventory.md) cho payload đầy đủ. View helper không được đăng ký URL không trở thành endpoint chỉ vì tách file.

## 9. Các giới hạn giữ nguyên và điểm cần quyết định sau

Persistence không đổi accounts.User/app labels/default table names/PK/FK/isActive, model hooks/delete guard, migration lịch sử, IdentifierSequence hoặc SQLite. Không siết quyền service đang dựa HTTP mà chưa có PR thay contract được duyệt; không nới quyền hiện có. Tiền mặt/chuyển khoản vẫn xác nhận thủ công, không QR/webhook.

Chưa rõ tên thành viên và lịch PR thực tế; phân công theo vai trò trong [team-ownership.md](team-ownership.md). File/hàm đích mới là đề xuất có thể chốt khi mở PR, hợp đồng bên ngoài không được đổi. Bool/scalar nháp, sự khác group_id preview, lazy import vòng mã và quyền service không đồng nhất là hiện trạng cần bảo vệ/đánh giá riêng, không “sửa tiện”. Test concurrency có lỗi khóa SQLite trong lượt kiểm tra 10B; xem [nghiệm thu](refactor-acceptance.md), không xem đó là lỗi do refactor vì source chưa đổi.
