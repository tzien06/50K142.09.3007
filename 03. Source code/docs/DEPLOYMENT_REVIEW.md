# Prompt 9 — Chuẩn bị triển khai website

Phạm vi: website môn học, Django **5.2.19**, mục tiêu Python 3.12, **SQLite**. Không sửa CSS/JavaScript/template, models, migration hay nghiệp vụ Prompt 1–8; không QR; thanh toán vẫn xác nhận thủ công. Không commit, push hoặc deploy.

## File thay đổi

| File | Thay đổi |
|---|---|
| `config/settings.py` | Nạp `.env`, đọc biến chuẩn và alias cũ, kiểm tra secret/host production, CSRF origins, HTTPS/cookie/HSTS/proxy, SQLite timeout, STATIC_ROOT tùy chọn |
| `.env.example` | Cấu hình localhost an toàn; ví dụ domain/disk HTTPS, không có secret/mật khẩu thật |
| `requirements.txt` | Khóa Django==5.2.19; giữ gunicorn/whitenoise/dj-database-url/openpyxl, thêm python-dotenv |
| `.gitignore` | Bỏ qua `.env.*` trừ `.env.example`, SQLite/journal và `data/` |
| `core/management/commands/bootstrap_prod.py` | OWNER_PHONE/OWNER_PASSWORD bắt buộc; validate SĐT/mật khẩu mới; idempotent; không đổi mật khẩu/trạng thái, không nâng quyền nhân viên trùng SĐT |
| `core/tests.py` | Cập nhật hai test bootstrap cũ theo yêu cầu Chủ có credentials rõ ràng |
| `core/test_deployment.py` | 8 test settings/bootstrap/HTTP production/static/đăng nhập/CSRF |
| `tools/check_deployment.py` | Chạy collectstatic và check --deploy bằng secret kiểm thử công khai, domain minh họa và SQLite tạm |
| `README.md` | Mục Triển khai website: Windows/Linux, biến môi trường, Gunicorn, TLS/proxy, SQLite/backup/update/restore |
| `docs/DEPLOYMENT_REVIEW.md` | Báo cáo này |

## Cấu hình production

- DEBUG=False yêu cầu secret ngẫu nhiên riêng ít nhất 50 ký tự và host cụ thể; chặn host wildcard, secret development/placeholder. Không tự tạo secret production trong repo.
- HTTPS_ENABLED=True mới bật secure cookie; SECURE_SSL_REDIRECT có thể đặt riêng sau khi TLS/proxy hoạt động. Development luôn không redirect HTTPS.
- HSTS mặc định HTTPS 3600 giây, có thể đặt 0; không tự áp dụng subdomain/preload. SECURE_PROXY_SSL_HEADER chỉ có khi chủ động đặt TRUST_PROXY_SSL_HEADER=True, sau khi xác minh proxy tin cậy.
- WhiteNoise sau SecurityMiddleware; storage production dùng CompressedManifestStaticFilesStorage qua STORAGES đúng Django 5.2. Development vẫn dùng StaticFilesStorage.
- DATABASE_URL đọc bằng dj-database-url; bỏ trống dùng file db.sqlite3 cũ. Đợt này giữ SQLite, báo lỗi nếu URL yêu cầu hệ CSDL khác. Không di chuyển/ghi đè CSDL thật.
- bootstrap_prod chỉ tạo dữ liệu nền và Chủ; mật khẩu chỉ được băm khi tạo mới. Tài khoản Chủ cũ bị xóa mềm vẫn giữ trạng thái đó, không tự kích hoạt lại.

## Kiểm thử

Tất cả lệnh development chạy với `DEBUG=True` trong tiến trình thử. Máy này đang có biến shell `DEBUG=release`; đây không phải boolean hợp lệ. Không đổi biến môi trường toàn máy, không tạo/ghi đè `.env` hiện tại.

