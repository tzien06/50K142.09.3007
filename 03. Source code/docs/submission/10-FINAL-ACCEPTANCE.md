# 10. Nghiệm thu kiến trúc và bàn giao Prompt 10D

Đây là snapshot nghiệm thu 10D đã chốt ở commit `3ee177d`. Prompt 11 được thực hiện theo yêu cầu tiếp theo; tình trạng bản nộp/ZIP ở [báo cáo13](13-FINAL-SUBMISSION-REPORT.md), không thay kết quả lịch sử 10D bằng số test mới.

## A–B. Kiến trúc và module nghiệm thu

Giữ Django MVT monolith với bảy app, SQLite, Django 5.2.19 và frontend templates/CSS/JS. Xác nhận constants, selectors, quote, policy/services nháp, Excel exporter và JS utilities của 10C thực sự có trong source. Thay đổi runtime duy nhất ở 10D là giảm query dư trong order_data; không thay giao diện, nghiệp vụ, API, schema hoặc môi trường. Tham khảo [sơ đồ kiến trúc](06-SYSTEM-ARCHITECTURE.md), [ERD/dictionary](05-DATABASE.md), [FE](02-FRONTEND.md), [BE](03-BACKEND.md), [API](04-API.md).

## C–D. Kết quả kiểm thử

Kết quả lệnh cuối và trình duyệt thực tế tại [báo cáo QA](07-TESTING.md). Baseline 164 test đã chạy lại qua; 7 regression tích hợp mới đã qua khi chạy riêng. Không suy ra E2E từ unit tests: browser runners riêng thao tác HTTP/DOM trên server 127.0.0.1:8003 với database mới. Bộ 165 trạng thái fixture có mock lỗi, tách khỏi kiểm thử ghi nghiệp vụ thật.

| Tiêu chí 10B/10C/10D | Nghiệm thu |
|---|---|
| C1 constants/text/compatibility imports | Đạt qua source và regression |
| C2 selectors/read-only/privacy | Đạt; order_data tối ưu 2 SELECT và test giữ projection |
| C3 quote/pricing/atomic/snapshot/idempotency | Đạt trong suite/E2E, bao gồm rollback và cạnh tranh món cuối |
| C4 draft policy/persistence/HTTP/lifecycle | Đạt, test role/isolation/scalars/offline/logout khôi phục |
| C5 report/exporter/snapshot/Excel | Đạt qua tính tay, cross-app pay→report→Excel, formula text và print CSS |
| C6 JS utilities/controller/transport | Đạt, Node tests và browser phone/desktop |
| Check/full test | Check sạch; **171/171 test qua, 182,313 giây** |
| Migrations/diff/Markdown | Không sinh thay đổi; diff --check qua; links/paths/fences 0 lỗi |
| UI/E2E | 165 trạng thái fixture và 6 runner browser qua trên DB riêng |
| Production configuration local | Collectstatic/deploy-check/WhiteNoise smoke qua; W005/W021 có chủ đích |
| Bảo vệ dữ liệu/quyền tự quyết Git | Không sửa database đang dùng, models/schema/env; không commit/merge/push/deploy |
| Hosting/thiết bị thực | Chưa xác minh, ghi rõ mục F |

Không có automated test còn fail hoặc lỗi nghiêm trọng chưa xử lý trong phạm vi local đã kiểm. Kết quả này không chứng minh mọi tình huống chưa thử đều không có lỗi.

## E. Lỗi đã xử lý

Order detail trước đây cần 3 SELECT, trong đó một SELECT tải lại Order chỉ để lấy items. Lấy OrderItem theo order_id giảm còn 2 query, không lộ cost/phone hay đổi payload; regression chứng minh số query không tăng khi thêm dòng. Các công cụ browser nhận QA_ORIGIN, runner gate nhận QA_OUTPUT_DIR, README bỏ mô tả lịch sử gây hiểu nhầm. Ca thanh toán trong test mới ban đầu dùng sai field đã được chỉnh theo confirm=1 thực tế, không thay view để khớp giả định.

## F. Chưa thể xác minh

- Python 3.12/Linux/runtime hosting thật; môi trường máy hiện tại là Python 3.13 trên Windows.
- HTTPS/proxy/WSGI/env/database/backup schedule của tài khoản PythonAnywhere; không truy cập hoặc sửa production.
- Thiết bị Samsung/Samsung Internet vật lý và đa trình duyệt; chỉ kiểm Chrome viewport 393 × 873 và desktop.
- Không pentest/stress/chứng nhận tải lớn; SQLite một writer; không kiểm đối soát ngân hàng vì tính năng không tồn tại.
- PNG Figma local được dùng; không có vector icons/file Figma để xác nhận pixel-perfect. Các khác biệt có chủ đích/dữ liệu thực và icon bút nhỏ đã ghi UI audit, không redesign.

## G. Bộ tài liệu bàn giao

Đủ 10 file trong [tổng quan](01-PROJECT-OVERVIEW.md), gồm sơ đồ Mermaid kiến trúc/ERD, dictionary 13 models lấy từ metadata thật, API 6 mẫu URL, báo cáo QA, giới hạn và vận hành. Markdown chỉ chứa source metadata và dữ liệu demo; không có secret production.

## H. Files code thay đổi

- orders/selectors.py: bỏ query dư của order_data.
- core/test_integration.py: 7 ca cross-app/HTTP/privacy/CSRF/XSS/session/query count.
- tools/orders_flow_review.mjs, draft_reliability_review.mjs, end_to_end_review.mjs, final_controls_review.mjs, unit_edit_review.mjs, order_input_review.mjs: QA_ORIGIN cho DB thử/cổng riêng.
- tools/check_refactor.py: output riêng và check links submission; tools/build_submission_inventory.py: trích metadata không đọc dữ liệu người dùng.
- README.md và docs/submission/*.md: tài liệu nghiệm thu/hướng dẫn hiện trạng.

Không đổi Models/migrations/URL/settings/templates/CSS/JS ứng dụng/requirements/.env/SECRET_KEY. Không reset/xóa dữ liệu hiện tại, không seed production, không tự commit/merge/push/deploy.

## I. Mức sẵn sàng nộp

Đủ hồ sơ và bằng chứng local để nhóm review/nộp theo phạm vi đồ án, với các giới hạn công khai ở mục F. Không dùng kết luận này thay chứng nhận hosting hoặc production security. Nhóm cần tự điền thành viên, kiểm rubric giảng viên, chạy thử các vai trò và duyệt sai khác Figma trước khi nộp.

## J. Trước GitHub và PythonAnywhere

Review diff/danh sách files, bảo đảm không stage .env/SQLite/artifacts/venv; chạy lại gates nếu thay code. Người dùng tự commit/push sau khi duyệt. Trên hosting: backup đúng DB và kiểm manifest, giữ secret/đường dẫn dữ liệu, cập nhật commit đã duyệt, kiểm migration plan, collectstatic, deploy-check, Web Reload và smoke test theo [08](08-DEPLOYMENT.md). Không dùng seed/flush/bootstrap để cập nhật site đang hoạt động. Dừng tại 10D, không tự bắt đầu Prompt 11.
