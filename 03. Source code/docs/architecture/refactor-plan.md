# Đề xuất kiến trúc và lộ trình refactor

## Tiến độ thực tế Prompt 10C

Các bước constants → selectors → quote → nháp → exporter → JavaScript đã triển khai và kiểm thử. Bước allocator có điều kiện được giữ nguyên vì rủi ro callable/sequence/transaction lớn hơn lợi ích di chuyển; không đổi models/migrations. Công cụ full_ui_review có cấu hình origin/fixture/output roots cho DB thử. Không viết lại toàn bộ tools hoặc chuyển công nghệ.

Các mục tiêu/phạm vi/rủi ro/tests/commit messages bên dưới là kế hoạch gốc để review diff. Kết quả thực tế và phần chưa được chứng nhận: [báo cáo 10C](refactor-10c-report.md). Không tự commit/push/deploy hoặc chuyển sang Prompt 11.

**Chỉ là kế hoạch sau Prompt 10A.** Chờ người dùng kiểm tra/commit và giao Prompt 10B; không tự bắt đầu các bước dưới. Mỗi bước là PR/commit nhỏ, có thể dừng hoặc hoàn tác bằng Git riêng. Không đổi Django 5.2.19, SQLite, app labels/tên bảng/migrations, URL/hợp đồng HTTP, Figma Samsung 393 × 873, quy tắc giá/tồn hoặc thanh toán thủ công. Không QR/REST hóa hệ thống.

## Kiến trúc đích vừa đủ

Giữ bảy app hiện có. HTTP adapter là views/urls, validation đầu vào là forms, query an toàn là selectors, write/transaction và phép tính là services, ORM thuộc models, template/assets thuộc presentation. Không bắt buộc mỗi app phải có đủ mọi file; reports không cần model mới, core không thành “siêu app” gom mọi nghiệp vụ.

```text
config/                           settings.py, urls.py, wsgi.py giữ nguyên vai trò
accounts/                         auth + permissions + employee services
catalog/                          models/forms/views/services; constants.py, selectors.py nếu tách
customers/                        models/forms/views/services/selectors; constants.py nếu tách
inventory/                        models/forms/views/services/selectors; helper trạng thái thuần khi cần
orders/                           models/services/selectors/views;
                                  forms.py và quoting.py nếu qua bước hợp đồng đầu vào
reports/                          forms/views/services; exporters.py nếu tách XLSX
core/                             models/codes/validators/navigation;
                                  text.py, draft_policy.py, draft_services.py, draft_views.py nếu tách
templates/, static/css/            giữ đường dẫn/class/token/layout
static/js/                        tách helper/controller JS thuần từng bước, giữ adapter cũ
*/tests.py, core/test_*.py         giữ discovery trước; chia test package chỉ khi có nhu cầu
*/migrations/                     giữ nguyên
```

Những file mới trong cây này là **đề xuất**, không có sẵn trong 10A. Tên có thể điều chỉnh khi thực hiện nhưng không cần class Service/Repository/DTO, dependency injection container, event bus, Celery hoặc app `api`. Dùng hàm nhỏ và dictionary đã có schema/test rõ là đủ.

## 0. Khóa baseline và hợp đồng trước khi tách

- **Mục tiêu:** có bằng chứng trước/sau và phạm vi rõ cho từng PR.
- **Phạm vi file:** các `*/tests.py`, `core/test_reliability.py`, `core/test_deployment.py`, công cụ browser hiện có; tài liệu API của 10A làm checklist. Chưa di chuyển source.
- **Rủi ro:** runner CDP ghi nháp/đơn trên DB thật; test gắn quá chặt import path; fixture thiếu trạng thái.
- **Test cần chạy:** `python manage.py check`, `python manage.py test --noinput`; ghi status/content type/redirect/schema của 6 mẫu URL; chọn bộ browser phù hợp trên DB riêng.
- **Điều kiện nghiệm thu:** baseline test qua; ma trận CH/BH/KHO và response privacy được khóa; có test token/nháp/đơn concurrent/rollback hiện có; ghi rõ runner cũ chưa tương thích, không chạy hàng loạt trên DB thật.
- **Commit đề xuất:** `test: characterize existing HTTP and draft contracts before refactor`.

## 1. Tách hằng số và chuẩn hóa thuần khỏi forms

