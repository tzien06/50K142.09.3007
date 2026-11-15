# Rà soát toàn hệ thống và môi trường test — 14/11/2026

## 15/11/2026 — thống nhất chữ Kg ở Quản lý sản phẩm

Widget đơn vị của form thêm/sửa sản phẩm hiển thị `kg`/`KG` thành `Kg`, kể cả khi render lại form lỗi. JS áp dụng cùng cách hiển thị khi khôi phục nháp hoặc đổi/rời ô. Các đơn vị tùy chỉnh khác được giữ nguyên, ô sản phẩm vẫn sửa được; riêng ô đơn vị Sửa đơn hàng vẫn khóa theo yêu cầu trước.

Không cập nhật bản ghi cũ, không sửa model/migration. `clean_unit()` vẫn lưu đơn vị kg theo quy ước `kg` hiện có. Đã kiểm tra mặc định/nháp trên Chrome 393 × 873 và 1280 × 873 mà không bấm Lưu nghiệp vụ.

`check`, toàn bộ **154 tests** và kiểm tra migrations đều đạt.

## 15/11/2026 — khóa lại đơn vị trong Sửa đơn hàng

Chỉ ô đơn vị của editor Sửa đơn hàng được đặt `readonly`, không đặt `disabled` và không đổi CSS. Đơn vị `kg` hiển thị thành `Kg`; không sửa giá trị trong hidden payload, dữ liệu lưu hoặc các đơn vị tùy chỉnh đã có. Chặn handler nhập đơn vị đối với ô readonly. Các ô đơn vị sản phẩm vẫn sửa được theo yêu cầu trước.

Đã kiểm tra Chrome 393 × 873 và 1280 × 873: không gõ sửa được `Kg`; nền vẫn `rgb(255,247,227)`, viền vẫn `rgb(237,205,152)`, hidden `units` không đổi. Không sửa models, migrations, dịch vụ lưu hoặc cập nhật bản ghi nghiệp vụ.

`manage.py check`, toàn bộ **153 tests** và kiểm tra migrations đều đạt.

## Yêu cầu mới nhất: mở khóa các ô đơn vị

Theo xác nhận «chỗ nào cũng đổi», bỏ khóa ở sản phẩm thêm/sửa và đơn vị trong editor sửa đơn. Thêm sản phẩm mặc định `kg`; sửa hiển thị đúng đơn vị hiện có, cho thay bằng chuỗi khác tối đa 10 ký tự theo model hiện tại. Đơn vị mới được lưu khi người dùng bấm Lưu, không cập nhật hàng loạt dữ liệu cũ.

Đơn vị dòng đơn được lưu vào `OrderItem.unit` đã tồn tại, không sửa đơn vị của Product hoặc các đơn khác. Không quy đổi số lượng/giá/tồn; tổng tiền và phép tính giữ nguyên. Giá trị hợp lệ đang nhập được lưu nháp, khôi phục qua preview và khi mở lại. Chặn rỗng/quá 10 ký tự ở server; ghi AuditLog theo luồng sửa đơn có sẵn. POST/preview/nháp sửa đơn nhận thêm trường tùy chọn `units` là JSON chuỗi ánh xạ mã sản phẩm → đơn vị, không thay URL hoặc cấu trúc cart cũ.

`check`, **153 tests** và `makemigrations --check --dry-run` đạt, không có migration mới. `node tools/unit_edit_review.mjs` đã lưu/mở lại đơn vị sản phẩm và dòng đơn, kiểm tra nháp, focus, nút Lưu, tổng tiền không đổi và chặn rỗng ở 393 × 873 và desktop. Các ghi chú khóa kg ở các mục cũ bên dưới đã được thay thế bởi yêu cầu này. Không đổi model/kiểu cột, không chạy cập nhật dữ liệu hiện tại; chỉ thay giá trị khi người dùng Lưu.

## Bổ sung: sáu điều chỉnh nút, đơn vị và ngày

