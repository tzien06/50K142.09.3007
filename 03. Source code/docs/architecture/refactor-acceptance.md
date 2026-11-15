# Tiêu chí nghiệm thu hợp đồng và refactor

## Nghiệm thu thực thi 10C

Kết quả baseline/sau refactor, regression mới, UI/browser, migration và giới hạn concurrency được ghi ở [báo cáo 10C](refactor-10c-report.md). Checklist dưới đây tiếp tục áp dụng; log 142 test của 10B là lịch sử, không dùng làm số test hiện tại. Giữ nguyên test concurrency và ghi mọi lượt lỗi, không bỏ/skip/đổi expected để đạt xanh.

Nghiệm thu cuối 10C: check sạch; **164/164 test qua**, migration dry-run không thay đổi, diff --check qua, 12 JS syntax checks và transport/lifecycle tests qua, Markdown 0 lỗi. Lỗi concurrency được tái hiện trước sửa và xử lý BEGIN IMMEDIATE, test 5 vòng tranh mua qua. Browser real flow 393/1280 và 165 fixture states qua; HTML nghiệp vụ không đổi. Production thử collectstatic/deploy-check/6 WhiteNoise assets qua; còn W005/W021 HSTS cố ý theo cấu hình thận trọng. Chưa kiểm Python 3.12/Linux/hosting thật, không deploy.

Prompt 10B, đối chiếu HEAD `669ee2b`. Tài liệu này có hai mức: nghiệm thu **bộ tài liệu 10B** và gate cho **refactor tương lai**. Hoàn thành tài liệu không đồng nghĩa đã refactor hoặc đã xử lý lỗi baseline.

Tham chiếu [module contracts](module-contracts.md), [các bước B0–B7](refactor-dependencies.md), [team ownership](team-ownership.md), [API hiện có](api-inventory.md).

## 1. Gate bắt buộc chung cho PR refactor sau này

| Gate | Điều phải chứng minh |
|---|---|
| Scope | Mỗi PR nêu B-step/C-contract, file scope, owner/reviewer; không kèm feature/đổi business/siết policy ngoài hợp đồng |
| HTTP | Không đổi URL/route name/method/form input/JSON keys/types, status/redirect/error text/content type/cache/attachment/CSRF |
| Quyền | CH/BH/KHO và anonymous giữ đúng kết quả; bị chặn ở server trước dữ liệu nhạy cảm; không phụ thuộc nút/menu để bảo vệ |
| Privacy | Staff response/context/query projection không có giá nhập, phone/tổng đơn/doanh thu khách ngoài quyền; quote chỉ trả safe_lines, draft đọc lại theo role |
| Read-only | Selectors/quote/export renderer không UPDATE/INSERT/DELETE/audit/cấp mã/đặt chỗ; phân biệt cấp mã reservation vốn là thao tác ghi |
| Business | Giá/nhóm snapshot, ngưỡng/rounding, tồn delta, định mức, xóa mềm, trạng thái/actor/time, confirmation và nháp giữ nguyên |
| Atomic | Ghi đơn + tồn/history/audit/nháp vẫn transaction cũ; failure rollback; UUID/version/idempotency và compare-update guard còn đủ |
| Persistence | SQLite, accounts.User, labels/tables/PK/FK/constraints/isActive, sequence namespace và migration lịch sử không đổi; makemigrations dry-run không sinh thay đổi ngoài dự kiến |
| UI | Figma Samsung 393 × 873, class/data attributes/layout/chữ/icon/errors/button state/print CSS; không thêm Bootstrap/Tailwind/SPA |
| Deployment | Python/Django 5.2.19 giữ nguyên, static mới nếu có được collectstatic/WhiteNoise phục vụ, không lộ secret hoặc tác động DB đang dùng |
| QA | Test đúng phạm vi và full suite có kết quả ghi rõ; failure cũ/mới không bị giấu, skip hoặc đổi assertion để đạt xanh |

Không cam kết chức năng chưa tồn tại: không QR, webhook, REST CRUD, JWT, tác vụ async hoặc nhiều instance SQLite. Thanh toán tiền mặt/chuyển khoản vẫn xác nhận thủ công.

## 2. Ma trận bảo vệ theo contract

