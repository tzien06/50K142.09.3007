# NT Dried Seafood

Website quản lý bán hải sản khô phục vụ đồ án đại học. Dự án đã hoàn thành các nhóm chức năng và refactor kiến trúc đến Prompt 10D; Prompt 11 chuẩn bị source, hồ sơ, kịch bản demo và ZIP nộp bài. Đây là ứng dụng Django chạy thật, không phải bản mockup hoặc hệ thống thương mại tải lớn.

## 1. Mục tiêu và phạm vi

Quản lý sản phẩm, nhân viên, khách hàng, đơn hàng, tồn kho và báo cáo doanh thu/lợi nhuận. Giao diện tiếng Việt theo ảnh Figma 393 × 873, dùng được trên desktop. Có lưu nháp, nhật ký, lịch sử và lệnh sao lưu SQLite.

Thanh toán tiền mặt hoặc chuyển khoản được xác nhận thủ công; không có QR, webhook, tích hợp ngân hàng hoặc trường phân biệt kênh thanh toán. Không có REST CRUD tổng quát, SPA hay tác vụ nền tự động được cài sẵn.

## 2. Công nghệ và kiến trúc

Python mục tiêu **3.12**, **Django 5.2.19**, SQLite, Django Templates, HTML/CSS/JavaScript thuần, openpyxl, WhiteNoise; Gunicorn dùng cho Linux WSGI phù hợp. Không dùng Bootstrap/Tailwind. Dependencies được khai báo trong [requirements.txt](requirements.txt).

| Lớp | Trách nhiệm |
|---|---|
| FE | templates/partials, CSS tokens/components/domain, utilities nhập tiền/ngày và controllers JS |
| BE | Forms kiểm đầu vào; constants, services xử lý nghiệp vụ/transaction; selectors đọc an toàn |
| API/HTTP | Views/URLs, session/CSRF/role, HTML/JSON/redirect; 6 mẫu URL JSON phụ trợ |
| DB | Models/ORM/SQLite, constraints/migrations, snapshots và bộ đếm mã |

Giữ Django MVT monolith với 7 app. Xem [kiến trúc](docs/submission/06-SYSTEM-ARCHITECTURE.md), [ERD/data dictionary](docs/submission/05-DATABASE.md), [API inventory](docs/submission/04-API.md). Không cần chia repo thành frontend/backend/api/database riêng.

## 3. Chức năng và vai trò

| Nhóm chức năng | Quyền |
|---|---|
| Đăng nhập SĐT 10 số, đăng xuất có xác nhận, trang chủ | CH/BH/KHO |
| Xem sản phẩm và bốn giá bán | CH/BH; BH không nhận giá nhập |
| Thêm/sửa/xóa mềm sản phẩm, lịch sử giá | CH |
| Tạo/xóa mềm tài khoản nhân viên | CH |
| Thêm/tra cứu/sửa khách | CH/BH; BH không nhận SĐT/tổng đơn/doanh thu, không sửa SĐT/nhóm |
| Đổi phân loại khách | CH, chỉ ảnh hưởng đơn tạo sau đó |
| Tạo/tìm/xem/sửa/xóa mềm đơn, xác nhận thanh toán | CH/BH |
| Xem tồn UC_05 | CH/BH |
| Tổng quan/tra cứu/nhập thêm tồn UC_07 | CH/KHO |
| Báo cáo/Excel/in | CH, chỉ đơn đã hoàn tất |

CH = Chủ cửa hàng, BH = nhân viên bán hàng, KHO = nhân viên kho. Quyền và privacy được kiểm ở server, không chỉ ẩn nút. Mật khẩu dùng hash Django.

Tạo đơn trừ tồn ngay trong transaction; sửa điều chỉnh chênh lệch; xóa mềm hoàn tồn một lần; thanh toán không trừ tồn lần hai. Giá bán, cost và nhóm khách được chụp vào đơn. SQLite Orders dùng BEGIN IMMEDIATE ở transaction ngoài cùng và giữ retry/compare-update guard. Giá/nhóm snapshot là nguồn báo cáo, không lấy cost hiện tại.

Mã sản phẩm đủ 5 ký tự theo tên (CA001/MUC01), mã đơn DH + 5 số. Unit sản phẩm mặc định hiển thị Kg và được sửa; unit sửa dòng đơn readonly. Đổi nhãn không tự quy đổi số lượng tồn kho. Tiền hiển thị 230.000, gửi backend 230000; tồn/lượng vẫn dùng Decimal riêng.

## 4. Cấu trúc source