1. Nút Xác nhận đơn vẫn disabled khi chưa đủ dữ liệu; bấm vùng nút (hoặc Enter/Space) hiện lỗi thiếu khách/sản phẩm như F1.8. Không gửi POST tạo đơn hoặc quote. Khi đang chờ tính tiền mà dữ liệu không thiếu, không tự báo lỗi bắt buộc.
2. Rà soát các ô đơn vị: sản phẩm thêm/sửa đã khóa server; đơn vị trong editor sửa đơn nay readonly + disabled, `kg`, nền vàng nhạt. Các chữ Kg bên cạnh **số lượng** là hậu tố; số lượng vẫn được nhập bình thường. Server tiếp tục lấy đơn vị từ sản phẩm, bỏ qua unit giả mạo.
3. Các thanh nút đáy dùng nền trắng chung: sản phẩm, tài khoản, khách, tồn, đơn và báo cáo. Giữ kích thước/công thức dữ liệu; không thêm đường xanh đánh dấu ảnh.
4. Utility `static/js/date-input.js` dùng cho Từ ngày/Đến ngày của báo cáo và tra cứu đơn. Gõ `10112026` → `10/11/2026`, `12112026` → `12/11/2026`; hỗ trợ nhập giữa chuỗi, xóa/dán và ISO có sẵn. FormData chuẩn hóa định dạng; Django vẫn kiểm tra ngày hợp lệ/thứ tự khoảng ngày.
5. Căn giữa nút duy nhất trong thanh tác vụ/hộp thoại, gồm Đóng của đơn hoàn tất, Xong trong picker và Sửa khi nhân viên xem khách. Nút tìm kiếm/xuất file full-width vốn có tâm ở giữa được giữ chiều rộng.
6. Sửa SVG đăng xuất: nét thân mũi tên kết thúc đúng ở đầu mũi tên, không kéo vượt ra ngoài.

`check` và **152 tests** đạt. `node tools/final_controls_review.mjs` đạt ở 393 × 873 và 1280 × 873; kiểm tra không gửi request từ nút khóa, kg khóa, thanh trắng, ngày nhập/thay tháng/con trỏ/FormData, nút đơn căn giữa và SVG. Bằng chứng `artifacts/controls-*.png`. Không thay CSDL/migrations hoặc deploy hosting.

## Bổ sung theo 3 ảnh phản hồi mới

- Trang chủ Bán hàng thêm **Quản lý sản phẩm** cuối danh sách, tổng cộng 6 mục; menu không lặp mục sản phẩm. Quyền xem sản phẩm của nhân viên giữ nguyên, không được sửa/xóa hoặc nhận giá nhập.
- Thanh Hủy/Lưu của cập nhật tồn kho dùng nền trắng, bỏ đường kẻ trên và viền Hủy mỏng như ảnh 3; giữ hai nút cạnh nhau và chừa safe area khi thiết bị cung cấp.
- Tiền được định dạng cả ở widget Django khi render lại lỗi, không chỉ nhờ JS. Bổ sung xử lý change/autofill, pageshow và compositionend; lỗi «Không được để trống» được bỏ khi chính ô tiền đó đã có giá trị hợp lệ. Không xóa các lỗi nghiệp vụ khác. FormData tiếp tục gửi số nguyên dạng chuỗi; CSDL/giới hạn giá không đổi.
- `check` và **151 tests** đạt. Runner `node tools/feedback_review.mjs` đã tái hiện bỏ trống hai giá thân thiết → form trả lỗi → nhập 190000/170000 → hiện 190.000/170.000, không còn báo bỏ trống. Kiểm tra 393 × 873 và 1280 × 873; ảnh `artifacts/feedback-sales-home-393.png`, `artifacts/feedback-inventory-bottom-393.png`, `artifacts/feedback-corrected-money-393.png`.
- Đã khởi động lại một server duy nhất tại http://127.0.0.1:8000/. Chưa deploy PythonAnywhere; hosting cần cập nhật source, collectstatic và reload để dùng bản sửa mới.

## Bổ sung: khóa kg ở cả thêm/sửa và xác minh tiền

Theo phản hồi mới, `kg` cố định ở **cả form thêm và sửa**, nền `--soft` như ô Khách lẻ mặc định. Backend bỏ qua unit giả mạo; ô này không nhận nháp cũ. Không cập nhật hàng loạt dữ liệu cũ hoặc đổi schema. Giá bán nhập `200000` hiện ngay `200.000`, FormData gửi `200000`, MoneyField vẫn lưu số Decimal.

Đã kiểm tra thật trên trình duyệt ở 393 × 873 và 1280 × 873 cho cả hai form; không tràn ngang. `manage.py check` và **150 tests** đạt. Ảnh mới: `artifacts/unit-money-add.png`, `artifacts/unit-money-edit.png`.

Phát hiện 3 Django runserver cũ cùng nghe cổng 8000; đã xác minh đều thuộc đúng workspace, dừng và chạy lại một bản mới duy nhất. `scripts/start_test.ps1` nay kiểm tra cổng và từ chối mở thêm bản trùng. Web test tiếp tục tại http://127.0.0.1:8000/.

