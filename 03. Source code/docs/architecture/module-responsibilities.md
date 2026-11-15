# Phân lớp và trách nhiệm module

## Trách nhiệm hiện tại sau 10C

| Nhóm | Sở hữu |
|---|---|
| FE | http.js renderHTML/replacePage/saveDraft; form-drafts.js generic lifecycle; order-drafts.js NTOrderDraft; app.js auth/menu/dialog; adapters giữ UX; money/date utilities giữ nguyên |
| BE constants | catalog.constants ACTIVE/field sets; customers.constants GROUPS; core.text.search_key; forms re-export |
| BE read | catalog product_page/product_data/in_processing_order; customers customer_page/customer_data; inventory stock_rows/filter_rows/overview_data; orders customers/products/selected_customer/order_data/order_page/overview |
| BE nghiệp vụ | orders.quoting.quote dùng services.prices; services từng app giữ writes/transactions/audit/snapshot; reports.services tính báo cáo |
| BE nháp | draft_policy role/key/resource; drafts schema/content; draft_selectors read redaction; draft_services save/delete/store_picker_draft |
| API | draft_views và views domain nhận request/validation, map HTML/JSON/errors; URL cũ giữ nguyên |
| Export | reports.exporters.workbook_bytes không ORM; services wrapper tương thích |
| DB | Models/migrations/core.codes không thay đổi |
| DB transaction | core.transactions.write_atomic lấy writer slot SQLite trước đọc cho Orders; nested savepoint/mode restore, không đổi schema/retry |
| Testing | core.test_architecture và test/runner hiện có; DB thử riêng |
| Deployment | Settings/requirements/.env/WSGI giữ nguyên, pipeline static nhận assets mới |

Phân chia và bằng chứng tại [báo cáo 10C](refactor-10c-report.md). Phần dưới là **snapshot lịch sử 10A**, các nhận định hỗn hợp/chưa có và số test cũ không phải hiện trạng 10C.

Đối chiếu source HEAD `9bc2869`. Đây là phân loại hiện trạng, không phải yêu cầu mỗi lớp phải thành một app/thư mục riêng. Một nhóm file có thể tham gia nhiều lớp; đánh dấu “hỗn hợp” để lập kế hoạch, không mặc định là lỗi.

## 1. Frontend / Presentation

| File/nhóm | Trách nhiệm |
|---|---|
| `templates/base.html`, `templates/403.html` | Khung trang, assets chung, lỗi quyền/CSRF |
| `templates/partials/*.html` | Appbar, icon SVG, card/input/button, badge, pagination, dialog/notice, bottom actions |
| `templates/accounts/*.html` | Login, danh sách/form nhân viên, xác nhận xóa |
| `templates/catalog/*.html` | Danh sách/chi tiết/form/xóa/lỗi sản phẩm |
| `templates/customers/*.html` | Hai góc nhìn khách, form, nhóm, lỗi |
| `templates/inventory/*.html` | Tổng quan/tra cứu/chọn sản phẩm/nhập thêm/xác nhận/lỗi |
| `templates/orders/*.html` | Tổng quan/tìm/picker/form/chi tiết/dòng hàng/dialog |
| `templates/reports/*.html` | Bộ lọc, dropdown, kết quả, bảng/feedback |
| `templates/core/*.html` | Trang chủ theo vai trò và template developing còn tồn tại |
| `static/css/theme.css` | Biến màu/font/cỡ chữ/bo góc |
| `static/css/components.css`, `auth.css` | Thành phần chung; login/trang chủ |
| `static/css/accounts.css`, `catalog.css`, `customers.css`, `inventory.css`, `orders.css`, `reports.css` | Layout/trạng thái từng nhóm, responsive; reports có print CSS |
| `orders/templatetags/order_display.py`, `reports/templatetags/report_display.py` | Định dạng tiền VNĐ/triệu VNĐ |
| `static/js/app.js` | **Hỗn hợp:** login AJAX, password toggle, menu, dialog focus, nháp generic |
| `static/js/orders.js` | **Hỗn hợp lớn:** cart/picker, autocomplete, render dòng, quote, validation UX, nháp riêng, submit/actions/network |
| `static/js/catalog.js` | Form dirty, gọi cấp mã, submit/xóa, xử lý nháp/network |
| `static/js/accounts.js`, `customers.js`, `inventory.js`, `reports.js` | Interaction theo app, fetch/HTML thay trang hoặc Excel, lỗi và dropdown |

Hợp đồng UI phải giữ: Figma 393 × 873, cột tối đa 480 px, tiếng Việt, class/data attributes, template blocks/includes, tên form và trình tự assets. JS có vai trò UX, không có quyền quyết định giá bán/tồn đã ghi.

