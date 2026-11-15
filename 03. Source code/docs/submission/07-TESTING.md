# 07. Báo cáo QA và kiểm thử tích hợp Prompt 10D

## Phương pháp và môi trường

Git đầu đợt sạch, HEAD `1a8d91b` — Prompt 10C. Runtime local Windows/Python 3.13.0/Django 5.2.19/SQLite; target khai báo Python 3.12 chưa được cài để xác minh. Check/tests dùng DEBUG=True trong child process, không sửa .env hoặc SECRET_KEY. Django test DB tách biệt; browser ghi vào artifacts/integration-10d/ui.sqlite3 trên 127.0.0.1:8003, không production hay database cũ.

Baseline đã chạy lại: check sạch, **164/164 test qua trong 204,016 giây**. Bổ sung 7 test tích hợp; riêng 7 ca đã qua trong 6,111 giây. Số bộ cuối lấy từ kết quả thực tế, không cố định theo báo cáo cũ.

## Ma trận ca nghiệm thu

| ID | Điều kiện/luồng | Bằng chứng |
|---|---|---|
| AUTH-01 | Login đúng/sai/trống/inactive, hash password, logout confirm/cancel/audit/session | core.tests + accounts tests; browser end_to_end |
| ACL-01 | CH/BH/KHO và anonymous gọi URL/request trực tiếp | core/tests feature matrix; mới all_json_routes matrix; browser roles |
| PRIV-01 | Cost/phone/customer totals không xuất hiện SQL/context/response trái quyền | catalog/customers/orders existing tests, mới JSON privacy và selector safe lines |
| CAT-01 | Thêm/sửa/xóa mềm, duplicate/price validation, Stock0/history/audit | catalog.tests; browser thêm → list → detail; unit_edit |
| CUS-01 | Thêm → tìm → detail; group snapshot/phone masking/duplicate message | customers.tests; browser end_to_end |
| INV-01 | Nhập thêm/token/stale/20%/history/rollback | inventory.tests; mới receive→sell integration; browser nhập kho |
| ORD-01 | Chọn khách/picker/amount/quote/create, không quote400 lặp lúc rỗng | orders.tests; order_input/orders_flow/end_to_end browser |
| ORD-02 | Vượt tồn chặn; lỗi giữa trừ tồn/ghi dòng rollback toàn bộ | mới insufficient/mid-transaction; existing rollback |
| ORD-03 | UUID gửi lại tạo đúng1; UUID người khác bị chặn | mới receive→report/idempotency; existing order tests |
| ORD-04 | Hủy confirm giữ đơn; soft delete hoàn tồn1lần; finalized không sửa/xóa | mới cancel/delete; existing order final state tests; orders_flow |
| PAY-01 | Xác nhận pay actor/time/status; không trừ tồn2lần, không doanh thu2lần | mới HTTP pay/report/Excel + existing order tests |
| REP-01 | Chỉ completed, cost/group snapshot, filter/date/millions/XLSX/print | reports.tests dữ liệu tính tay; integration HTTP export |
| API-01 | 6 URL, đúng/sai method, auth/roles/CSRF,400/404/503, JSON shapes | mới HTTP matrix/validation tests + endpoint tests hiện có |
| DB-01 | Constraints/FK/migrations/IdentifierSequence/soft delete | core.tests/models, fresh migrate QA, migration dry-run |
| TX-01 | Hai người mua món cuối, 5 vòng, BEGIN/mode restore/savepoint | orders.ConcurrentOrderTests + core.test_architecture |
| DRAFT-01 | Nháp7nhóm, user isolation, role downgrade, offline/navigation/logout | core.test_reliability + draft_reliability browser |
| FE-01 | Tiền type/paste/delete/caret/mid-string/empty/0/large/invalid/raw FormData | catalog tests + end_to_end browser + frontend module Node test |
| FE-02 | Ngày8số, footer trắng, đơn vị, singlebutton center, logout SVG | final_controls/unit_edit browser; source và regressions hiện có |
| ERR-01 | Validation/network/loading/missing/empty/modal/dropdown | domain tests, full_ui fixtures; submit buttons/dirty flags; browser offline |
| SEC-01 | CSRF, stored markup escape, inactive session, formula-as-text Excel | mới stored_markup/session/CSRF; reports formula tests; source JS esc/autoescape |
| PERF-01 | order detail cùng2SELECT với1/2dòng; picker1query; report1query | mới query-count regression; không stress production |
| OPS-01 | Backup WAL/restore/hash/retention, bootstrap idempotence, static production | core reliability/deployment tests + check_deployment |

Tiền mặt và chuyển khoản đều dùng cùng thao tác xác nhận thủ công; source không có payment_method nên không thể kiểm định phân biệt kênh thanh toán hoặc trạng thái ngân hàng. Không thêm schema/feature để giả lập khác biệt đó.

