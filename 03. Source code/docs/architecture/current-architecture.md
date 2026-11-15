# Kiến trúc hiện tại — Prompt 10C

## Source sau refactor

Baseline `aefb79c`; Django MVT/SQLite giữ nguyên. Bảng dưới mô tả source hiện tại. Phần 10A bên dưới là **snapshot lịch sử**, các số files/tests và ghi chú “chưa có” chỉ áp dụng HEAD cũ.

| Lớp | Module hiện tại |
|---|---|
| FE | base/partials/CSS hiện có; http.js transport; money-input.js/date-input.js utilities; form-drafts.js/order-drafts.js lifecycle riêng; app.js và controllers domain |
| BE | catalog/constants.py, customers/constants.py, core/text.py; services nghiệp vụ; orders/quoting.py dùng services.prices; reports/exporters.py render thuần |
| Read | catalog/selectors.py; customers customer_page/customer_data; inventory stock_rows/filter_rows/overview_data; orders order_page/overview/selected_customer và selectors cũ |
| API | Views hiện có; core/draft_views.py qua alias core.views.draft_view; cùng 6 mẫu URL, methods/payload/status/headers |
| Draft | drafts schema/content; draft_policy quyền/resource độc lập menu; draft_selectors read redaction; draft_services save/delete/picker |
| DB | Models/migrations/app labels/tables giữ nguyên; atomic_write và inventory transaction giữ nguyên; allocator lazy imports giữ theo ngoại lệ 10A |
| QA/Deploy | core/test_architecture.py và runners DB thử; cấu hình/env/requirements không đổi; assets mới dùng collectstatic |

Compatibility imports còn đủ: forms constants/search_key, orders.views.quote, reports.services.workbook_bytes. Picker giữ lưu nháp rỗng khác JSON. Quote mới/sửa giữ khác biệt group_id và optional units. Product unit editable/mặc định Kg; unit sửa đơn readonly. Báo cáo đầy đủ: [10C](refactor-10c-report.md).

Orders vẫn cùng atomic boundary/retry; core.transactions.write_atomic mở BEGIN IMMEDIATE cho SQLite ở transaction ngoài cùng để tránh tranh nâng khóa đọc sang ghi. Mode chỉ đổi trên connection trong context và được khôi phục; nested atomic vẫn savepoint. Không đổi settings/schema. Regression kiểm 5 vòng tranh mua món cuối và rollback; xem báo cáo để phân biệt lỗi trước/sau xử lý.

## Snapshot lịch sử Prompt 10A

Phân tích source tại HEAD `9bc2869` (Prompt 1–9), không refactor. Các đường dẫn dưới đây đã được đối chiếu với repository. Thư mục đề xuất trong [kế hoạch](refactor-plan.md) chưa tồn tại nếu không nằm trong cây hiện tại.

## 1. Hình thức ứng dụng

Đây là Django monolith theo MVT, render HTML phía server, tăng cường bằng JavaScript thuần. Không có SPA, Django REST Framework, REST CRUD tổng quát, JWT hay dịch vụ thanh toán QR. Thanh toán tiền mặt/chuyển khoản được xác nhận thủ công qua cùng thao tác `pay_order`; không có webhook ngân hàng.

```text
Trình duyệt: HTML/CSS + JavaScript + localStorage nháp
    → config/urls.py → urls.py của app → view + decorators
    → forms / selectors / services (mức phân tách tùy app)
    → Django ORM → SQLite
    ← template HTML / JSON phụ trợ / workbook XLSX

Triển khai dự kiến: reverse proxy HTTPS → Gunicorn → config/wsgi.py
Static production: SecurityMiddleware → WhiteNoise → staticfiles/
```

## 2. Cây repository thực tế

```text
manage.py                         CLI Django
config/                           settings.py, urls.py, wsgi.py, __init__.py
accounts/                         models, forms, views, management_views, services,
                                  permissions, urls, tests, migrations/
catalog/                          models, forms, views, services, codes, urls, tests, migrations/
customers/                        models, forms, views, services, selectors, urls, tests, migrations/
inventory/                        models, forms, views, services, selectors, urls, tests, migrations/
orders/                           models, views, services, selectors, urls, tests,
                                  migrations/, templatetags/order_display.py
reports/                          forms, views, services, urls, tests,
                                  templatetags/report_display.py
core/                             models, views, drafts, codes, navigation, validators,
                                  tests.py, test_reliability.py, test_deployment.py,
                                  migrations/, management/commands/
templates/                        base.html, 403.html, partials/ và thư mục theo app
static/css/                       theme, components, auth và CSS từng nhóm nghiệp vụ
static/js/                        app, accounts, catalog, customers, inventory, orders, reports
tools/                            render fixtures, Chrome CDP review, kiểm tra triển khai
scripts/                          backup.ps1, install_backup_task.ps1
docs/                             SRS, thiết kế, chỉ mục/ảnh, review, vận hành
requirements.txt, .python-version, .env.example, .gitignore, README.md, AGENTS.md
```

