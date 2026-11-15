# Báo cáo triển khai Prompt 10C

Baseline Git sạch, HEAD `aefb79c`. Chỉ triển khai 10C; chưa commit, merge, push hoặc deploy. Không đổi .env/secret, models/migrations, app labels/tables, public URL hoặc CSS. SQLite, Django 5.2.19, thanh toán thủ công giữ nguyên.

## 1. Các vấn đề đã giải quyết

| Contract | Thay đổi thực tế | Rủi ro được bảo vệ |
|---|---|---|
| C1 | catalog/constants.py: ACTIVE và field sets; customers/constants.py: GROUPS; core/text.py: search_key; forms re-export | Thứ tự/kiểu constants, Unicode/dấu gạch, imports cũ |
| C2 | Catalog list/detail/blocking selectors; Customer list selector; Inventory filter/overview helpers; Orders list/overview/selected customer selectors | Safe projection, ordering/pagination, read-only/error timing |
| C3 | orders/quoting.py nhận customer_code/cart/order/units; orders.views.quote còn import được | Một nguồn services.prices, cart rỗng, snapshot, không cost/phone trong response |
| C4 | draft_policy, draft_selectors, draft_services, draft_views; alias URL cũ | Quyền không dựa menu; key/role/resource; read redaction; giữ bool/scalars, picker rỗng khác JSON |
| C5 | reports/exporters.py; services.workbook_bytes wrapper | Không query/tính lại; numeric/text cell, styles và print settings |
| C6 | http.js, form-drafts.js, order-drafts.js; adapters dùng transport chung | Giữ DOM, defer/listeners, local keys, dirty/offline/flush/retire |

Views giữ HTTP orchestration, context/messages và workflow form. Forms giữ validation/widgets/duplicate reads. Services giữ writes/transaction/audit/draft cleanup. Không tạo repository/DTO/REST app hoặc thay công thức tiền.

## 2. Transaction SQLite

Baseline 154 test qua, nhưng sau đó lỗi concurrency cũ từ 10B tái hiện: hai DEFERRED transaction cùng đọc rồi tranh nâng khóa ghi, báo khóa core_identifiersequence/orders_order. Có lượt chạy riêng pass, nên không coi một lần pass là đã sửa.

Đã thêm core.transactions.write_atomic: ngoài cùng trên SQLite mở BEGIN IMMEDIATE, lấy writer slot trước khi đọc snapshot; nested transaction vẫn savepoint, mode connection được khôi phục trong finally. Orders atomic_write dùng helper này; số lần retry/backoff, compare-update tồn, select_for_update, snapshot và atomic rollback giữ nguyên. Không đổi settings hoặc schema. Các giao dịch ghi có thể chờ quyền ghi sớm hơn; SQLite vẫn một writer, không có cam kết tải lớn.

Regression kiểm BEGIN IMMEDIATE/savepoint/khôi phục mode khi lỗi và 5 vòng hai người mua món cuối: mỗi vòng đúng 1 đơn, 1 lịch sử tồn, tồn cuối 0. Allocator lazy imports vẫn giữ theo ngoại lệ ở kế hoạch, không đổi namespace/callable migration.

## 3. Bảo toàn chức năng

- Chọn khách khi tạo đơn, quote rỗng không gọi lặp, preview theo giá server và xác nhận đơn.
- Tiền hiển thị dấu chấm/caret/paste/delete và FormData giá trị nguyên; không format SĐT/lượng/mã.
- Product unit editable/mặc định Kg; unit sửa đơn readonly, cùng màu; không sửa dữ liệu cũ để đổi hiển thị.
- Đơn/tồn/snapshot/version/idempotency/xóa mềm/thanh toán không trừ tồn hai lần.
- Bộ lọc/báo cáo/Excel, auth/logout/role/privacy và nháp offline/đăng nhập lại.

## 4. Kiểm chứng

Logs gốc nằm artifacts/refactor-10c/; không đưa CSDL thử hoặc secret vào Git.

| Lượt kiểm tra | Kết quả |
|---|---|
| Baseline check/test trước sửa | Check sạch; 154/154 test, 97,491 giây |
| Sau extraction lượt 1 | 154 test, 2 errors: thiếu import unicodedata ở nhánh IntegrityError (đã sửa) và SQLite concurrency |
| Sau thêm 8 contracts, trước sửa transaction | Hai lượt 162 test còn 1 concurrency error; 167,268 và 228,337 giây; không bỏ test |
| Sau BEGIN IMMEDIATE | 163/163 test, 203,064 giây |
| Regression transaction lặp | 3 test qua, 17,863 giây; gồm 5 vòng hai writer và test concurrency gốc |
| Final gates | check exit 0; test **164/164 qua, 205,112 giây**; makemigrations --check --dry-run: No changes detected; git diff --check exit 0; 12 JS syntax checks và frontend contracts exit 0; Markdown 0 lỗi |
| Frontend contracts | Node test shared HTML/CSRF/keepalive, untouched cart, dirty/save/retire/picker qua |
| Real browser | orders_flow: create/picker/edit/pay/cancel/delete qua; end_to_end: các domain/3 roles/tiền/Excel/logout tại 393 và 1280 px; draft_reliability: 7 nhóm form fast navigation/offline/logout restore qua |
| Controls và unit | 6 controls qua ở phone/desktop; Product unit editable và mặc định Kg, sửa đơn readonly; date/money/footer/logout fixes được giữ |
| 165 fixtures, 393 × 873 | Bản commit gốc và bản refactor đều dựng/chụp đủ 165, không overflow hoặc network feedback ngoài fixture |
| DOM comparison | 165/165 cùng HTML nghiệp vụ sau loại script includes và token/UUID biến đổi; dom-comparison.json rỗng |
| Pixel comparison | 145/165 ảnh giống từng pixel; 8 ảnh khác scrollbar 4 px ngoài cùng; 12 ảnh khác raster nhỏ 15–159 pixel, cùng text/DOM. Không tuyên bố 165 ảnh pixel-identical |
| Production thử | collectstatic và check --deploy exit 0; W005/W021 do HSTS include-subdomains/preload cố ý False; 6 hashed JS assets được WhiteNoise HTTPS phục vụ đúng bytes, không mở DB |

