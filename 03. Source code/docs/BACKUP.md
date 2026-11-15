# Sao lưu và khôi phục SQLite

Chạy từ thư mục dự án, dùng đúng `.env`/`DATABASE_URL` của ứng dụng:

```powershell
.venv/Scripts/python.exe manage.py backup_db
.venv/Scripts/python.exe manage.py backup_db --output-dir D:/NT_Backups --keep 30
```

Lệnh dùng SQLite online backup API, đọc cả dữ liệu WAL đã commit, kiểm tra `quick_check`, rồi công bố file `.sqlite3` và manifest `.json` chứa SHA-256. Không dùng cách chép riêng file SQLite đang mở. Tên file dùng UTC. Mặc định `backups/`, giữ mọi bản; `--keep 30` chỉ giữ 30 bản do lệnh tạo có manifest hợp lệ. Thư mục này được bỏ qua Git. CSDL khác SQLite trả lỗi rõ ràng; cần công cụ sao lưu riêng của hệ CSDL đó.

## Lịch hằng ngày trên Windows

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install_backup_task.ps1 -At 02:00 -Keep 30
Get-ScheduledTask -TaskName NT-Dried-Seafood-Database-Backup | Get-ScheduledTaskInfo
Start-ScheduledTask -TaskName NT-Dried-Seafood-Database-Backup
```

Script tạo task gọi Python trực tiếp, quyền người hiện tại, không ghi đè task đã có. `-ExecutionPolicy Bypass` chỉ áp dụng tiến trình chạy script cài đặt vì máy kiểm thử đang chặn `.ps1`; không sửa policy toàn máy. Lịch này chạy khi tài khoản Windows đang đăng nhập; `StartWhenAvailable` chạy bù lần bỏ lỡ. Máy chủ chạy khi chưa đăng nhập cần quản trị viên cấu hình tài khoản dịch vụ trong Task Scheduler. Máy phải bật; kiểm tra LastTaskResult và file mới định kỳ. **Chưa cài task vào Windows trong lần rà soát này**; đã chạy và xác minh lệnh sao lưu. Giờ 02:00 và giữ 30 bản là mặc định vận hành đề xuất.

Linux: dùng đường dẫn thật của bản triển khai trong crontab, ví dụ:

```cron
0 2 * * * cd /srv/nt-seafood && .venv/bin/python manage.py backup_db --output-dir /srv/nt-backups --keep 30 >> /srv/nt-backups/backup.log 2>&1
```

Tạo thư mục log trước; múi giờ theo máy. Nên sao chép các bản đã xác minh sang ổ/máy khác với quyền truy cập hạn chế vì chứa dữ liệu khách hàng.

## Thử khôi phục

1. Chọn một cặp `.sqlite3`/`.json`; chạy `Get-FileHash <file.sqlite3> -Algorithm SHA256`, so với `sha256` trong manifest.
2. Chép bản sao sang một **đường dẫn mới**, không ghi đè CSDL đang dùng. Đặt `DATABASE_URL=sqlite:///D:/NT_Restore/restore.sqlite3` trong terminal riêng.
3. Chạy `python manage.py check`, mở ứng dụng trên cổng khác, đăng nhập và kiểm tra khách hàng/đơn hàng/tồn kho. Chỉ đổi cấu hình bản chạy thật sau khi đã dừng các tiến trình ghi và kiểm tra bản phục hồi; giữ bản gốc để quay lại.

Test tự động `core.test_reliability.BackupTests` tạo SQLite đang mở với WAL, sao lưu ba lần, đọc lại dữ liệu bản sao, kiểm tra hash và quy tắc giữ hai bản. Bản sao CSDL phát triển thật đã được tạo trong `artifacts/backup-review/`; không thay dữ liệu nguồn. Trỏ terminal riêng vào bản sao bằng DATABASE_URL: `manage.py check` qua, ORM đọc lại được 14 sản phẩm, 8 khách hàng, 6 đơn và 31 AuditLog tại thời điểm sao lưu.