- **Mục tiêu:** services/report không cần import Django form để biết field/group/search rules.
- **Phạm vi file:** `catalog/forms.py`, `catalog/services.py` → `catalog/constants.py`; `customers/forms.py`, `customers/services.py`, `reports/forms.py`, `reports/services.py` → `customers/constants.py`; `inventory/forms.py`, `orders/views.py`, `orders/selectors.py` → `core/text.py`. Chia mỗi nhóm thành commit riêng nếu diff lớn; bootstrap chỉ dùng cùng hằng số nếu giữ đúng tên/thứ tự.
- **Rủi ro:** đổi GROUPS làm lệch thứ tự dropdown/báo cáo; đổi NFC/casefold/dấu gạch; phá imports test/tool cũ. Không chuyển constant vào core.models hoặc tạo migration choices chỉ để gom hằng số.
- **Test cần chạy:** catalog/customers/inventory/orders/reports tests và core; thêm test tương đương helper trên tên có dấu/dấu gạch; check + full suite trước merge.
- **Điều kiện nghiệm thu:** value/ordering/field set y hệt, form module có alias tương thích khi cần; service không còn import forms cho các constants đó; không đổi output/schema/không migration mới.
- **Commit đề xuất:** `refactor: extract shared field constants and text normalization`.

## 2. Tách read selectors và formatting khỏi views, theo từng app

- **Mục tiêu:** view tập trung nhận request/role, gọi query, render/redirect; query projections an toàn kiểm thử độc lập.
- **Phạm vi file:** `catalog/views.py`/`catalog/selectors.py` mới; `customers/views.py`/`customers/selectors.py`; `orders/views.py`/`orders/selectors.py`; `inventory/views.py`/`inventory/selectors.py`; có thể giữ context builder trong view. Mỗi app một PR, không đổi tất cả cùng lúc.
- **Rủi ro:** đưa model chứa giá nhập/SĐT vào context; thay filter/order/pagination; đổi status 400/404/503; stock_rows đang mang cả badge UI. Không tự chuyển lọc Python sang SQL/đổi query semantics trong cùng bước.
- **Test cần chạy:** test domain tương ứng, staff privacy, lỗi DatabaseError, filter/date/no-results/pagination; `tools/render_<domain>_review.py` và browser review phù hợp sau khi chuẩn bị test DB.
- **Điều kiện nghiệm thu:** safe fields giữ nguyên, nhân viên không nhận dữ liệu ẩn; cùng bộ dữ liệu cho thứ tự/kết quả/trang như cũ; view vẫn giữ label/đơn vị đúng ảnh; không đổi template/CSS hay route names.
- **Commit đề xuất:** `refactor: isolate catalog read selectors from HTTP views` (đổi tên domain tương ứng từng PR).

## 3. Tách quote và validation đơn khỏi HTTP adapter

- **Mục tiêu:** SSR và JSON preview gọi một helper không nhận request; form/picker giảm parse thủ công.
- **Phạm vi file:** `orders/views.py:quote, form, picker, order_list_context`; `orders/selectors.py`; `orders/quoting.py` hoặc helper cùng services; thêm `orders/forms.py` chỉ cho parse filter/cart/version/UUID cần thiết. Giữ wrapper quote cũ trong giai đoạn tương thích.
- **Rủi ro:** nhóm/giá của đơn sửa thay snapshot bằng dữ liệu hiện tại; vô tình cho client gửi giá; sửa cơ chế định giá lại khi đổi lượng; quote tự trừ/giữ tồn; thay lỗi/kiểu Decimal; nhầm preview sửa với preview tạo.
- **Test cần chạy:** toàn bộ `orders`/`reports`/`core.test_reliability`, đặc biệt giá bốn nhóm/ngưỡng/rounding/snapshot, overstock, UUID idempotency, version stale, concurrent last-stock và rollback; browser orders flow trên DB riêng.
- **Điều kiện nghiệm thu:** hai URL preview giữ nguyên schema (kể cả khác group_id), status/error, giá do services.prices quyết định; preview chỉ đọc, final write vẫn revalidate; ranh giới `atomic_write`, stock_changes và lịch sử không tách ra ngoài transaction.
- **Commit đề xuất:** `refactor: share order quoting and input validation outside views`.