Đã xem ảnh gốc qua 9 contact sheets chứa toàn bộ docs/screens, và kiểm tra ảnh kết quả đại diện A2.1/F2.2/H1.6 cùng cặp trước/sau F4.1. Các khác biệt Figma có sẵn do yêu cầu bổ sung/dữ liệu minh họa được giữ; không sửa layout/CSS trong refactor. Fixture UI không thay test ghi giao dịch thật.

Final logs: artifacts/refactor-10c/final/results.json, tests.log, migrations.log, diff.log, markdown.json. Browser giao dịch cuối sau restart code mới: orders-flow-final.log và end-to-end-final.log đều qua. DB thử riêng artifacts/refactor-10c/ui.sqlite3; không reset/xóa/seed database đang dùng. Không còn test fail chưa xử lý ở bộ cuối; các failure trung gian được giữ để truy vết.

## 5. Phân công và giới hạn

FE sở hữu assets/templates/widgets; BE sở hữu constants/selectors/quoting/services/exporter; API sở hữu views/contracts/CSRF/errors; DB review transactions/schema invariants; QA sở hữu regression/runners; Deployment kiểm assets/config hiện có. Điểm conflict và dependency cập nhật trong 9 tài liệu 10A/10B, phần lịch sử được đánh dấu rõ.

Không viết lại các controller cart/picker thành framework hoặc di chuyển models. Runtime kiểm tra máy này Python 3.13.0; .python-version vẫn 3.12, chưa xác minh Python 3.12/Linux/HTTPS hosting thật. Không thực hiện Prompt 11.

write_atomic dựa trên transaction_mode của SQLite backend Django 5.2.19 đã kiểm tra tại môi trường cài đặt. Khi nâng Django cần chạy lại contract BEGIN/mode restore; không dùng kết quả này như chứng nhận nhiều instance hoặc tải production. Những giới hạn này không phải tính năng 10C còn dang dở.

## 6. Hướng dẫn review và commit

Đọc git diff và báo cáo, chạy lại `.venv/Scripts/python.exe tools/check_refactor.py`. Không stage .env, artifacts, database, staticfiles hoặc .venv. Không cần migrate cho refactor này; khi tự triển khai cần collectstatic cho assets mới.

Các lệnh sau **chưa được thực hiện**, chỉ để người dùng dùng sau khi duyệt:

```powershell
git diff --check
git status --short
git add catalog core customers inventory orders reports static/js templates/base.html tools docs/architecture
git diff --cached --stat
git commit -m "refactor: enforce module boundaries and preserve HTTP UI contracts"
```

Cách chạy thử tách biệt: `.venv/Scripts/python.exe manage.py runserver 8001 --noreload` với DEBUG=True và DATABASE_URL trỏ artifacts/refactor-10c/ui.sqlite3 đã seed riêng. Không dùng DB này để ghi đè db.sqlite3. Với môi trường localhost hiện có, chỉ cần khởi động lại runserver để nạp modules Python mới.

## 7. Danh sách files thay đổi

<!-- FILES -->

54 files:

- `catalog/constants.py`
- `catalog/forms.py`
- `catalog/selectors.py`
- `catalog/services.py`
- `catalog/views.py`
- `core/draft_policy.py`
- `core/draft_selectors.py`
- `core/draft_services.py`
- `core/draft_views.py`
- `core/test_architecture.py`
- `core/text.py`
- `core/transactions.py`
- `core/views.py`
- `customers/constants.py`
- `customers/forms.py`
- `customers/selectors.py`
- `customers/services.py`
- `customers/views.py`
- `docs/architecture/api-inventory.md`
- `docs/architecture/current-architecture.md`
- `docs/architecture/dependency-analysis.md`
- `docs/architecture/module-contracts.md`
- `docs/architecture/module-responsibilities.md`
- `docs/architecture/refactor-10c-report.md`
- `docs/architecture/refactor-acceptance.md`
- `docs/architecture/refactor-dependencies.md`
- `docs/architecture/refactor-plan.md`
- `docs/architecture/team-ownership.md`
- `inventory/forms.py`
- `inventory/selectors.py`
- `inventory/views.py`
- `orders/quoting.py`
- `orders/selectors.py`
- `orders/services.py`
- `orders/views.py`
- `reports/exporters.py`
- `reports/forms.py`
- `reports/services.py`
- `static/js/accounts.js`
- `static/js/app.js`
- `static/js/catalog.js`
- `static/js/customers.js`
- `static/js/form-drafts.js`
- `static/js/http.js`
- `static/js/inventory.js`
- `static/js/order-drafts.js`
- `static/js/orders.js`
- `templates/base.html`
- `tools/check_deployment.py`
- `tools/check_refactor.py`
- `tools/compare_ui_revisions.mjs`
- `tools/full_ui_review.mjs`
- `tools/refactor_10c_qa_setup.py`
- `tools/test_frontend_modules.mjs`