## 2. Backend / Business Logic

| File | Trách nhiệm hiện tại và hướng sở hữu |
|---|---|
| `accounts/services.py` | Tạo nhân viên, xóa mềm có actor, giao dịch/xóa nháp; owner-only được chặn ở view |
| `catalog/services.py` | Tạo/sửa/xóa sản phẩm, tạo Stock, lịch sử/audit, chặn đơn đang xử lý; đang import field constants từ forms |
| `catalog/codes.py` | Tiền tố theo tên, ký reservation gắn user, tái sử dụng token; không do JS sinh mã |
| `customers/services.py` | Tạo/sửa khách, chỉ Chủ sửa phone, đổi nhóm; import GROUPS từ forms |
| `customers/selectors.py` | Safe detail projection, tổng hợp đơn/doanh thu chỉ cho Chủ |
| `inventory/services.py` | Nhập thêm, kiểm quyền/tồn cũ, định mức, StockHistory/AuditLog/Draft trong transaction |
| `inventory/selectors.py` | Projection tồn không giá, phân loại trạng thái và badge UI |
| `orders/services.py` | Parse cart, giá, snapshots, stock delta, transaction/retry SQLite, tạo/sửa/xóa/thanh toán, audit/nháp |
| `orders/selectors.py` | Tìm khách theo tên, sản phẩm+tồn, chi tiết đơn an toàn; đang dùng search_key của inventory.forms |
| `reports/services.py` | **Hỗn hợp:** query+tổng hợp báo cáo, nhãn kỳ, dựng XLSX/style/print settings workbook |
| `core/codes.py`, `core/validators.py` | Sequence allocator và validator định dạng; core.codes còn biết model lịch sử của các app |
| `core/drafts.py` | Schema nháp theo key/role, xác định nháp có dữ liệu; chưa là dịch vụ persistence nháp |
| `accounts/forms.py`, `catalog/forms.py`, `customers/forms.py`, `inventory/forms.py`, `reports/forms.py` | Parse/validate đầu vào và widget; duplicate lookup là validation hợp lý, không thay transaction/constraint; reports tính khoảng kỳ trong clean |

Không có `services.py`/`selectors.py` ở core và không có selectors ở catalog/accounts hiện tại. Không có forms ở orders: parse/date/version và gắn lỗi đang ở views/services. Đó là ứng viên phân tách có điều kiện, không tự tạo đủ các lớp cho đồng nhất hình thức.

## 3. API / HTTP Interfaces

| File | Trách nhiệm |
|---|---|
| `config/urls.py`, mỗi `accounts/catalog/customers/inventory/orders/reports/urls.py` | URL mapping và route names; accounts.urls trỏ management_views, auth nằm ở config.urls |
| `accounts/views.py` | Login/logout HTML, session/audit rollback và nháp notice |
| `accounts/management_views.py` | Nhận form nhân viên, danh sách/chọn/xác nhận/redirect/messages |
| `catalog/views.py` | **Hỗn hợp:** list ORM, role projection, tiền/labels, validate orchestration, reservation JSON, context lỗi |
| `customers/views.py` | **Hỗn hợp:** list ORM theo role, detail rows, form sanitization/redaction, group modal, session state sau Hủy |
| `inventory/views.py` | **Hỗn hợp:** mode listing/filter, overview counters, ký/kiểm token, form update, context |
| `orders/views.py` | **Hỗn hợp lớn:** filter/date/pagination, quote/projection JSON, nháp, picker/tồn, form/actions, context |
| `reports/views.py` | Form/report context, routes HTML và Excel có JSON khi lỗi |
| `core/views.py` | **Hỗn hợp:** home/feature redirect, lỗi 403/CSRF, draft HTTP/role/resource/persistence |

Danh sách JSON đầy đủ trong [api-inventory.md](api-inventory.md). Fetch nhận HTML không tự biến endpoint thành JSON API. Không cần REST hóa các form.

## 4. Database / Persistence

`accounts/models.py`, `catalog/models.py`, `customers/models.py`, `inventory/models.py`, `orders/models.py`, `core/models.py` sở hữu model/constraint/FK và một số hành vi save/delete/cấp mã. Toàn bộ `*/migrations/*.py` là lịch sử schema, không phải code có thể di chuyển theo trách nhiệm mới. `__init__.py` các package duy trì import/discovery; không là lớp nghiệp vụ riêng.

Write transaction thuộc services; read ORM nằm cả selectors, views, forms, models và reports.services. Không có repository abstraction. CSDL SQLite do config/settings.py chọn đường dẫn; `IdentifierSequence` cũng là dữ liệu cần giữ, không được reset khi tách helper.

## 5. Authentication / Authorization

