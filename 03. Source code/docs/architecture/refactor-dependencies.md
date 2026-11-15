# Phụ thuộc và thứ tự thực hiện refactor

## Đã thực hiện trong 10C

B0 baseline → B1 constants/text → B2 selectors → B3 quote → B4 policy/read/write/HTTP nháp → B5 exporter → B6 transport/lifecycle JS → B7 kiểm chứng, trong cùng working tree chưa commit. Scope/risk/test/commit messages bên dưới vẫn là checklist review. Kết quả và giới hạn: [báo cáo 10C](refactor-10c-report.md).

Views → forms/selectors/services; quoting → services.prices/models; exporter → report/openpyxl; draft HTTP → policy/read/write; controllers → transport/lifecycle. Constants/text không phụ thuộc forms/menu. Allocator giữ lazy wrappers theo ngoại lệ kế hoạch; không đổi models/migrations.

Trong B7 đã tái hiện lỗi concurrency cũ và thêm core.transactions.write_atomic cho Orders: BEGIN IMMEDIATE ở SQLite ngoài cùng, giữ retry/savepoint/rollback. Bước này cần DB review và test cạnh tranh lặp, không di chuyển allocator hoặc thay số attempts để che lỗi. Kết quả trước/sau được giữ trong báo cáo.

Prompt 10B tại HEAD `669ee2b`, chỉ lập hợp đồng. Tham chiếu [contracts C1–C6](module-contracts.md), [kế hoạch 10A](refactor-plan.md), [nghiệm thu](refactor-acceptance.md). Các commit message dưới đây là đề xuất cho đợt refactor được giao sau này, không phải lệnh phải thực hiện trong 10B.

## 1. Hướng phụ thuộc được phép

```text
Templates/CSS/JS → HTTP contract (không truy cập ORM)
URL → view → forms / selectors / services
forms → constants / helpers thuần / read ORM cần cho validation
selectors → constants / helpers / models ORM (chỉ đọc)
services → constants / helpers / models ORM / service cùng domain cần thiết
exporter → report data + openpyxl (không query/request/menu)
models → Django + validators/code helpers cần cho persistence
```

Không tạo vòng `services → forms → services`, `selectors → views`, hoặc cho business phụ thuộc FEATURES/menu. View được dựng context presentation sau safe projection. Hàm thuần đặt ở lớp dùng chung phù hợp, không gọi model/query ngay khi import constants. Không cấm các domain gọi nhau khi có nghiệp vụ thật: orders cần Product/Customer/Stock, catalog cần kiểm OrderItem, reports cần snapshot OrderItem.

## 2. Dependency cần tháo hoặc giữ

| Hiện tại | Đích / quyết định | Contract |
|---|---|---|
| catalog.services → catalog.forms field constants | catalog.constants, re-export cũ tạm thời | C1 |
| customers.services/reports.forms/reports.services → customers.forms.GROUPS | customers.constants, giữ đúng kiểu/thứ tự/nhãn | C1 |
| orders.selectors/views → inventory.forms.search_key | core.text helper thuần, không đổi dấu/trim | C1 |
| catalog.views → services.OrderItem | Selector nghiệp vụ đọc rõ ràng, không xuyên namespace | C2 |
| list/detail/overview ORM trong views | Selectors theo app; context/HTTP ở view | C2 |
| quote trong orders.views | Helper đọc+tính, cùng services.prices cho SSR/JSON/write | C3 |
| draft_view → navigation.FEATURES | Policy nháp riêng, giữ đủ role/key/alias/resource | C4 |
| core nháp / orders draft_payload / picker | Cùng quy tắc schema khi tương đương, giữ khác biệt form và JSON | C4 |
| reports.services chứa query/calculation và workbook | Exporter nhận report đã tính, wrapper tương thích | C5 |
| app.js/orders.js hai transport draft | Trích transport có adapter riêng; không đổi local key/state policy | C6 |
| models → core.codes → models qua lazy imports | Giữ hiện tại; không chuyển lazy import lên đầu file | Ngoài ưu tiên C1–C6; bước 6 của 10A là tùy chọn riêng |
| services xóa Draft/ghi AuditLog trong transaction | Giữ đồng bộ/atomic, helper không tạo commit sớm | C3/C4 và invariant chung |