## 4. Tách policy/HTTP/persistence của nháp

- **Mục tiêu:** đổi menu không vô tình đổi quyền nháp; schema và resource policy có một nơi sở hữu rõ.
- **Phạm vi file:** `core/views.py:draft_view`, `core/drafts.py`, `core/navigation.py`, `orders/views.py:draft_payload`; đề xuất `core/draft_policy.py`, `draft_services.py`, `draft_views.py`. Không đổi `config/urls.py` URL/route name; giữ callable tương thích qua wrapper/import nếu cần.
- **Rủi ro:** mất key legacy/prefix, lộ phone/price khi đổi role, reset nháp đang nhập, bỏ kiểm resource active, biến lỗi HTML thành JSON hoặc đổi Cache-Control. Không âm thầm siết bool/scalar hoặc thêm optimistic locking nháp trong refactor giữ hành vi; nếu muốn sửa validation phải là yêu cầu/PR riêng.
- **Test cần chạy:** core draft tests, core.test_reliability, accounts/catalog/customers/inventory/orders draft tests; auth/CSRF/GET-POST-DELETE, payload 32768 bytes, key legacy, resource xóa, role downgrade; browser draft_reliability trên DB riêng.
- **Điều kiện nghiệm thu:** không nhận password/giá/phone ngoài allowlist, dữ liệu theo user giữ nguyên; nháp rỗng/cancel/success/offline hoạt động như trước; localStorage key không đổi; không có migration.
- **Commit đề xuất:** `refactor: separate draft policy persistence and HTTP handling`.

## 5. Tách Excel renderer và helper presentation báo cáo

- **Mục tiêu:** build_report tính đúng một lần, exporter chỉ chuyển report thành workbook.
- **Phạm vi file:** `reports/services.py`, `reports/exporters.py` mới, `reports/views.py`, `reports/tests.py`; period_label có thể giữ nguyên nếu chưa cần tách.
- **Rủi ro:** tính lại revenue/cost ở exporter; rounding khác giữa trang/Excel; bỏ chặn spreadsheet formula injection; đổi print settings/file MIME/tên file.
- **Test cần chạy:** reports tests dữ liệu tính tay, mọi filter/no-data/permission/export/error, formula injection, unit millions; production static smoke nếu chạm đường dẫn tài nguyên (không dự kiến).
- **Điều kiện nghiệm thu:** XLSX giữ số VNĐ, format/rows/totals/style, HTML vẫn theo triệu VNĐ, chỉ CH xuất; cùng cost snapshot và completed-only; không sửa CSS print/UI.
- **Commit đề xuất:** `refactor: extract report workbook rendering from calculations`.

## 6. Giảm vòng phụ thuộc bộ cấp mã, chỉ khi vẫn cần sau các bước trên

- **Mục tiêu:** allocator core không cần biết tên model lịch sử của mọi app.
- **Phạm vi file:** `core/codes.py`, `catalog/models.py`, `inventory/models.py`, `orders/models.py`, `catalog/codes.py`; giữ public wrapper cũ vì có caller/test/import lịch sử cần tương thích.
- **Rủi ro:** import khởi tạo Django, cấp mã trùng/nhảy sai namespace, đổi định dạng CA/MU/DH/CT/history; migration cũ tham chiếu module/manager/validator; nhiều process SQLite tranh chấp. Không dời IdentifierSequence/model hay dữ liệu namespace.
- **Test cần chạy:** core identifier/constraint tests, catalog code reservation/tampering/two-tabs, inventory history, orders concurrency + seed idempotency; `makemigrations --check --dry-run`, migrate trên SQLite tạm mới và bản sao DB cũ, không CSDL thật.
- **Điều kiện nghiệm thu:** cùng namespace/sequence/format, wrappers còn import được; không top-level circular import; không xuất hiện thay đổi schema/migration; mã đã cấp giữ nguyên. Nếu lợi ích nhỏ hơn rủi ro, bỏ qua bước này và giữ lazy wrappers đã được tài liệu hóa.
- **Commit đề xuất:** `refactor: decouple identifier allocation from domain model imports`.

## 7. Tách JavaScript theo chức năng, giữ giao diện