## Kết quả thực thi

| Kiểm tra thực thi 10D | Kết quả |
|---|---|
| python manage.py check | Exit 0, không có lỗi |
| python manage.py test --noinput | **171/171 qua, 182,313 giây**, gồm 164 test cũ và 7 test tích hợp mới |
| python manage.py makemigrations --check --dry-run | Exit 0, No changes detected |
| git diff --check | Exit 0; thông báo LF/CRLF của Git không phải whitespace error |
| node --check static/js/*.js | Đủ 12 file qua; sáu runner đã thực thi nên cũng được kiểm cú pháp |
| tools/test_frontend_modules.mjs | Shared transport/draft contracts qua |
| Markdown | 10 tài liệu submission và kiến trúc: 0 link/path/fence errors |
| Fresh migrate/seed | Thành công trên ui.sqlite3 mới; seed demo chỉ dùng QA |
| end_to_end_review.mjs | Tất cả domain, ba role, tiền/Excel/logout tại 393 và 1280 px qua |
| orders_flow_review.mjs | Create/picker/edit/pay/cancel/delete ghi thật qua |
| draft_reliability_review.mjs | 7 nhóm form: navigation/offline/logout restore qua |
| final_controls_review.mjs | Ngày/footer/required/single-button/logout và readonly tại phone/desktop qua |
| unit_edit_review.mjs | Product editable, mặc định Kg; unit sửa đơn readonly, qua |
| order_input_review.mjs | Chọn khách, giỏ rỗng, quote/money và local-only draft qua, statuses [200,200,200,200,200] |
| 7 render scripts + full_ui_review.mjs | Đủ **165/165 trạng thái 393 × 873**, không overflow/network feedback ngoài fixture |
| collectstatic/check --deploy | Exit 0 bằng public test config/SQLite tạm, không production secret |
| WhiteNoise HTTPS smoke | 6 hashed JS assets trả200, nội dung đúng source |
| Cảnh báo deployment | W005/W021 vì HSTS include-subdomains/preload cố ý False; không silence hoặc khai báo hosting thật đã đạt |

Logs mới ở artifacts/integration-10d/: baseline/, final/results.json, final/tests.log, final/migrations.log, final/markdown.json, deployment.log, sáu log browser, full-ui.log và screens/manifest.json. Đây là bằng chứng local bị .gitignore, không commit CSDL/ảnh demo. Thời gian test là quan sát trên máy hiện tại, không benchmark SLA.

## Lỗi và xử lý

1. Query dư ở order_data: tải lại Order đầy đủ trước related items. Thay bằng OrderItem.filter(order_id), giảm3→2query, cùng safe projection, không đổi URL/response/business. Regression kỳ vọng2 đã fail với code cũ, qua sau sửa.
2. Test mới ban đầu gửi action=confirm cho pay; source contract là confirm=1. Sửa request fixture theo source, giữ behavior production và assertion trạng thái/doanh thu. Đây là lỗi ở bài test mới, không tuyên bố lỗi thanh toán của ứng dụng.
3. Runners browser hardcode8001; bổ sung QA_ORIGIN để chạy cổng8003/DB mới. Default cũ giữ tương thích. check_refactor hỗ trợ QA_OUTPUT_DIR và kiểm link bộ submission để evidence10D không ghi đè10C.
4. README còn các câu lịch sử “chưa triển khai đơn hàng/nhóm tiếp theo”, trái với source hiện tại; cập nhật và dẫn bộ hồ sơ này. Không sửa spec SRS gốc để che các khác biệt đã được người dùng chấp thuận.

Không sửa assertion yếu đi, bỏ/skip test để ép pass. Lỗi test trung gian lưu characterization-before.log; bản sửa lưu characterization-after.log. Không có schema diff.

## Phạm vi FE/Figma và giới hạn

Browser thật là Chrome headless qua CDP, mô phỏng 393 × 873 và desktop 1280 × 873; không phải thao tác trên thiết bị Samsung vật lý. 165 trạng thái chạy fixture/mock để kiểm UI lỗi/trống, tách với real E2E ghi database. Nguồn Figma là PNG local, chưa truy cập file Figma vector gốc. Các khác biệt có chủ đích được ghi ở [UI audit](../UI_AUDIT_ALL.md): dữ liệu thực/những sửa đổi người dùng, icon bút còn khác nhẹ, fonts fallback khi offline. Không tuyên bố pixel-perfect toàn bộ.

Chưa thực hiện pentest/stress, đa trình duyệt thực, tải nhiều instance SQLite, kiểm hosting HTTPS/backup schedule thật hoặc runtime3.12/Linux. Stored-XSS test/CSRF/privacy và kiểm query không thay thế kiểm toán bảo mật chuyên sâu. Nháp nhiều thiết bị có chính sách local-priority hiện tại, chưa có merge conflict engine.