```text
manage.py, requirements.txt, .python-version, .env.example
config/                    settings, URLs, WSGI
accounts/                  auth, roles, quản lý nhân viên
catalog/                   sản phẩm, mã, giá và lịch sử
customers/                 khách và nhóm, safe selectors
inventory/                 tồn, nhập thêm và lịch sử
orders/                    đơn, quote/pricing, giao dịch tồn
reports/                   bộ lọc, tính báo cáo và Excel exporter
core/                      nháp, audit, sequence, transactions, commands, tests
templates/, static/        giao diện và utilities dùng chung
scripts/                   demo Windows, backup/scheduler mẫu
tools/                     QA/render/browser/deploy checks, đóng gói
docs/                      SRS, DESIGN, 165 ảnh, kiến trúc, hồ sơ submission
```

ZIP có thêm SUBMISSION-FILES.json chứa danh sách và SHA-256 từng source file. Không kèm .git, .env, venv, database, backup, logs hoặc browser profile. Thư mục artifacts/dist/staticfiles là đầu ra local, không phải source nghiệp vụ.

## 5. Yêu cầu môi trường

- Python 3.12 có venv/pip và được thêm vào PATH; nếu dùng Python launcher thì có thể chọn `py -3.12`.
- Kết nối đến package index có đủ versions trong requirements để cài dependencies.
- Quyền ghi vào thư mục SQLite và các thư mục demo/static/backup do người dùng chọn.
- Node.js và Chrome CDP chỉ cần cho QA browser, không cần để chạy website.

