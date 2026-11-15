# 12. Manifest bộ nộp cuối

Bản nộp: `dist/NT_Dried_Seafood_Final_Submission.zip`, một root folder `NT_Dried_Seafood/`. ZIP là snapshot working tree đã review trên nhánh release/final-submission, không phải Git commit mới. Commit nền `3ee177d` là bản 10D; các thay đổi Prompt11 chưa tự commit.

## Có trong ZIP

| Nhóm | Files/thư mục và mục đích |
|---|---|
| Entry/config | manage.py, config/*.py, requirements.txt, .python-version, .env.example, .gitignore, AGENTS.md, README.md |
| Django apps | accounts, catalog, customers, inventory, orders, reports, core; models/forms/views/urls/services/selectors/constants/helpers hiện có |
| Persistence | Toàn bộ migrations .py đang theo dõi, giữ labels/tables/constraints/callable paths; không kèm database |
| Tests | tests.py và test_*.py trong apps/core, gồm integration/architecture/reliability/deployment/packaging |
| Frontend | 64 templates HTML, 9 CSS, 12 JavaScript ứng dụng; partials, tokens, utilities money/date/draft/transport |
| QA/công cụ | tools/*.py và *.mjs, scripts/*.ps1; render/browser checks, deploy check, inventory, package builder |
| SRS/thiết kế | docs/SRS_SUMMARY.md, SRS_FULL.md, DESIGN.md, SCREENS_INDEX.md, OPEN_QUESTIONS.md; 165 PNG docs/screens |
| Kiến trúc/lịch sử | docs/architecture/*.md và các báo cáo QA/backup/UI có trong Git; số test của báo cáo cũ là lịch sử |
| Hồ sơ đồ án | docs/submission/01 đến13: FE/BE/API/DB, ERD/kiến trúc Mermaid, QA, deployment, phân công, nghiệm thu, demo, manifest, báo cáo cuối |
| Chỉ mục máy đọc | SUBMISSION-FILES.json trong ZIP: file paths/size/SHA256, commit nền/branch/trạng thái snapshot |

Danh sách **từng file** và hash thực tế nằm trong SUBMISSION-FILES.json của ZIP; không dùng bảng nhóm này thay kiểm nội dung archive. Manifest hash tất cả source/docs, trừ chính file manifest để tránh tự tham chiếu. SHA256 toàn ZIP nằm ở file ngoài `NT_Dried_Seafood_Final_Submission.zip.sha256`.

## Chỉ cung cấp bằng link

- Repository lấy từ git origin: [GitHub](https://github.com/dinhquang162/NT_dried_seafood_..git). .git/history/credentials không vào archive; chưa kiểm quyền truy cập công khai.
- Website do người dùng cung cấp: [PythonAnywhere demo](https://tkw248.pythonanywhere.com/). Không có credentials hosting trong bản nộp, không truy cập/cập nhật site trong Prompt11.
- File Figma vector online, SRS Word/PDF gốc và slide thuyết trình: chưa có link/file được xác minh trong source để đưa vào bộ nộp. Không tạo link hoặc tuyên bố đã có. PNG Figma, SRS Markdown, ERD và sơ đồ kiến trúc **đã nằm trong ZIP**.
- Tài liệu tham khảo hosting chính thức được dẫn ở [08](08-DEPLOYMENT.md); đây là link tham khảo, không là cấu hình hosting đã xác nhận.

## Không đưa vào ZIP

`.git/`, credentials Git, .env thật, .venv*, Python cache, browser profile, SQLite mọi môi trường, dữ liệu khách/đơn thật, backups, artifacts, dist, staticfiles đã collect, log thô và temporary files. Người nhận tự migrate/seed **DB thử mới** theo README. Dữ liệu seed demo được sinh từ source; password demo công khai không phải credentials production.

Các log/ảnh web generated trong artifacts chỉ là bằng chứng tại máy QA, không được nén kèm. Liên kết web captures trong báo cáo UI cũ có thể trỏ tới các đầu ra không kèm ZIP; xem PNG Figma và chạy lại tools trên DB thử để tái tạo. Không tuyên bố mọi liên kết báo cáo lịch sử tới artifacts đều là file có trong ZIP.

## Quy tắc chọn và kiểm tra

`tools/package_submission.py` dùng `git ls-files` + allowlist rõ root/extension. Chỉ bổ sung đúng 5 files Prompt11 chưa theo dõi: package builder, test_packaging.py và tài liệu11/12/13. Không lấy toàn bộ files untracked hoặc nén workspace đệ quy. File ngoài root/symlink/missing/credential đáng nghi chặn đóng gói; kiểm thêm các tracked paths ngoài allowlist.

Kiểm lại CRC, path traversal, duplicate members, allowlist, hash từng member, danh sách manifest và scanner nhận diện credential. Đây không phải chứng nhận forensic toàn bộ lịch sử Git hoặc OCR từng ảnh; source/ảnh tracked đã được review theo mục đích. Không in matched secret vào terminal/report.

Trong checkout Git đã review:

```powershell
.venv/Scripts/python.exe tools/package_submission.py
.venv/Scripts/python.exe tools/package_submission.py --verify dist/NT_Dried_Seafood_Final_Submission.zip
Get-FileHash -Algorithm SHA256 dist/NT_Dried_Seafood_Final_Submission.zip
```

Đối chiếu hash với file .sha256 bên cạnh. Tool verify dùng được không cần Git; tạo ZIP mới cần checkout Git và giữ đủ các additions đã định nghĩa. Không dùng zip toàn thư mục để thay tool này. Tool không xóa source, không stage/commit/push/upload/deploy.