| Lệnh/kiểm tra | Kết quả |
|---|---|
| `pip install -r requirements.txt` | Qua; Django đang là 5.2.19; thêm python-dotenv 1.2.4 |
| `pip check` | Không có dependency hỏng |
| `python manage.py check` | Qua, không có lỗi |
| `python manage.py test core.test_deployment --noinput` | **8/8 qua** |
| `python manage.py test --noinput` | **142/142 qua**, 226,964 giây; bao gồm toàn bộ test Prompt 1–8 và 8 test triển khai mới |
| `python manage.py collectstatic --noinput` (production test env) | Qua; 16 file nguồn, 48 file post-process; hashed manifest/gzip được tạo |
| `python manage.py check --deploy` (production test env) | Exit 0, không lỗi; hai cảnh báo W005/W021 không bị silence |
| `python manage.py makemigrations --check --dry-run` | Không có migration cần tạo |
| Đăng nhập/static HTTPS | Qua: HTTP→HTTPS, host lạ 400, thiếu CSRF 403, login đúng 302, trang chủ 200, secure cookies, hashed CSS 200, header proxy chỉ khi bật cờ |
| bootstrap lặp lại | Qua: đúng 3 vai trò/4 nhóm/1 Chủ, hash mật khẩu giữ nguyên, không có sản phẩm/tồn/khách/đơn; lỗi credentials rollback |
| Dữ liệu hiện tại | SHA-256 db.sqlite3 trước/sau giống nhau; bằng chứng trong artifacts/deployment/database-before.json và database-after.json |

Hai lỗi phát hiện trong test đầu đã sửa: DATABASE_URL rỗng khiến thư viện trả cấu hình rỗng (đã fallback SQLite); POST HTTPS trong smoke test thiếu Origin/Referer nên Django từ chối đúng (đã sửa request của test, không nới CSRF).

`tools/check_deployment.py` gọi hai lệnh production thật bằng cấu hình tạm và public test secret, không dùng secret thật; không migrate/bootstrap CSDL đang dùng. Log: `artifacts/deployment/collectstatic.log`, `check-deploy.log`. Test nghiệp vụ dùng test database riêng.

W005/W021: chủ động chưa bật HSTS includeSubDomains và preload vì website có thể nằm trên subdomain của lớp/trường. Không bật chỉ để xóa cảnh báo; chỉ đổi khi kiểm soát được toàn bộ phạm vi tên miền. Xem [Django checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/) và [WhiteNoise](https://whitenoise.readthedocs.io/en/stable/django.html).

## Ảnh hưởng localhost và giới hạn

- `.env` nay tự nạp; shell có ưu tiên, tên biến chuẩn có ưu tiên alias cũ. DEBUG không hợp lệ sẽ dừng sớm, cần đặt `DEBUG=True` rõ ràng trong terminal Windows hiện tại.
- Khi không có DATABASE_URL vẫn dùng nguyên db.sqlite3. Không bật secure cookies/redirect/HSTS cho DEBUG=True; đăng nhập localhost được test bằng bộ test cũ và mặc định HTTP.
- bootstrap_prod nay thiếu OWNER_PHONE/OWNER_PASSWORD sẽ báo lỗi, không báo thành công chỉ tạo bảng tham chiếu. Tên BOOTSTRAP_OWNER_* vẫn là alias khi chưa có OWNER_*.
- Runtime máy kiểm thử **Python 3.13.0**; chưa có Python 3.12 để chạy lại. Không thay Python dự án. Gunicorn không chạy trên Windows nên chưa kiểm thử tiến trình Gunicorn/Linux/TLS thật. Đây là các việc cần xác minh trên hosting trước khi công khai URL.
- Không có thay đổi UI nên không dựng lại ảnh Figma; bảng rà soát 165 ảnh của Prompt 8 giữ nguyên.

## Trước deploy thật còn cần

Chọn hosting hỗ trợ volume bền vững; cấp quyền ghi thư mục SQLite; cấu hình secret/Chủ riêng, host/origin thực; đặt TLS và proxy tin cậy; tiến trình tự khởi động; chạy migrate/bootstrap/collectstatic/check --deploy đúng môi trường; xác minh đăng nhập/static qua HTTPS; cài lịch backup và thử khôi phục. Khi cập nhật giữ nguyên volume/SECRET_KEY, sao lưu trước migration, không chạy seed_demo/flush/xóa SQLite. Hướng dẫn đầy đủ trong README và [BACKUP.md](BACKUP.md).
