# 13. Báo cáo hoàn thiện và đóng gói bản nộp

## Tình trạng và phạm vi

Dự án NT Dried Seafood ở nhánh **release/final-submission**, commit nền `3ee177d` (10D). Git sạch trước Prompt 11; chưa tự commit/merge/push/deploy. Website PythonAnywhere do người dùng vận hành; không truy cập hoặc thay đổi production trong lượt này.

Source giữ Django 5.2.19/SQLite và toàn bộ nghiệp vụ, giao diện, API, models/migrations. Chỉ thay README, .gitignore, dẫn hướng hồ sơ, bổ sung tài liệu 11–13, công cụ đóng gói và regression packaging. Không đổi password, secret hoặc database đang dùng.

## Các hạng mục đã chuẩn bị

- README mới: giới thiệu/phạm vi, công nghệ/kiến trúc, chức năng/roles, cấu trúc, môi trường, cài/chạy/migrate/demo/tests, hosting/repo/demo link và giới hạn.
- Kiểm hồ sơ 01–10 với source: 7 app, 13 models, 6 mẫu URL JSON, 64 templates, 9 CSS, 12 JS; ERD/dictionary đúng models và kết quả 10D có phạm vi/giới hạn.
- [Kịch bản demo](11-DEMO-SCRIPT.md) dùng DB local mới, các vai trò, validation, tồn/đơn/report, cách xử lý lỗi/checklists.
- [Manifest](12-SUBMISSION-MANIFEST.md) phân biệt files ZIP, links và thành phần loại trừ; không tạo file Figma vector/slide/SRSWord chưa có.
- Tool package dùng allowlist tracked và đúng additions, scan không in secret, kiểm hash/CRC/members; 4 regression kiểm exclusions, redaction và tampering, gồm nhận diện SQLite giả đuôi PNG.

## Kiểm thử thực tế

| Kiểm tra | Kết quả thực tế |
|---|---|
| Workspace: check/test | Check sạch; **175/175 test qua, 162,608 giây** (171 cũ + 4 packaging) |
| Workspace: migration/diff | No changes detected; git diff --check exit0 |
| Workspace: frontend/Markdown | 12 JS syntax checks, shared frontend contract test và links/fences kiến trúc/submission đều qua |
| ZIP ứng viên, dependencies sẵn | 175/175 test, 150,374 giây; migrate/seed2lần/check/static/HTTP3roles qua; không có .git |
| Venv mới | pip install requirements thành công, pip check: No broken requirements found |
| ZIP giải nén với venv mới | **175/175 test qua, 127,755 giây**; check/migrate/seed2lần/migration dry-run/collectstatic đều exit0 |
| Demo idempotent từ ZIP | Sau seed2lần vẫn3roles,4nhóm,3users,6khách,10products/Stock,4orders; password demo hash hợp lệ |
| HTTP trên bản giải nén | Server loopback riêng: login, trang được phép, static, forbidden403 và logout cả3role qua, server được dừng sau test |
| Production thử từ ZIP | Collectstatic/deploy-check/WhiteNoise6assets qua; W005/W021 do HSTS subdomains/preload False có chủ đích |
| Frontend test từ ZIP | Shared HTML/CSRF/keepalive và draft lifecycle Node tests qua |
| Archive/security | CRC, manifest/member set, SHA256 từng file, path/exclusions và secret-pattern scan qua |

Kết quả ZIP ở bảng là lượt kiểm định source ứng viên đầy đủ trước khi chốt phần văn bản báo cáo này. Archive cuối được đóng lại, verify và giải nén kiểm thử lại; code, dependencies, migrations và assets không đổi trong bước chốt tài liệu. SHA256 cuối có thể đối chiếu ở file .sha256 bên cạnh ZIP; logs kiểm cuối ở artifacts/final-submission/zip-clean-final (không đóng gói logs).

Baseline trước thay đổi: **171/171 test qua, 107,120 giây**, check sạch. Kết quả 10D với 171 test/165 trạng thái UI giữ là lịch sử; không tuyên bố chạy lại browser automation Figma trong Prompt 11. HTTP smoke test bản ZIP là bài kiểm riêng, không thay kiểm tương tác CDP của 10D.