| Contract | Test hiện có ưu tiên | Characterization cần bổ sung khi thực hiện nếu chưa có | Điều kiện hoàn thành |
|---|---|---|---|
| C1 constants | catalog MoneyField/edit field tests; customers search/group; inventory Unicode/status; reports tổng tính tay; orders filter | Equality kiểu/giá trị/thứ tự constants; helper NFC/casefold/dấu gạch/không bỏ dấu; imports/re-export cũ | Không còn services import forms chỉ vì constants, không đổi field hoặc ordering |
| C2 selectors | catalog SQL/response cost privacy; customers owner/staff totals; inventory read-only/no-price; orders privacy/list filters | Số query khi cần để giữ vùng bắt lỗi, không DML khi đọc, pagination/filter tương đương và raw model không rò | Safe fields/Decimal/datetime/error/status/order như cũ, không write |
| C3 quote | orders giá/rounding/snapshot/idempotency/version/rollback/overstock/concurrency; reports snapshot | Hai schema customer mới/sửa (group_id khác nhau), cart rỗng, totals string, missing resource/status, quote không tăng sequence/tồn | Một nguồn prices, SSR/JSON bằng nhau trên cùng input, write revalidate trong atomic |
| C4 draft | core draft permissions/CSRF/logout; core.test_reliability roundtrip/legacy/privacy; từng app isolation/success/cancel | Alias/schema rỗng, bool/scalar acceptance hiện tại, biên 32768, role downgrade, JSON endpoint khác picker form | Không mất nháp cũ hoặc nới quyền, no password, read redaction, transaction cleanup giữ nguyên |
| C5 exporter | reports money/filter/completed-only/no-data/Excel/error/formula/print/role | Workbook semantic/style/number-format và header attachments nếu thiếu | Workbook cùng report, không query/calculate lại, text cell không thành formula |
| C6 JS | Browser draft_reliability/orders_flow/domain; node --check; Django privacy/CSRF và deployment smoke | Listener một lần, stale async response, flush/retire races, mất mạng/tải lại, lỗi auth/content type và focus | Không đổi HTTP/local keys/DOM/UI; không server authority ở client; không mất input hoặc submit hai lần |

Các test cần bổ sung là **đề xuất**, chưa được tạo trong 10B. Không suy diễn full coverage từ việc 142 test đã tồn tại. Không dùng syntax check hoặc screenshot fixture mocked để thay thế giao dịch ghi thật/concurrency.

## 3. Protocol cho từng PR

1. Chạy baseline cùng môi trường, ghi Python/Django/SQLite mode, lệnh/kết quả và failure trước sửa.
2. Đánh dấu scope, risks, tests, tiêu chí và commit message của B-step trong [refactor-dependencies.md](refactor-dependencies.md); không bỏ mục nào.
3. Sau sửa chạy test domain liên quan, check và full suite; giữ test cũ, cập nhật mock targets có giải thích khi import path đổi.
4. Bước liên quan models/callables phải kiểm makemigrations dry-run và migrate trên DB thử/copy được phép; không áp vào db.sqlite3 thật. Bước này không cho phép đổi models/migration trong 10B.
5. Với UI/JS chạy runner đúng server/DB riêng, so ảnh tại 393 × 873, bảo vệ nháp và quote. Khi thêm asset kiểm production collectstatic/HTTP static; dùng secret kiểm thử, không secret thật.
6. Reviewer ghi rõ pass/fail/không chạy và lý do. Có lỗi transaction/concurrency/privacy chưa giải thích thì không nghiệm thu phần đó. Quay lại bằng revert commit code, không xóa DB hoặc bỏ test.

Ví dụ lệnh sau dành cho đợt refactor được giao, không yêu cầu chạy toàn bộ tool trong 10B:

```powershell
$env:DEBUG='True'
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py test --noinput
.venv/Scripts/python.exe manage.py test orders.tests.ConcurrentOrderTests --noinput
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
# Sau khi có DB thử/server và Chrome CDP đúng cấu hình:
node tools/draft_reliability_review.mjs
node tools/orders_flow_review.mjs
```

Runner browser trên 8001 có ghi nháp/đơn, phải dùng CSDL thử. Các render/full UI review có output artifacts và fixture/mock riêng. `tools/ui_review.mjs` cũ gửi orders draft schema không còn hợp lệ; không đưa nó vào gate tự động khi chưa cập nhật trong scope riêng.

## 4. Các vùng rủi ro nghiệp vụ phải giữ cụ thể