Máy nghiệm thu hiện có Python 3.13.0/Windows; chưa chứng nhận Python 3.12/Linux. Venv mới đã cài thành công đúng requirements sau khi cấp truy cập mạng cho tiến trình kiểm thử; pip check không có lỗi. Phiên bản Django được giữ nguyên và có trên [PyPI](https://pypi.org/project/Django/5.2.19/). Xem [báo cáo bản nộp](docs/submission/13-FINAL-SUBMISSION-REPORT.md) để phân biệt kết quả cài mới, test bản giải nén và các giới hạn nền tảng.

## 6. Cài đặt từ Git hoặc ZIP

Giải nén ZIP, mở terminal tại NT_Dried_Seafood (nơi có manage.py). Nếu clone Git thì vào root repo. Không copy database/.env production vào môi trường demo.

Windows PowerShell:

```powershell
python --version
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

Lệnh Copy-Item chỉ dành cho thư mục mới **chưa có .env**; giữ nguyên .env nếu đã cấu hình. Kiểm Python là phiên bản mong muốn trước khi tạo venv. Không chạy lại lệnh tạo venv lên một môi trường đang dùng.

Linux/macOS:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
# Chỉ khi .env chưa tồn tại:
[ -e .env ] || cp .env.example .env
```

.env.example chứa cấu hình development minh họa, không phải production secret. Settings nạp .env từ root, biến shell ưu tiên. Không đưa .env lên Git.

## 7. Demo localhost an toàn trên Windows

Sau khi cài dependencies, cách đơn giản nhất:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_test.ps1
```

Mở **http://127.0.0.1:8000/**. Script đặt DEBUG=True và DATABASE_URL trỏ file riêng artifacts/manual-test/db.sqlite3, chạy migrate, seed_demo --with-orders và check rồi runserver trên loopback. Không chạm db.sqlite3 hiện tại. Chạy lại giữ dữ liệu/mật khẩu demo đã có. Nếu cổng bận, dùng `-Port 8010`; Ctrl+C để dừng. Không cần activate venv vì script gọi interpreter cụ thể.

| Vai trò demo local | Tên đăng nhập | Mật khẩu công khai chỉ dành cho demo |
|---|---|---|
| Chủ | 0900000001 | Demo@12345 |
| Bán hàng | 0900000002 | Demo@12345 |
| Kho | 0900000003 | Demo@12345 |

Không giả định các tài khoản này tồn tại trên PythonAnywhere và không tạo/chỉnh tài khoản production để demo. Nếu file demo cũ đã có mật khẩu riêng, seed không đặt lại mật khẩu.

## 8. Migrations và demo thủ công

Trong một **thư mục mới giải nén không có database**, để DATABASE_URL rỗng sẽ tạo SQLite tại root:

```powershell
$env:DEBUG='True'
$env:DATABASE_URL=''
.venv/Scripts/python.exe manage.py migrate --noinput
.venv/Scripts/python.exe manage.py seed_demo --with-orders
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000 --noreload
```

Trên Linux thay interpreter bằng `.venv/bin/python`, đặt `export DEBUG=True` và `unset DATABASE_URL` trong terminal demo mới. Các management command còn lại giống nhau.

Nếu đang ở checkout có dữ liệu thật, không dùng các lệnh seed trên database mặc định: dùng script Windows ở mục 7 hoặc đặt DATABASE_URL đến **đường dẫn mới tuyệt đối** trước migrate/seed. seed_demo chạy lại không tạo trùng hoặc đặt lại password; --with-orders tạo 4 đơn mẫu qua services và thực sự trừ tồn khi tạo lần đầu.

Migrations là lịch sử schema, phải giữ nguyên. Không reset/xóa/squash migration hoặc flush database để chạy demo. Production mới dùng bootstrap_prod (OWNER_PHONE/OWNER_PASSWORD do người vận hành cung cấp, không password mặc định); site đã có dữ liệu không cần bootstrap khi cập nhật.

## 9. Kiểm thử

```powershell
$env:DEBUG='True'
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py test --noinput
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
```

Trong Git checkout chạy thêm `git diff --check`; ZIP không có .git nên không dùng lệnh này để kiểm ZIP. Django test runner tạo database riêng, không chạy browser ghi vào production. Test bao gồm quyền/privacy, validation, snapshot, rollback, concurrency, nháp, bootstrap/backup và packaging.

`tools/check_refactor.py` gom các gate cho checkout Git, gồm Node checks và Markdown; output có thể đặt QA_OUTPUT_DIR. `tools/check_deployment.py` dùng public test config/SQLite tạm để collectstatic, deploy-check và WhiteNoise HTTPS smoke; không deploy. Browser runners yêu cầu server demo riêng và QA_ORIGIN đúng cổng; xem [QA](docs/submission/07-TESTING.md). Không chỉ chạy unit tests rồi tuyên bố đã kiểm browser.

## 10. Deployment và giữ dữ liệu

Site PythonAnywhere hiện có: người vận hành backup đúng database, giữ SECRET_KEY/.env/đường dẫn SQLite, cập nhật commit đã duyệt, cài requirements, kiểm migration plan, collectstatic, check --deploy và Web Reload. Không chạy seed/flush hoặc copy đè SQLite. Xem [hướng dẫn vận hành](docs/submission/08-DEPLOYMENT.md) và [backup/restore](docs/BACKUP.md).

Production cần DEBUG=False, SECRET_KEY riêng, ALLOWED_HOSTS cụ thể, CSRF origin đúng; DATABASE_URL là file SQLite bền vững, thư mục có quyền ghi. HTTPS/cookies/redirect/HSTS/proxy trust chỉ bật theo hạ tầng đã xác minh. Không HTTPS redirect localhost hoặc wildcard hosts production. Chỉ dùng gunicorn trên Linux deployment phù hợp; PythonAnywhere managed Web app dùng WSGI/Web tab, không chạy thêm runserver/Gunicorn thủ công.

Cấu hình static dùng STATIC_ROOT, WhiteNoise và CompressedManifestStaticFilesStorage khi DEBUG=False; phải chạy collectstatic sau cập nhật assets. Không dùng static root làm nơi chứa SQLite/backup. Lịch backup mẫu chưa đồng nghĩa lịch đã được cài trên hosting.

## 11. Repository, demo trực tuyến và hồ sơ

- Git origin hiện tại: [NT Dried Seafood trên GitHub](https://github.com/dinhquang162/NT_dried_seafood_..git). URL lấy từ cấu hình Git, chưa xác minh quyền truy cập công khai.
- Website do người dùng cung cấp: [tkw248.pythonanywhere.com](https://tkw248.pythonanywhere.com/). Không truy cập hoặc thay đổi production trong Prompt 11; không kèm credentials thật.
- [Bộ hồ sơ FE/BE/API/DB](docs/submission/01-PROJECT-OVERVIEW.md), [kịch bản demo](docs/submission/11-DEMO-SCRIPT.md), [manifest](docs/submission/12-SUBMISSION-MANIFEST.md), [báo cáo đóng gói](docs/submission/13-FINAL-SUBMISSION-REPORT.md).
- [SRS](docs/SRS_SUMMARY.md), [SRS đầy đủ](docs/SRS_FULL.md), [DESIGN](docs/DESIGN.md), [chỉ mục Figma](docs/SCREENS_INDEX.md), [quyết định mặc định](docs/OPEN_QUESTIONS.md).

## 12. Giới hạn và bàn giao

SQLite một writer, phù hợp quy mô đồ án; chưa stress/pentest hoặc chứng nhận nhiều instance. Kết quả browser dùng Chrome mô phỏng phone/desktop, chưa phải Samsung Internet vật lý. Fonts tải mạng có fallback, icon vector gốc chưa có và một số sai khác có chủ đích được ghi trong UI audit. Nháp offline chỉ đồng bộ khi có mạng, chưa hòa giải nhiều thiết bị.

ZIP không bao gồm database demo đóng sẵn, secret, credentials Git hay log thô. Nhóm tự điền bảng phân công, review kết quả, commit/push và cập nhật hosting khi được duyệt. Các báo cáo Prompt 1–10D được giữ làm lịch sử; báo cáo Prompt 11 là tình trạng bản nộp mới nhất.