`reports` không có `models.py`/`migrations/`; `orders` không có `forms.py`. Chưa có app `api`, repository layer, `admin.py`, `apps.py`, `asgi.py`, Dockerfile hoặc workflow CI trong cây đã kiểm tra. Có 64 template HTML, 9 file CSS, 7 file JavaScript ứng dụng. Không dùng Bootstrap/Tailwind. `db.sqlite3`, `.venv/`, `.browser-profile/`, `artifacts/`, `staticfiles/`, `backups/` là dữ liệu/môi trường/đầu ra tại máy, không phải module nghiệp vụ để di chuyển.

## 3. Cấu hình và điểm vào

[settings.py](../../config/settings.py) dùng Django 5.2.19, `.python-version` là 3.12. Runtime kiểm thử máy hiện tại là Python 3.13; không suy ra đã kiểm chứng Python 3.12/Gunicorn Linux từ file khai báo.

- `.env` nạp qua python-dotenv, không ghi đè biến shell. Các biến chuẩn có alias `DJANGO_*` cũ; DEBUG development mặc định True. Production kiểm tra secret/host và chặn wildcard.
- `DATABASE_URL` qua dj-database-url; rỗng dùng SQLite tại BASE_DIR/db.sqlite3. Settings chặn engine khác, timeout SQLite 20 giây, `conn_max_age=0`.
- Session AuthenticationMiddleware, CSRF middleware, thông báo Django, custom User. Không có backend auth tùy chỉnh trong settings: dùng backend mặc định của Django với `USERNAME_FIELD='phone'`.
- HTTPS/cookie/HSTS theo cờ môi trường; tin `X-Forwarded-Proto` chỉ khi bật `TRUST_PROXY_SSL_HEADER`. Static production dùng `STORAGES`/CompressedManifestStaticFilesStorage; development dùng StaticFilesStorage.
- `config/urls.py` gắn 6 prefix nghiệp vụ, trang chủ, đăng nhập/xuất, nháp và `/chuc-nang/<key>/`. Đây là cổng điều hướng kiểm tra vai trò rồi redirect đến các chức năng, không phải API CRUD.

## 4. Module và luồng nghiệp vụ

| App | Vai trò hiện tại | Điểm cần giữ |
|---|---|---|
| accounts | User/Role, đăng nhập/xuất, CRUD nhân viên giới hạn, phân quyền | `views.py` cho auth; `management_views.py` cho quản lý; mật khẩu băm, xóa mềm |
| catalog | Sản phẩm, bốn giá bán/giá nhập, mã sản phẩm, lịch sử giá | Tạo Product + Stock trong giao dịch; sửa ghi PriceHistory/AuditLog; chặn xóa món nằm trong đơn đang xử lý |
| customers | Khách hàng/nhóm, tra cứu theo vai trò, đổi phân loại | Selector không lấy SĐT/tổng của nhân viên; đổi nhóm không sửa snapshot đơn cũ |
| inventory | Tồn kho và lịch sử, tra cứu, nhập thêm, cảnh báo | `receive` atomic, token xác nhận gắn tồn trước, định mức 20% lần nhập mới nhất |
| orders | Giỏ/picker, tạo/sửa/xóa mềm đơn, xác nhận thanh toán | Services giữ transaction, snapshot, idempotency/version và điều chỉnh tồn theo chênh lệch |
| reports | Bộ lọc, tổng hợp doanh thu/chi phí/lợi nhuận, Excel/in | Chỉ đơn hoàn tất; dùng giá nhập đã chụp trong OrderItem; Excel dùng cùng build_report |
| core | Nháp, audit, chuỗi số, điều hướng, validators, management commands | Đang vừa là nền dùng chung vừa biết nhiều app nghiệp vụ qua draft routing và code helpers |

Tạo đơn: `orders.views.form` dựng/kiểm tra dữ liệu đầu vào → `orders.services.create_order` kiểm quyền, UUID, cart → đọc/khóa Customer/Product/Stock → tính giá bằng Decimal → lưu snapshot Order/OrderItem và trừ tồn/StockHistory trong cùng `atomic_write`. Trả thành công mới redirect; thanh toán sau đó không trừ tồn lần nữa.

Preview: `orders.views.preview` → helper `quote` → `services.parse_cart/prices`; kết quả JSON chỉ gồm dữ liệu an toàn. Preview không đặt chỗ/khóa tồn. Picker kiểm tra tồn sớm; thao tác ghi vẫn kiểm tra lại trên server.

Nháp: `core.views.draft_view` xử lý JSON theo user/form; `core.drafts` chứa allowlist/điều kiện nháp có nội dung. `static/js/app.js` hỗ trợ đa số form; `orders.js` có cơ chế riêng. Browser lưu local ngay, debounce server 350 ms, retry/flush; nháp không phải bản ghi bán hàng và không dùng giá do client gửi làm nguồn tính tiền.

## 5. Persistence thực tế