Hai lần cài đầu trong sandbox không lấy được package và trả “No matching distribution found”. Yêu cầu metadata từ shell cũng lỗi truy cập mạng; [metadata PyPI chính thức](https://pypi.org/pypi/Django/5.2.19/json) xác nhận phiên bản tồn tại. Sau khi tiến trình kiểm thử được cho phép mạng, venv mới cài thành công requirements, pip check không có lỗi. Không đổi pin hoặc trộn thư viện workspace vào venv sạch.

Venv mới dùng Python 3.13.0; dependencies trực tiếp: Django 5.2.19, dj-database-url 3.1.2, gunicorn 23.0.0, WhiteNoise 6.12.0, openpyxl 3.1.5, python-dotenv 1.2.4. Requirements không thay đổi, đã so khớp bytes giữa workspace và ZIP; các khoảng phiên bản có thể resolve khác về sau. Gunicorn cài được không đồng nghĩa đã chạy Gunicorn/Linux trên Windows.

## Bản nộp và kiểm tra bảo mật

Đường dẫn: **dist/NT_Dried_Seafood_Final_Submission.zip**. Root bên trong: NT_Dried_Seafood; danh sách/hash source trong SUBMISSION-FILES.json. SHA256 toàn ZIP ở .zip.sha256 bên cạnh, không ghi hash vào chính report trong ZIP để tránh vòng tự tham chiếu.

**436 files source/tài liệu + 1 SUBMISSION-FILES.json = 437 ZIP members**, dung lượng khoảng 5,6 MB. Có đủ 165 PNG thiết kế và 13 tài liệu submission; không chứa database hoặc artifacts. Byte size/hash chính xác được ghi ngoài ZIP ở artifacts/final-submission/package-result.json và dist/*.zip.sha256, không nhúng hash tự tham chiếu vào archive.

Security audit: 431 files Git đang theo dõi và đúng 5 additions; findings=[] và excluded=[] cho tập ứng viên này. “Excluded=[]” nghĩa là không có tracked file nào nằm ngoài allowlist; các thư mục ignored như .env/database/venv/artifacts **không được lấy làm candidates từ đầu**, không phải chúng được đưa vào ZIP. .env.example là ngoại lệ công khai được cho phép.

Rà soát chỉ current tracked files và snapshot ZIP: không phát hiện .env/SQLite thật/credentials Git/browser profile/backup/log trong allowlist hoặc mẫu private-key/GitHub/AWS/OpenAI token/URL auth/literal credentials cần xử lý. Development SECRET_KEY mặc định và các password/test tokens công khai có chủ đích được phân loại, không là production secret. Không khẳng định đã kiểm mọi commit lịch sử hoặc mọi dạng secret/OCR ảnh. Không rewrite history. Nếu phát hiện secret thật sau này, ghi file/loại rủi ro không lặp giá trị, thu hồi/rotate qua người có quyền và xử lý lịch sử theo quy trình riêng.

## Hướng dẫn dùng và giới hạn

Giải nén, cài đúng requirements vào venv, làm theo [README](../../README.md); Windows dùng scripts/start_test.ps1 để tạo DB demo riêng. Cần có quyền truy cập package index; nếu cài không được, kiểm mạng/cấu hình trước khi thay pin. Không dùng database production để kiểm demo. Kịch bản demo không cần tài khoản hosting.

Chưa chứng nhận Python 3.12/Linux, thiết bị Samsung vật lý, hosting HTTPS/proxy/WSGI/backup schedule, tải lớn/pentest, Figma vector/slide/Word gốc. Repository/demo URLs lấy từ cấu hình/thông tin đã có, chưa kiểm public access. Không có QR/ngân hàng tự động; tiền mặt/chuyển khoản dùng cùng xác nhận tay.

## Checklist và thao tác thủ công

- [x] Đúng nhánh release/final-submission, giữ dữ liệu/source/models/migrations/UI/API.
- [x] README, hồ sơ 13 file, demo script, manifest, tool đóng gói có kiểm chứng.
- [x] Gates, nội dung ZIP và kết quả giải nén được chốt; xem bảng và bằng chứng ngoài ZIP.
- [ ] Nhóm điền thành viên/đóng góp thật, kiểm rubric giảng viên, chuẩn bị slide hoặc SRS gốc nếu trường yêu cầu thêm.
- [x] Cài requirements vào venv mới và pip check; giới hạn runtime Windows/Python 3.13 được ghi rõ.
- [ ] Xác minh Python 3.12/Linux và dependencies trên đúng máy nộp nếu giảng viên yêu cầu môi trường đó.
- [ ] Người dùng tự review và commit/push sau duyệt; tự nộp ZIP/sha256 lên LMS hoặc gửi giảng viên. dist/artifacts được ignore, không tự upload GitHub/hosting.
- [ ] Nếu cập nhật PythonAnywhere, người vận hành backup/giữ secret/DB, xem migration plan, collectstatic, deploy-check và Reload/smoke test theo [08](08-DEPLOYMENT.md).

**Dừng sau Prompt11. Không tự động commit, merge, push, upload hoặc deploy.**
