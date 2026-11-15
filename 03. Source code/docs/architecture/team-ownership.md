# Phân chia trách nhiệm nhóm và xử lý conflict

## Handoff sau 10C

FE nhận http.js, form-drafts.js, order-drafts.js và adapters; BE nhận constants/text/selectors/quoting/draft policy/services/exporter; API nhận draft_views và các view adapter giữ contract; DB review transaction/persistence nhưng không có schema diff; QA nhận core.test_architecture và browser/fixture runners; Deployment kiểm asset mới qua collectstatic, không có settings/env change.

Điểm conflict mới: base.html (thứ tự defer), http.js (mọi domain), draft schemas/policy (FE+BE+API), orders/quoting.py/services.py (giá), reports/services.py/exporters.py (contract workbook). Một owner tích hợp mỗi file dùng chung, không sửa song song các vùng này. Chưa gán tên thành viên hoặc tạo CODEOWNERS. Xem [báo cáo](refactor-10c-report.md); phần dưới giữ quy ước ownership 10B.

core/transactions.py và orders/services.py cần DB + Backend + QA review chéo: SQLite writer mode là phần persistence nhạy cảm, giữ rollback/retry và kiểm concurrency khi đổi Django/backend.

Prompt 10B: đề xuất vai trò, chưa gán tên người vì chưa có danh sách nhóm. Cùng một thành viên có thể kiêm nhiều vai trò; không tách repository, không tạo team GitHub/CODEOWNERS/workflow hay gửi thông báo cho ai trong bước tài liệu này.

Tham chiếu [contracts](module-contracts.md), [dependencies B0–B7](refactor-dependencies.md), [acceptance](refactor-acceptance.md). Owner chịu trách nhiệm điều phối thay đổi, không có nghĩa được sửa bất kỳ file nào ngoài phạm vi PR đã giao.

## 1. Vai trò và deliverable

| Nhóm/vai trò | Phạm vi sở hữu | Deliverable và reviewer bắt buộc theo rủi ro |
|---|---|---|
| Frontend | templates, static/css, static/js, presentation adapters/forms widget attrs | Giữ Figma 393 × 873, data attributes/class/labels/focus, behavior nháp; backend/API review khi đổi request/response handling |
| Backend | services/constants/helpers, domain orchestration; cùng domain owner cho forms/selectors | Contract input/output/exceptions/transaction; Database review khi chạm write/codes; API review adapter; không tự đổi business |
| API / HTTP | config/urls.py, app urls/views, mapping auth/CSRF/errors, safe serialization | Sáu mẫu URL hiện có, giữ route names/status/content type/headers; backend owner xác nhận cùng nguồn logic, Testing kiểm ma trận role/privacy |
| Database | models/migrations/constraints, SQLite/sequence/snapshot/atomic, dữ liệu thử tách biệt | Review ranh giới transaction/labels/PK/FK; trong refactor tổ chức mặc định không có schema diff; không tự reset/migrate DB thật |
| Testing / QA | */tests.py, core/test_*.py, tools render/CDP, bằng chứng test/ảnh | Baseline và characterization, không che test fail; browser flow DB riêng; không sửa expected để hợp thức hóa behavior bị đổi |
| Deployment | config/settings.py/wsgi.py, requirements/.python-version/.env.example, scripts backup, deploy-check, docs vận hành | Kiểm assets/collectstatic và môi trường test; không đổi Python/Django/SQLite, secret, proxy policy hoặc deploy thật trong PR refactor |

Forms là biên chung: Backend phụ trách parsing/validation; Frontend phụ trách widget/labels; API phụ trách bind và errors; Database giữ constraint cuối. Không để hai người sửa cùng initializer form mà chưa chốt một owner tích hợp.

## 2. Domain ownership trong cùng repository

| Domain | Người điều phối đề xuất | Review chéo |
|---|---|---|
| accounts | Backend auth owner | API + QA; Database nếu UserManager/delete hooks |
| catalog | Backend sản phẩm owner | Inventory/Orders owners cho Stock và xóa món đang có đơn; Frontend cho form/mã |
| customers | Backend khách owner | Orders/Reports owners cho nhóm/snapshot/tổng; QA privacy |
| inventory | Backend kho owner | Orders + Database cho tồn và history; API cho receipt token |
| orders | Backend đơn owner | Inventory + Database + API; Frontend cho quote/cart/picker |
| reports | Backend báo cáo owner | API + QA; Frontend cho xuất/in; Orders owner cho snapshot source |
| core | Một người điều phối shared code | API/auth cho nháp; domain reviewers theo entity; Deployment cho commands |