Không có `Meta.db_table` tùy chỉnh trong các models ứng dụng. Tên bảng mặc định hiện tại:

| App | Models → bảng |
|---|---|
| accounts | Role → `accounts_role`; User → `accounts_user` |
| catalog | Product → `catalog_product`; PriceHistory → `catalog_pricehistory` |
| customers | CustomerGroup → `customers_customergroup`; Customer → `customers_customer` |
| inventory | Stock → `inventory_stock`; StockHistory → `inventory_stockhistory` |
| orders | Order → `orders_order`; OrderItem → `orders_orderitem` |
| core | IdentifierSequence → `core_identifiersequence`; AuditLog → `core_auditlog`; Draft → `core_draft` |

Có 13 model ứng dụng; bảng auth/session/contenttypes và bảng M2M quyền của User do Django quản lý riêng, không gộp vào số 13. User có cột `is_active` ánh xạ `isActive`. FK audit/lịch sử dùng AUTH_USER_MODEL và PROTECT; Draft.user dùng CASCADE, unique `(user, form_key)`. Stock.product OneToOne. Order lưu nhóm/tên nhóm, người/thời điểm tạo/sửa/xóa/trả tiền; OrderItem giữ giá bán/giá nhập tại thời điểm bán. Product/Customer có name_key chuẩn hóa; tiền Decimal và lượng kg Decimal.

Xóa mềm có nhiều cách triển khai: User.delete đổi trạng thái; Product.delete đổi trạng thái nhưng luồng web dùng catalog service kiểm tra đơn; Order.delete chủ động chặn để bắt buộc đi qua service hoàn tồn. Không thể thay bằng QuerySet.delete hoặc ModelForm.save một cách cơ học.

Migration hiện tại: accounts 0001; catalog 0001–0003; customers 0001–0002; inventory 0001–0002; orders 0001–0004; core 0001–0002. Các migration lịch sử giá/tồn/dòng đơn phụ thuộc `core.0002_identifiersequence`; nhiều initial migration có `swappable_dependency(AUTH_USER_MODEL)`. Xem rủi ro trong [refactor-plan.md](refactor-plan.md).

## 6. Frontend, test và vận hành

`templates/base.html` tải theme/components/auth CSS, app.js và Google Fonts Inter/Be Vietnam Pro; template base theo app bổ sung assets của app. Partial dùng chung tồn tại nhưng các vùng thẻ/nút và HTML dòng đơn còn được dựng riêng trong template/JS. Điều kiện template chủ yếu là hiển thị vai trò/trạng thái, vòng lặp rows, messages; chưa thấy truy cập ORM hay tự tính giá/tồn trong template. Filter `money`/`millions` định dạng, không quyết định số tiền nghiệp vụ.

Test nằm trong mỗi app và 3 file core, gồm TestCase/SimpleTestCase/TransactionTestCase. Đếm tĩnh thấy 142 hàm `test_*`; số lượng này không thay thế kết quả chạy test. Công cụ `.mjs` dùng Node built-ins/Chrome CDP, không có package.json hoặc trình test JS chuẩn trong cây hiện tại. Một số runner cần server 8000, luồng ghi cần DB riêng/server 8001; không chạy tất cả như test chỉ đọc.

Triển khai mới dừng ở cấu hình và hướng dẫn: requirements, `.env.example`, WSGI, `tools/check_deployment.py`; không có cấu hình hosting/systemd/TLS đã triển khai trong source. Bootstrap/seed/backup là management commands khác mục đích. Lịch backup có script Windows, không thể kết luận lịch đã cài từ việc file script tồn tại. Log/test cũ ở docs là bằng chứng các Prompt trước, không phải chứng nhận production đang chạy.

Xem tiếp: [phân lớp và trách nhiệm](module-responsibilities.md), [coupling](dependency-analysis.md), [API hiện có](api-inventory.md), [thứ tự refactor](refactor-plan.md).

## 7. Xác minh trong Prompt 10A

Đã đọc inventory repository, import AST (cả relative/lazy imports), routes/view JSON, model/migrations, toàn bộ text template/CSS/JS, các lớp test và cấu hình triển khai. `python manage.py check` không có lỗi; `python manage.py test --noinput` qua **142 test**, 94,068 giây, dùng test DB riêng. Biến DEBUG=True chỉ đặt trong tiến trình kiểm thử vì shell của máy có giá trị DEBUG không phải boolean. Không migrate/seed/bootstrap/backup/collectstatic/deploy trong lần phân tích này; không chạy browser runner ghi dữ liệu.

Đã kiểm đường dẫn link nội bộ, code fences và cấu trúc các bước refactor. Git đầu đợt sạch; cuối đợt chỉ tạo đúng 5 file tài liệu `docs/architecture/`, không đổi source/config/assets/schema. Không commit/push. Giới hạn: phân tích tĩnh không thay cho kiểm thử tải/hosting thật, và test đã chạy trên runtime máy hiện có chứ không chứng nhận riêng Python 3.12/Linux.