Không có top-level Python module cycle đã thấy ở 10A; các vòng lazy helper mã không phải lý do tự di chuyển models. Form/selector có Http404 hoặc service chưa tự authorize đều là hợp đồng hiện tại, cần PR riêng nếu muốn đổi behavior.

## 3. Trình tự và điểm có thể song song

```text
B0 khóa baseline
  → B1/C1 constants và text
      → B2/C2 selectors theo từng app → B3/C3 quote
      → B4/C4 nháp (tuần tự với B3 vì cùng orders/views.py)
      → B5/C5 exporter (có thể song song với selectors sau B1)
  → B6/C6 JS sau khi API/nháp/server adapters ổn định
  → B7 xác minh tích hợp trước merge cuối đợt
```

C2 và C5 không phụ thuộc nghiệp vụ vào nhau; cần khóa file imports dùng chung trước khi làm song song. C3/C4 không bắt buộc về thuật toán phải lần lượt, nhưng nên merge tuần tự do cùng chạm orders.views/draft integration/tests. C6 có thể khảo sát trước, nhưng không merge thay transport cùng lúc C4 chưa ổn định. Đây là trình tự kỹ thuật, không ủy quyền bắt đầu refactor hay spawn agent trong 10B.

## B0 — Baseline và characterization

- **Phạm vi:** test hiện có, schema/status/header ở api-inventory, fixture/browser liên quan; chỉ thêm characterization tests khi bước refactor được giao.
- **Rủi ro:** lấy log 142 pass cũ làm bằng chứng lượt mới; chạy runner ghi vào DB thật; bỏ qua concurrency fail có sẵn.
- **Test:** check/full suite; concurrency riêng; ghi kết quả từng lượt; bảo vệ quyền/privacy, API shape và đọc không ghi.
- **Tiêu chí hoàn thành:** baseline và known failure được ghi rõ, test thiếu được xác định; không đổi business chỉ để làm baseline xanh. Concurrency chưa giải thích được phải chặn nghiệm thu giao dịch.
- **Commit message đề xuất:** `test: characterize module contracts before structural refactor`.

## B1 — C1 constants và helper thuần

- **Phạm vi:** catalog/forms.py/services.py; customers/forms.py/services.py; reports/forms.py/services.py; inventory/forms.py; orders/selectors.py/views.py. File đề xuất catalog/constants.py, customers/constants.py, core/text.py; không đổi module Role/model.
- **Rủi ro:** đổi thứ tự nhóm, field allowlist, normalization, imports test/tool.
- **Test:** catalog/customers/inventory/orders/reports/core; so tuple/list/labels và normalization. Thêm test helper độc lập nếu thiếu, full suite trước merge.
- **Tiêu chí hoàn thành:** cùng values/order/types/output, forms re-export tạm nếu cần; services không import form chỉ để lấy constants; không migration.
- **Commit message đề xuất:** `refactor: separate business constants and text helpers from forms`.

## B2 — C2 selectors theo domain

- **Phạm vi:** catalog/views.py và selectors mới; customers/views.py/selectors.py; inventory/views.py/selectors.py; orders/views.py/selectors.py. Mỗi domain là sub-PR riêng, không gộp một lần.
- **Rủi ro:** lộ fields, đổi ordering/filter/page, query lazy phát lỗi ngoài vùng bắt; thay status/error vì return [] thay exception.
- **Test:** bộ test domain, SQL/context/response privacy, no-write, filter/pagination/no-results/error; browser/layout nhóm tương ứng trên test DB.
- **Tiêu chí hoàn thành:** read-only, cùng safe data và HTTP/UI; links/labels vẫn ở presentation adapter; không optimize query semantics cùng lượt.
- **Commit message đề xuất:** `refactor: isolate catalog read selectors` (dùng tên domain thật cho từng sub-PR).

## B3 — C3 order quote và validation adapter

- **Phạm vi:** orders/views.py quote/preview/form/picker, selectors/services helpers liên quan; quoting.py và forms.py mới chỉ nếu có nhu cầu đã chốt; giữ write transaction hiện tại.
- **Rủi ro:** lệch Decimal/rounding, nhóm snapshot, giá khi sửa lượng, total string, hình dạng customer mới/sửa; biến quote thành đặt chỗ tồn.
- **Test:** orders/reports/core.test_reliability; price matrix, snapshot, forged price, rollback, version/idempotency/concurrency, preview schema; real order flow DB riêng.
- **Tiêu chí hoàn thành:** SSR và JSON một nguồn giá, output/status như cũ, preview không ghi; write luôn revalidate trong atomic_write. Không chấp nhận concurrency fail chưa điều tra.
- **Commit message đề xuất:** `refactor: extract shared order quoting from HTTP views`.