## Phạm vi và kết quả

Đọc settings, permissions, forms, views, selectors/services, templates và JavaScript các nhóm chức năng; chạy kiểm thử, dựng 165 trạng thái và xem các ảnh nguồn/ảnh web theo bảng [UI_AUDIT_ALL.md](UI_AUDIT_ALL.md). Kiểm thử ghi dữ liệu trên SQLite riêng `artifacts/qa-review/ui.sqlite3`, không trỏ các runner vào CSDL đang dùng.

| Nhóm | Kiểm chứng |
|---|---|
| Đăng nhập/đăng xuất/trang chủ | 3 vai trò; đăng nhập, hủy/xác nhận đăng xuất, menu; server chặn sai quyền |
| Sản phẩm | Tạo → mã tự sinh → tiền hiển thị/số gửi backend → sửa → tồn ban đầu → xóa mềm; lỗi hết mã giữ form |
| Tài khoản | Tạo nhân viên Kho, xác nhận đúng tên/SĐT và xóa mềm; test backend tài khoản đã xóa không đăng nhập |
| Khách hàng | Tạo, đổi nhóm, nhân viên sửa trường được phép; response nhân viên không chứa SĐT thật |
| Tồn kho | Xác nhận tồn trước/sau, hủy chưa ghi, xác nhận nhập thành công; test định mức/nhật ký/rollback |
| Đơn hàng | Chọn từng khách bằng chuột, giỏ rỗng/sai, picker, quote, tạo/sửa/xóa/thanh toán/hủy, chặn đơn hoàn tất |
| Báo cáo | Trang kết quả và tải Excel thực; test tính tay/snapshot/nhóm/ngày/in/riêng tư |
| Nháp | 7 nhóm form qua rời trang trước debounce, đăng xuất/xóa local/đăng nhập lấy lại server; thử mất mạng và phục hồi |
| UI | 165 trạng thái 393 × 873: không tràn ngang/không lỗi mạng ngoài dự kiến; luồng thật thêm ở 1280 × 873 |

## Lỗi đã sửa

1. **Chọn khách bị che khi nhiều kết quả:** vùng khách cao cố định gây chồng vào khối sản phẩm. Cho vùng nhiều kết quả nở theo nội dung; giữ bố cục một kết quả.
2. **Chọn khách phụ thuộc quote:** cập nhật thẻ khách ngay từ kết quả tìm kiếm; giữ khách đã chọn khi giỏ nháp chưa hợp lệ. Trước đó số lượng 0 gây JSON HTTP 400 và thẻ khách không xuất hiện.
3. **Request tính tiền chưa đủ dữ liệu:** không gọi quote cho giỏ rỗng, thiếu khách hoặc số lượng/JSON sai. Tổng rỗng là `0 đ`; chống request giống nhau, hủy/bỏ response cũ, hiển thị validation server và không tự retry liên tục. Preview chấp nhận `{ }` như `{}`. Quy tắc lưu đơn và giá không đổi.
4. **Nháp local có khách mới hơn server:** tránh hiển thị tên khách cũ với mã khách mới. Chỉ trong trường hợp khôi phục này và giỏ chưa đủ dữ liệu, có một preview giỏ rỗng để lấy tên/nhóm đúng; đây là request phục hồi cần thiết, không phải vòng lặp tính tiền. Đã kiểm tra khách KH00000002 hiện đúng Trần Văn Nam khi server còn KH00000001.
5. **Định dạng tiền chưa có trong source hiện tại:** thêm utility `money-input.js`, opt-in `data-money` cho 5 trường giá sản phẩm. Hiển thị `230.000`, FormData và JSON nháp gửi `230000`. Giữ con trỏ khi nhập/dán/thay đoạn/xóa cạnh dấu chấm. Không chuyển qua Number, không làm tròn số lớn; giá trị sai giữ để server báo lỗi. Không gắn cho số lượng/SĐT/mã. Backend vẫn kiểm tra > 0 và giới hạn tiền hiện có.
6. **Hết mã sản phẩm gây 500:** bắt ValueError tại bước cấp mã khi thêm sản phẩm, trả form lỗi lưu 503, giữ dữ liệu; không sửa giới hạn mã hoặc dữ liệu hiện có.

Không đổi công thức giá, thanh toán thủ công, báo cáo, models, URL hoặc migrations; không QR, không thêm thư viện. Bổ sung 4 test backend và 2 runner trình duyệt.

## Kiểm tra đã chạy