| File/nhóm | Trách nhiệm |
|---|---|
| `accounts/models.py` | Custom UserManager, User/Role, phone username, hash và trạng thái tài khoản |
| `accounts/forms.py:LoginForm`, `accounts/views.py` | Authenticate/login/logout qua Django |
| `accounts/permissions.py` | `roles_required`, `RoleRequiredMixin`; mixin có định nghĩa nhưng chưa được sử dụng trong views hiện tại |
| Decorators trên views, `core/navigation.py` | Decorators là cửa quyền thật; navigation là danh mục/menu và hiện còn được draft view dùng làm policy |
| `customers/selectors.py`, projections catalog/orders/inventory, CustomerForm.redact_phone, `core/drafts.py` | Giới hạn dữ liệu trước context/JSON; khác với chỉ ẩn nút |
| `orders/services.py:permitted`, `inventory/services.py:receive` | Kiểm quyền bổ sung tại service; các service còn lại chưa có cùng mức kiểm tra |
| Middleware/settings Django | Session, CSRF, secure cookies, proxy policy; không tự xây token auth |

## 6. Testing / Quality Assurance

| File/nhóm | Trách nhiệm |
|---|---|
| `accounts/tests.py` (15), `catalog/tests.py` (25), `customers/tests.py` (20), `inventory/tests.py` (13), `orders/tests.py` (18), `reports/tests.py` (13) | 104 hàm test theo domain, quyền/privacy, validation, lỗi, transaction, snapshot/report; orders gồm concurrency |
| `core/tests.py` (22), `core/test_reliability.py` (8), `core/test_deployment.py` (8) | 38 hàm test nền/auth/constraints/demo/bootstrap, nháp/audit/backup và deploy |
| `tools/render_*_review.py`, `tools/render_error_fixture.py` | Dựng trạng thái lỗi/thành công để đối chiếu; render nhóm chính tạo test DB riêng |
| `tools/*_ui_review.mjs`, `ui_review.mjs`, `catalog_regressions.mjs`, `home_layout_review.mjs` | CDP browser assertions/screenshots, có scripts cũ gắn endpoint/schema demo cụ thể |
| `tools/orders_flow_review.mjs`, `draft_reliability_review.mjs` | Luồng ghi thật trên DB thử/server 8001; cần setup riêng |
| `tools/full_ui_review.mjs`, `build_ui_audit.py` | Dựng/chụp toàn chỉ mục 165 ảnh và sinh bảng audit; không phải kiểm thử end-to-end nghiệp vụ đầy đủ |
| `tools/check_deployment.py` | collectstatic/check --deploy với test env; vẫn ghi staticfiles/artifacts, không phải lệnh thuần chỉ đọc |

Không suy diễn coverage phần trăm từ số test. Không chạy runner ghi dữ liệu trên db.sqlite3 thật. Tool cũ `ui_review.mjs` gửi `{quantity:'2'}` vào `/nhap/orders/`, hiện không thuộc schema orders — cần kiểm tra trước khi tái sử dụng, chưa sửa trong 10A.

## 7. Deployment / Configuration

`config/settings.py`, `config/wsgi.py`, `manage.py`, `requirements.txt`, `.python-version`, `.env.example`, `.gitignore`; `core/management/commands/bootstrap_prod.py` (reference data + Chủ), `seed_demo.py` (demo, có --with-orders), `backup_db.py` (SQLite online backup/hash/retention); `scripts/backup.ps1`, `install_backup_task.ps1`. Không gộp seed vào bootstrap và không chạy các lệnh vận hành chỉ để kiểm tra tài liệu.

## 8. Documentation và phân công nhóm

`AGENTS.md`, `README.md`, `docs/DESIGN.md`, `SCREENS_INDEX.md`, `SRS_SUMMARY.md`, `SRS_FULL.md`, `OPEN_QUESTIONS.md`, `docs/screens/*.png`, các `UI_REVIEW*.md`, `UI_AUDIT_ALL.md`, `NFR_REVIEW.md`, `BACKUP.md`, `DEPLOYMENT_REVIEW.md` và 5 file `docs/architecture/` của 10A. Đây là đặc tả/quyết định/bằng chứng, không là runtime dependency của web. Source của công cụ QA có thể đọc chỉ mục/ảnh.

Phân công phù hợp: mỗi thành viên sở hữu một domain xuyên suốt views/forms/services/templates/assets/tests; một người điều phối core/config/partials/theme/migrations và review thay đổi cross-app. Đơn hàng/tồn kho và catalog/tồn cần review chéo. Không chia thành “mọi backend”/“mọi frontend” nếu làm các PR nhỏ theo use case thuận tiện hơn. Những file dùng chung chỉ sửa trong một PR tại một thời điểm để giảm conflict.