- **Mục tiêu:** module nháp/transport/UI có owner rõ, giảm HTML dựng lặp.
- **Phạm vi file:** `static/js/app.js`, `orders.js`, rồi adapters accounts/catalog/customers/inventory/reports; đề xuất helper JS thuần cùng thư mục, không thêm bundler/library. Template chỉ thay script include nếu thật sự cần trong PR này và có kiểm tra assets; không đổi DOM/class/data attributes/Figma.
- **Rủi ro:** thứ tự defer/khởi tạo/listener sau document.write, form submit bị gọi hai lần, flush/retire race, mất nháp local, đổi vị trí lỗi/thanh đáy, thay Number vào tính tiền chuẩn. Không đồng thời đổi key hoặc chính sách đồng bộ nhiều thiết bị.
- **Test cần chạy:** `node --check` từng file; draft_reliability, orders_flow và browser domain trên DB riêng; render/full UI review 165 ảnh ở 393 × 873; Django full suite; collectstatic production + HTTP static smoke để bắt thiếu file mới.
- **Điều kiện nghiệm thu:** JSON/HTML transport giữ nguyên, không công thức giá mới ở JS; pending/dirty/local/offline/logout khôi phục; snapshot màn hình không lệch; không thêm thư viện UI hay build pipeline.
- **Commit đề xuất:** `refactor: isolate draft transport and order UI controllers` (tách thành nhiều commit nhỏ theo controller).

## 8. Chuẩn hóa công cụ và hướng dẫn nhóm sau khi source ổn định

- **Mục tiêu:** biết runner nào chỉ render, runner nào ghi DB; giảm copy CDP helpers và lỗi script cũ.
- **Phạm vi file:** `tools/*.mjs`, `tools/render_*_review.py`, README/QA docs; không thay management command production để phục vụ fixture.
- **Rủi ro:** port/DB nhầm, account demo trùng tài khoản thật, kết luận thành công từ mocked fixture thay vì real flow.
- **Test cần chạy:** syntax Node/Python; chạy render nhóm và flow trên SQLite thử; check full UI manifest đủ 165 ảnh; Django suite cuối đợt.
- **Điều kiện nghiệm thu:** lệnh setup/DB/port rõ, không gửi schema orders nháp cũ; helper dùng chung không thay kết quả; không chạy seed/reset trên bản lớp đang dùng.
- **Commit đề xuất:** `test: clarify isolated browser review runners and shared CDP helpers`.

## Quy tắc models, labels và migrations

Ưu tiên **không di chuyển models**. Nếu sau này chỉ cần tách file trong cùng app thành models package, phải giữ model được import/discover đúng, `app_label`, tên class, AUTH_USER_MODEL=`accounts.User`, default table names, PK/FK/constraint và quan hệ. Đây là công việc riêng có kiểm chứng migration, không tự kèm trong bước tách views/services.

Không đổi `accounts.User`, `UserManager`/validator callable import paths mà migration cũ có thể serialize/import; giữ shim nếu di chuyển helper. Không sửa migration đã áp dụng để “sạch thư mục”, không xóa/squash migrations trong kế hoạch này, không đổi table bằng RenameModel/AlterModelTable chỉ vì đổi tên module. FK chuỗi, swappable dependency, contenttypes/quyền Django và các bảng M2M cũng cần giữ.

Mỗi bước dự kiến chỉ đổi tổ chức phải cho `makemigrations --check --dry-run` **không có thay đổi**. Nếu sinh migration ngoài dự kiến: dừng PR và xác định lý do, không áp dụng vào DB thật. Thử migrate DB mới và bản sao DB cũ trước khi merge bước có liên quan models/callables; giữ dữ liệu sales, AuditLog, Draft, IdentifierSequence, snapshot và hash mật khẩu.

## Quy trình GitHub đề xuất

Một PR cho một trách nhiệm/domain; ghi file đổi, hợp đồng giữ nguyên, test và ảnh so sánh. Ưu tiên constants → selectors → quote/nháp → exporter → code helpers có điều kiện → JS → tools. Nhánh/commit do nhóm tự thực hiện sau khi duyệt 10A. Thành viên phụ trách orders/inventory review chéo transaction; người phụ trách core/config review policy/auth/assets dùng chung. Không đồng thời sửa các điểm chia sẻ trong nhiều PR chưa merge; không tự động commit/push.