- `.venv/Scripts/python.exe manage.py check`: đạt.
- `manage.py test --noinput`: **149 tests đạt** (145 bài có sẵn + 4 hồi quy).
- `manage.py makemigrations --check --dry-run`: không thay đổi.
- `pip check`, compile Python và `node --check`: đạt.
- `backup_db --output-dir artifacts/manual-test/backups --keep 2`: đã sao lưu CSDL demo và tạo SHA-256; không chạy thao tác khôi phục/ghi đè CSDL thật.
- `tools/check_deployment.py`: collectstatic và check --deploy exit 0. Còn W005/W021 do chủ động không bật HSTS cho subdomain/preload, theo cấu hình Prompt 9; không tắt cảnh báo.
- 7 script `render_*_review.py` + `node tools/full_ui_review.mjs`: **165/165 trạng thái**; ảnh/manifest tại `artifacts/full-review/`.
- `node tools/end_to_end_review.mjs`: tạo/sửa/xóa thật sản phẩm/tài khoản/khách/nhóm, nhập kho, Excel, quyền và đăng xuất; thêm kiểm tra nhập tiền/con trỏ/FormData, điện thoại và desktop. Kết quả `artifacts/qa-review/end-to-end.json`.
- `node tools/order_input_review.mjs`: bấm từng kết quả, giỏ rỗng/sai không gọi quote, nháp local mới hơn server, picker/tính tổng; các response quote đều 200, không lặp khi đứng yên.
- `node tools/orders_flow_review.mjs`: tạo → sửa → hủy/thanh toán → chặn sửa đơn hoàn tất → tạo/xóa, đạt.
- `node tools/draft_reliability_review.mjs`: 7 nhóm nháp đạt; bằng chứng `artifacts/reliability/browser-results.json`.

Các phản hồi 503 trong log render là lỗi được inject có chủ đích để dựng màn lỗi, không phải lỗi CSDL thật.

## Chỗ còn lệch và giới hạn

- 161 trạng thái đã khớp theo quan sát; 4 lệch nhỏ còn ghi rõ trong bảng: D.3.12 địa chỉ dài xuống dòng; F2.1/F2.3/F2.6 nét bút SVG/khoảng cách nhãn. Không tuyên bố trùng từng pixel hoặc không thể còn lỗi khác.
- Chrome giả lập 393 × 873 và desktop; chưa thử Samsung vật lý, chưa đánh giá tải lớn hoặc truy cập PythonAnywhere trong vòng này.
- Runtime sẵn có là **Python 3.13.0**, Django **5.2.19**; máy không có Python 3.12 để kiểm tra mục tiêu runtime 3.12. Không tự cài/đổi Python.

## Môi trường cho người dùng thử

Đã chuẩn bị `.venv` và script [start_test.ps1](../scripts/start_test.ps1). Script dùng CSDL riêng `artifacts/manual-test/db.sqlite3`, seed sản phẩm/khách/tồn/4 đơn mẫu; chạy lại giữ dữ liệu đã test. Không xóa hoặc ghi đè `db.sqlite3` hiện tại. Web local: **http://127.0.0.1:8000/**, đã kiểm tra trang đăng nhập trả HTTP 200.

| Vai trò | SĐT | Mật khẩu demo |
|---|---|---|
| Chủ | 0900000001 | Demo@12345 |
| Bán hàng | 0900000002 | Demo@12345 |
| Kho | 0900000003 | Demo@12345 |

Mở lại từ thư mục dự án bằng `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_test.ps1`. Có thể activate bằng `.\.venv\Scripts\Activate.ps1`. Script tự dùng Python của venv và đặt DEBUG cho localhost; không cần đổi `.env`.

## File thay đổi

- `catalog/forms.py`, `catalog/views.py`, `catalog/tests.py`: widget tiền, lỗi hết mã, test.
- `orders/views.py`, `orders/tests.py`, `templates/orders/form.html`, `static/js/orders.js`, `static/css/orders.css`: khách/quote/nháp và hồi quy.
- `static/js/money-input.js` (mới), `static/js/app.js`, `static/js/catalog.js`, `templates/base.html`: utility tiền và tích hợp FormData/nháp/dirty.
- `scripts/start_test.ps1`, `tools/end_to_end_review.mjs`, `tools/order_input_review.mjs` (mới): chạy demo và kiểm tra.
- `README.md`, `tools/build_ui_audit.py`, `docs/UI_AUDIT_ALL.md`, tài liệu này: hướng dẫn và bằng chứng rà soát.

Không commit, push hoặc deploy.