## B4 — C4 policy và persistence nháp

- **Phạm vi:** core/views.py/drafts.py/navigation.py, orders/views.py:draft_payload/picker, điểm gọi xóa nháp; draft_policy.py/draft_services.py/draft_views.py là đề xuất, không đổi route.
- **Rủi ro:** policy khác menu cũ, nhầm key/user/entity, thiếu redaction khi đọc, mất alias, JSON/form validation bị gộp sai; bỏ atomic khi xóa nháp cùng nghiệp vụ.
- **Test:** core + draft tests từng app, role downgrade, key legacy, payload biên, logout notice, success/cancel, offline/reload; browser draft_reliability DB riêng.
- **Tiêu chí hoàn thành:** cùng ma trận quyền/data/status, không lộ password/phone/cost ngoài schema; nháp cũ còn dùng được; không đổi bool/scalar acceptance hoặc local keys.
- **Commit message đề xuất:** `refactor: separate draft policy read write and HTTP adapters`.

## B5 — C5 exporter

- **Phạm vi:** reports/services.py/views.py/tests.py, exporters.py mới; không sửa template/print CSS hoặc build_report formula.
- **Rủi ro:** tính lại tiền, mất text cell chống công thức, đổi file MIME/attachment/group order.
- **Test:** reports tính tay/filter/no-data/XLSX/formula/privacy/error/print; so workbook semantic, không SHA bytes ZIP.
- **Tiêu chí hoàn thành:** cùng report và workbook behavior, exporter không query DB; tương thích old import/mock ở giai đoạn chuyển.
- **Commit message đề xuất:** `refactor: isolate report XLSX rendering from report calculations`.

## B6 — C6 JS transport/controller

- **Phạm vi:** app.js/orders.js rồi từng adapter domain; helper mới chưa chốt tên. Nếu sau này cần thêm script include thì là thay đổi có chủ đích trong PR frontend, không phải quyền sửa template của 10B.
- **Rủi ro:** initialization/defer/listener sau document replacement, dirty/retire race, data attributes/escaping/focus, localStorage, HTML response bị hiểu JSON.
- **Test:** node --check; browser domain, draft_reliability/orders_flow DB riêng, 165 trạng thái 393 × 873; full Django suite; collectstatic và production HTTP static smoke.
- **Tiêu chí hoàn thành:** UI/HTTP/nháp giữ nguyên, không thêm giá/tồn authority ở JS, không bundler/UI library; không submit hai lần hoặc ghi lại nháp đã hủy/lưu.
- **Commit message đề xuất:** `refactor: separate draft transport from form and order controllers`.

## B7 — Nghiệm thu tích hợp

- **Phạm vi:** kiểm diff source/refactor contracts/tests và cập nhật báo cáo QA trong đợt thực thi; không thêm feature/migration/dependency deployment.
- **Rủi ro:** test từng app pass nhưng cross-app lỗi, patch target mất, deployment thiếu asset, chỉ dựa fixture mocked.
- **Test:** toàn suite/check; makemigrations --check --dry-run không thay đổi; chạy browser ghi thật trên DB riêng và kiểm UI; check deployment bằng cấu hình thử công khai, không secret thật.
- **Tiêu chí hoàn thành:** reviewer xác nhận toàn bộ [acceptance](refactor-acceptance.md), kết quả lỗi cũ/mới không bị giấu; DB labels/tables/data và public URLs không đổi. Rollback bằng revert code commit, không rollback dữ liệu bằng cách xóa SQLite.
- **Commit message đề xuất:** `test: verify cross-module contracts after refactor`.

## 4. Những việc không nằm trong các bước này

Không di chuyển models giữa app, đổi AUTH_USER_MODEL/app labels/tên bảng, sửa migration đã áp dụng hay reset IdentifierSequence. Không chuyển SQLite/PostgreSQL, async audit, payment integration/QR, REST API hoặc JWT. Tăng retry SQLite/sửa bool nháp/siết service permission là thay đổi hành vi cần giao việc riêng. Công cụ QA cũ cần chỉnh chỉ trong PR riêng được duyệt, không dùng làm cớ mở rộng source refactor tự động.
