# 09. Mẫu phân công và bàn giao nhóm

Không có danh sách thành viên được cung cấp; bảng dưới để nhóm tự điền, không là bằng chứng một cá nhân đã thực hiện công việc. Một thành viên có thể kiêm vai trò; giữ chung một repository Django.

| Thành viên (nhóm điền) | Vai trò | Phạm vi | Deliverable/review |
|---|---|---|---|
| … | FE | templates, theme/components/domain CSS, JS/controllers/format/draft | UI393×873/desktop, Figma states, validation/focus/loading; phối hợp API khi đổi payload |
| … | BE | Forms/constants/services/selectors/quoting/exporter | Rules/error contract, Decimal/snapshot, refactor nhỏ; DB review writes |
| … | API/HTTP | Views/URLs/serialization/CSRF/auth mapping | Giữ6JSON URL/method/status/schema; không REST hóa tự phát |
| … | DB | Models/migrations/constraints/atomic/sequence/backup | Không đổi labels/tables/migrations cũ; review dữ liệu và transaction |
| … | QA | Tests, render/CDP tools, evidence | Baseline/regressions/role/privacy/E2E/fixtures; không bỏ test fail |
| … | Deployment | Env/WSGI/static/hosting/backup schedule | Config đúng domain/DB/HTTPS, bảo toàn secret/data; người có quyền tự thực hiện |
| … | Tài liệu/tích hợp | Bộ submission, kiến trúc, README | Nguồn truth, file/function links, ghi giới hạn và kết quả thật |

## Điểm xung đột cần điều phối

base.html và http.js ảnh hưởng mọi domain; schemas/policy nháp cần FE+BE+API review; orders/services.py/quoting.py/core/transactions.py cần Backend+DB+QA; reports services/exporter cần giữ workbook contract. Không để hai người chỉnh cùng shared file ở nhánh dài; một owner tích hợp, từng PR theo scope nhỏ.

Trước giao việc: ghi use case/contract, file phạm vi, input/output, side effects, rủi ro, test và tiêu chí xong. Sau đổi: check/full suite/migration dry-run/diff, browser nếu liên quan JS/UI. Đối với Models/migrations phải có phê duyệt riêng; không resolve conflict bằng xóa migrations/reset database.

Nhóm tự review, commit, merge/push và vận hành PythonAnywhere. Agent 10D không làm các hành động đó, không nhắn tin/gán người trên dịch vụ ngoài. [Ownership kiến trúc](../architecture/team-ownership.md) và [dependencies](../architecture/refactor-dependencies.md) là quy ước kỹ thuật bổ sung.