- Không gộp quote rỗng với parse_cart bắt buộc không rỗng; không thêm stock lock/hold vào preview, không tin lượng/tổng client.
- Sửa cùng sản phẩm/cùng lượng giữ giá bán cũ; đổi lượng dùng giá theo nhóm snapshot và rule hiện tại. Không dùng nhóm Customer mới cho đơn cũ. Không tính cost bằng giá nhập hiện hành của sản phẩm cũ.
- Thanh toán chỉ đổi trạng thái/người/thời điểm/version và audit, không trừ tồn lần hai; xóa mềm hoàn tồn một lần; lỗi audit/history rollback cùng nghiệp vụ.
- Nhập kho quantity >0, token gắn actor/code/quantity/note/before, hết hạn 900 giây; minimum 20% lần nhập mới nhất, không 20% tổng tồn.
- Cấp mã reservation có thể tăng IdentifierSequence trước khi Product được tạo; không biến thành selector/read-only hoặc reset để “lấp số trống”.
- Không tự sửa exception contract của Http404/PermissionDenied, lỗi JSON/HTML khác nhau, hoặc trạng thái active của tài khoản khi bootstrap/chuyển helper.
- AuditLog/Draft cleanup vẫn cùng write transaction đã có. Selector hoặc exporter không tự sinh audit “đã xem” vì source hiện tại không làm thế.

## 5. Những vấn đề chưa chốt — không tự sửa trong 10B

| Vấn đề | Cách xử lý ở bước hợp đồng |
|---|---|
| Test concurrent hiện báo khóa bảng sequence | Ghi nhận baseline; cần điều tra riêng trước nghiệm thu C3/transaction, không tăng retry/đổi DB trong 10B |
| Tên người/lịch PR/nhánh GitHub | Chỉ phân vai đề xuất, nhóm tự gán sau; không tạo CODEOWNERS/chính sách repo |
| Tên/chữ ký helper selector/JS mới | Chốt trong PR được giao, ưu tiên hàm nhỏ/wrapper; không ảnh hưởng public HTTP/DOM contract |
| Draft bool/scalar và alias có schema rỗng | Giữ hiện trạng cho refactor tổ chức; nếu sửa validation cần yêu cầu/test riêng |
| Quyền service không đồng nhất / Http404 trong service | Không khẳng định HTTP đang bypass; giữ hiệu lực policy, chuẩn hóa behavior là việc riêng |
| Lazy imports vòng cấp mã | Chưa cần di chuyển model/helper mã; cấm chuyển import lên đầu file cơ học |
| Python 3.12/Linux/HTTPS thật chưa xác minh | Không đổi runtime/môi trường để giả vờ chứng minh; kiểm trên hosting tương ứng khi có scope |

Không có điểm nào ở trên là lý do tự mở tính năng mới hoặc tự bắt đầu refactor sau khi hoàn thành tài liệu.

## 6. Kiểm chứng thực hiện trong 10B

Baseline đầu đợt Git sạch, HEAD `669ee2b`. Source/URLs/functions đã đối chiếu lại; môi trường hiện tại Python 3.13.0, Django 5.2.19, SQLite; `.python-version` vẫn 3.12. DEBUG=True chỉ đặt cho tiến trình thử vì shell có DEBUG không hợp lệ, không đổi cấu hình toàn máy hoặc .env.

| Kiểm tra | Kết quả |
|---|---|
| python manage.py check | Qua, không có lỗi |
| python manage.py test --noinput — lượt 1 | **Không qua:** 142 test chạy, 1 error ở orders.tests.ConcurrentOrderTests.test_two_people_purchase_last_stock; OperationalError: database table is locked: core_identifiersequence; 114,339 giây |
| Chạy riêng ConcurrentOrderTests | **Không qua:** 1 test, cùng lỗi khóa core_identifiersequence; 6,776 giây |
| Full suite kiểm tra lại | **Qua 142/142**, 110,631 giây; không có sửa code giữa các lượt. Không xóa kết quả hai lượt lỗi ở trên |
| Markdown/link/file paths | Cả 4 tài liệu được kiểm link nội bộ, fences, tên hàm test và đường dẫn source hiện có; file/hàm đích chưa có được ghi là đề xuất |
| Giới hạn thay đổi | Chỉ 4 file Markdown 10B; không sửa source/assets/templates/URL/models/migrations/SQLite, không commit/push |

Lỗi khóa đã tái hiện khi chưa có refactor/source diff. Điều này không xác định đầy đủ nguyên nhân gốc: có transaction/retry hiện có, SQLite không có row lock thực; scheduling/shared in-memory test DB và allocator cần được điều tra riêng. Không kết luận đã sửa lỗi vì một lượt chạy lại có thể xanh; không đổi test expected/skip để báo đạt.

Không chạy migrate/seed/bootstrap/backup/collectstatic/deploy hoặc browser runner ghi thật trong 10B. Check/test dùng test database riêng. Bộ tài liệu hoàn thành khi link/paths/cross-references nhất quán, đủ C1–C6 và B0–B7, ghi trung thực test fail; baseline transaction vẫn chưa được chứng nhận ổn định nếu sự cố chưa được giải thích.