Không mặc định “người làm database” sẽ di chuyển models hoặc tạo migration. Thành viên làm theo vertical PR nhỏ vẫn cần giữ ranh giới Frontend/HTTP/Services/Selectors đã chốt.

## 3. File dễ bị sửa cùng lúc

| Điểm nóng | Ai có thể cùng chạm | Quy ước giảm conflict |
|---|---|---|
| orders/views.py | Selectors C2, quote C3, nháp C4, API | Merge C2 → C3 → C4 tuần tự; một owner tích hợp, giữ wrapper/mapping cũ |
| orders/services.py | Constants, pricing, transaction, QA | Database/Orders đồng review; không trộn di chuyển hàm với sửa retry/rounding |
| core/views.py, drafts.py, navigation.py | HTTP, Backend nháp, Frontend menu | Khóa phạm vi C4; tách policy không đổi danh sách/menu/ma trận role |
| catalog/forms.py/services.py; customers/forms.py/services.py | Constants, Backend, Frontend | Merge C1 trước thay selector/widget; giữ re-exports, không đổi labels/field set |
| reports/forms.py/services.py/views.py | GROUPS C1, exporter C5, API | Exporter bắt đầu sau imports constants ổn; không duplicate build_report |
| static/js/app.js, orders.js | Frontend nháp, auth, cart | Tách transport trước, từng controller sau; không viết lại hai file đồng thời ở hai nhánh dài |
| templates/base.html, partials, theme.css, components.css | Mọi Frontend/domain | Chỉ một PR shared presentation tại một thời điểm; refactor backend không sửa layout |
| config/urls.py, app urls.py, settings.py | API, Deployment | Không đổi URL/settings chỉ để resolve conflict; reviewer xác nhận public contract |
| models.py, migrations/, core/codes.py | Database, Orders/Inventory/Catalog | Mặc định giữ nguyên; thay đổi cần scope riêng; không giải conflict bằng xóa migration/cấp lại mã |
| */tests.py, core/test_*.py | QA và domain authors | Người sửa source cập nhật patch targets đúng; QA review expected/fixtures, không bỏ test lỗi |
| tools runners, docs kiến trúc/README | QA, Deployment, domain | Một canonical command/setup, cập nhật cùng PR nếu import path đổi; không chạy script ghi vào live DB |

## 4. Quy trình handoff một PR

1. Chọn B-step và C-contract, owner, reviewer, file scope và hợp đồng giữ nguyên trước khi sửa.
2. Kiểm tra PR trước đã merge; trao đổi cùng nhóm nếu phải chạm điểm nóng, tránh chỉnh cùng vùng ở nhánh song song.
3. Diff chỉ một trách nhiệm. Di chuyển trước, giữ compatibility wrapper khi cần, không kèm đổi text/CSS/business/schema.
4. Handoff ghi input/output, exceptions, side effects, role/privacy, test/ảnh/bằng chứng; chỉ rõ test còn fail và nguyên nhân chưa biết.
5. Reviewer kiểm cả caller và callee, test mock targets, Figma và static deployment khi liên quan. QA không chỉ đọc screenshot mocked rồi kết luận transaction đã đúng.
6. Người dùng/nhóm tự commit/merge/push theo quy trình Git của nhóm. Tài liệu 10B chỉ đề xuất commit message, không tự làm các hành động đó.

Nếu conflict liên quan transaction hoặc schema, tạm dừng merge và đọc lại hợp đồng thay vì chọn toàn bộ ours/theirs. Không resolve bằng reset DB/đổi app label hoặc bỏ nháp/lịch sử. Exporter và selector khác app có thể làm song song khi không chạm shared files; kiểm tra dependency B1 trước.

## 5. Điểm chưa có quyết định

Chưa có tên người, lịch sprint, nhánh bảo vệ hay quy định số reviewer; không tự bịa tên/thành viên. Gợi ý ít nhất owner domain + reviewer liên quan cho thay đổi rủi ro cao, không áp thành chính sách GitHub tự động. Tên file helper JS và chữ ký selector mới chốt trong PR sau; không ảnh hưởng public contract đã đóng băng. Sự cố khóa SQLite ở baseline phải được giao điều tra riêng nếu tái hiện, không tự tính là “việc của refactor C3”.
