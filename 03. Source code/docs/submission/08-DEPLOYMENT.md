# 08. Cài đặt, chạy local và cập nhật PythonAnywhere

Các bước trong tài liệu là hướng dẫn cho người vận hành, **không được agent thực hiện trên hosting** trong 10D. Website đã chạy trên PythonAnywhere theo thông tin người dùng; đường dẫn/venv/WSGI/HTTPS thật chưa được truy cập để kiểm chứng. Không tạo lại secret, reset/flush/copy đè SQLite, đổi password hoặc seed production.

## Local Windows

```powershell
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_test.ps1
```

Script demo tạo/migrate/seed file riêng artifacts/manual-test/db.sqlite3, không database đang dùng. Mở 127.0.0.1:8000; tài khoản demo Chủ/Bán hàng/Kho lần lượt là 0900000001, 0900000002, 0900000003, mật khẩu Demo@12345 (chỉ dữ liệu demo). Nếu đã có .venv đúng dependencies thì không tạo lại. Máy QA hiện có Python 3.13, chưa chạy được bước tạo 3.12 ở trên.

Chạy acceptance: `.venv/Scripts/python.exe tools/check_refactor.py`. Browser runners cần Chrome CDP9222 và server DB thử, đặt QA_ORIGIN=http://127.0.0.1:8003. Không chạy browser ghi trên PythonAnywhere.

## Biến môi trường

| Biến | Vận hành |
|---|---|
| SECRET_KEY | Secret hiện có phải giữ; production≥50ký tự, không hardcode/commit |
| DEBUG | False trên hosting, True local rõ ràng |
| ALLOWED_HOSTS | Host thật cụ thể, không * |
| CSRF_TRUSTED_ORIGINS | HTTPS origin thật khi cần |
| DATABASE_URL | sqlite:////home/<user>/.../db.sqlite3, dùng đúng file bền vững đang hoạt động |
| STATIC_ROOT | Thư mục collectstatic, tách khỏi static source và database |
| HTTPS_ENABLED/SECURE_SSL_REDIRECT | Bật khi HTTPS hosting đã đúng; localhost không redirect |
| TRUST_PROXY_SSL_HEADER | Chỉ bật nếu reverse proxy đáng tin cậy truyền đúng X-Forwarded-Proto |
| SECURE_HSTS_SECONDS | Thời gian thận trọng; include-subdomains/preload riêng, không bật mù |
| OWNER_PHONE/OWNER_PASSWORD | Chỉ bootstrap instance mới chưa có Chủ; không cần cho cập nhật thông thường |

settings.py nạp .env ở BASE_DIR bằng python-dotenv, ưu tiên shell. Chỉ sao chép .env.example để cấu hình một môi trường mới; không ghi đè .env production đang dùng. README có alias DJANGO_* cũ; ưu tiên tên chuẩn.

## Quy trình cập nhật site hiện có

1. Người dùng kiểm diff/tests và tự commit/push bản đã duyệt; ghi commit rollback. Kiểm working tree trên hosting, giữ .env/DB/backups ngoài Git và disk bền vững.
2. Tạm ngừng thao tác ghi khi bảo trì; dùng `python manage.py backup_db --output-dir <backup-dir>` với venv/env đúng database hiện có. Kiểm manifest/hash và giữ bản ngoài host; không cp riêng SQLite đang ghi.
3. Người vận hành cập nhật đúng commit đã duyệt, cài requirements bằng đúng venv. Xác nhận đường dẫn DATABASE_URL tuyệt đối và quyền ghi thư mục; không đổi file database khi pull code.
4. Chạy check, `showmigrations --plan`, `makemigrations --check --dry-run`. 10D không có migration mới; chỉ chạy migrate nếu kế hoạch migration đã được review, trong cửa sổ bảo trì sau backup.
5. Chạy `collectstatic --noinput`, `check --deploy` bằng cấu hình production thật trong console riêng. Không in secret vào log. W005/W021 còn ở cấu hình thử vì HSTS subdomains/preload được giữ False có chủ đích.
6. Kiểm Web tab: Python web app khớp virtualenv, source path và WSGI config trỏ project/config.settings; sau khi chuẩn bị xong người vận hành bấm Reload. Không thay WSGI đang đúng chỉ vì tài liệu có ví dụ. PythonAnywhere yêu cầu cấu hình Web/WSGI riêng, không dùng runserver hay chạy thêm Gunicorn thủ công trên dịch vụ managed này. [Hướng dẫn chính thức](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/).
7. Mapping /static/ phải trỏ STATIC_ROOT tuyệt đối đã collectstatic, kiểm hashed JS/CSS sau Reload. Không trỏ mapping vào static source hoặc DB directory. WhiteNoise vẫn có cấu hình cho môi trường WSGI khác. [Static Django trên PythonAnywhere](https://help.pythonanywhere.com/pages/DjangoStaticFiles/).
8. Người vận hành smoke test HTTPS/login3roles/static/quote/report/đăng xuất bằng dữ liệu được phép, kiểm error logs và lịch backup. Không dùng seed_demo/flush/bootstrap để “sửa” site đang có dữ liệu.

## Backup và khôi phục

[BACKUP.md](../BACKUP.md) mô tả online backup WAL, quick_check, SHA256 manifest và retention. Test đã khôi phục trên file mới; production chưa được restore trong QA. Khi cần phục hồi, dừng writers, giữ nguyên DB lỗi để điều tra và thử bản sao ở đường dẫn mới; chỉ chuyển DATABASE_URL sang bản đã kiểm chứng theo quyết định người vận hành, không ghi đè mù. Code rollback không đòi xóa SQLite.

Chưa xác minh lịch backup/scheduler đang bật, dung lượng/quyền thư mục, giới hạn gói hosting hoặc HTTPS/proxy thực tế. Không khẳng định deployment thật đã được nghiệm thu chỉ từ production check local.
