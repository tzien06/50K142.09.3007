# Inventory JSON / HTTP hiện có

## Đối chiếu sau Prompt 10C

Giữ nguyên 6 mẫu URL/5 view, methods, payload, response/status/headers. Nháp hiện được xử lý bởi [core/draft_views.py](../../core/draft_views.py) qua alias `core.views.draft_view`, policy độc lập menu tại [draft_policy.py](../../core/draft_policy.py), đọc/ghi qua selectors/services. Quote ở [orders/quoting.py](../../orders/quoting.py), alias `orders.views.quote` còn dùng được. Excel renderer ở [reports/exporters.py](../../reports/exporters.py), không đổi HTTP export.

Baseline mới có thêm trường `units` dạng chuỗi JSON trong nháp orders và optional form input khi quote/sửa đơn; giữ validation `parse_units` (dict tối đa 100, unit string trim dài 1–10), lỗi JSON400 như trước. UI sửa dòng đơn hiện readonly, backend compatibility input vẫn giữ. Product code prefix hiện tối đa 3 ký tự, tổng 5 ký tự (CA001/MUC01); không còn mô tả tiền tố luôn hai ký tự. Search helper chuyển sang core.text, không đổi output.

Các phần dưới là inventory gốc được cập nhật các chi tiết này; [báo cáo 10C](refactor-10c-report.md) ghi kiểm chứng runtime.

Đối chiếu `config/urls.py` và các `urls.py`/view thực tế tại HEAD `9bc2869`. Có **6 mẫu URL có thể trả JSON**, tương ứng 5 view xử lý; hai URL preview dùng cùng view. Không có API CRUD REST tổng quát, JWT, DRF hoặc endpoint QR/ngân hàng. Không tạo API mới trong 10A.

## 1. Hợp đồng chung

- Authentication bằng Django session cookie sau đăng nhập SĐT/password. CH = Chủ, BH = bán hàng, KHO = kho.
- `roles_required` bọc login_required: chưa đăng nhập redirect 302 đến login có `next`; sai vai trò trả 403 HTML. Draft dùng login_required + kiểm role thủ công. Không cam kết mọi lỗi là JSON.
- CSRF cho POST/DELETE, thường gửi X-CSRFToken hoặc csrfmiddlewaretoken trong form. CSRF lỗi là 403 HTML (`core.views.csrf_failure`), method sai 405. Thứ tự decorator có thể trả auth/permission trước method.
- Không có version `/api/v1`, token auth hay quy tắc CORS riêng. Các caller JS cùng origin, session/CSRF middleware chung.
- POST preview dùng form-urlencoded/multipart, không đọc JSON body. POST draft và cấp mã đọc JSON body; đừng trộn hai kiểu input.

## 2. Danh sách tổng hợp

| URL | Method | View | Quyền | Đầu vào | Thành công | Mục đích |
|---|---|---|---|---|---|---|
| `/nhap/<slug:form_key>/` | GET, POST, DELETE | core.views.draft_view | Đăng nhập, theo key/role/entity | GET/DELETE key; POST JSON fields | GET `{payload:{…}}`; ghi/xóa `{ok:true}` | Nháp theo tài khoản/form |
| `/san-pham/cap-ma/` | POST | catalog.views.product_code | CH | JSON name/code_token | `{code,code_token}` | Reservation mã theo tên, không tạo Product |
| `/don-hang/khach-hang/` | GET | orders.views.customer_search | CH, BH | query q | `{rows:[…]}` | Chọn khách theo tên |
| `/don-hang/tinh-tien/` | POST | orders.views.preview | CH, BH | form customer_code/cart | `{customer,items,total}` | Preview đơn mới |
| `/don-hang/<str:code>/tinh-tien/` | POST | orders.views.preview | CH, BH | code và form cart | `{customer,items,total}` | Preview sửa, dùng snapshot nhóm/khách |
| `/bao-cao/excel/` | GET | reports.views.export | CH | query period/start/end/product/group | XLSX; **JSON chỉ khi lỗi** | Xuất báo cáo cùng bộ lọc |

## 3. Nháp — GET / POST / DELETE

Source: [core/views.py](../../core/views.py), [core/drafts.py](../../core/drafts.py), [core/navigation.py](../../core/navigation.py).

Key đang phục vụ form:

| form_key | Quyền | POST allowlist |
|---|---|---|
| `products` | CH | name, unit, cost_price, retail_price, wholesale_price, loyal_retail_price, loyal_wholesale_price, wholesale_threshold |
| `product-edit-<code>` | CH | Như trên nhưng không có wholesale_threshold |
| `accounts` | CH | phone, full_name, role; không password |
| `customer-add` | CH, BH | name, address, note; không phone |
| `customer-edit-<code>` | CH, BH | name, address, note; chỉ CH có phone |
| `inventory-update-<code>` | CH, KHO | quantity, note |
| `orders`, `order-edit-<code>` | CH, BH | cart, customer_code, version, submission_key, units |

Các alias key `customers`, `customer-edit` có schema name/address/note; `inventory` có product_code/quantity/note. Policy DRAFT_ROLES giữ cả key điều hướng legacy: reports, stock, customer-search vẫn GET payload rỗng/DELETE hoặc POST object rỗng theo quyền, không có fields nghiệp vụ mới. Key không được ánh xạ policy trả 404. FEATURES chỉ còn là menu.

Validation: key edit kiểm resource tồn tại; sản phẩm còn kinh doanh, stock gắn sản phẩm còn kinh doanh, order còn Đang xử lý; customer tồn tại. POST body tối đa 32768 bytes, JSON object, không fields ngoài allowlist; giá trị được kiểm bằng isinstance(str/int/float/null), không dict/list. **bool cũng lọt kiểm tra này vì Python coi bool là int**; đây là quan sát hiện trạng, chưa sửa validation. Cart dùng chuỗi JSON, không object lồng. Trường nháp chưa được validate như lúc lưu nghiệp vụ: không xác nhận giá/số lượng/phone đúng chỉ vì lưu nháp thành công.

GET giới hạn theo user và lọc lại fields cho vai trò hiện tại, `Cache-Control: no-store`. Nháp không có trả `{payload:{}}`, không 404. POST có nội dung tạo/update; nháp rỗng/chỉ trường kỹ thuật xóa record, vẫn `{ok:true}`. DELETE xóa record của user/key, idempotent. Lỗi payload 400 `{error:'Có lỗi xảy ra!'}`; sai role 403 HTML; resource/key không hợp lệ 404. View không có nhánh bắt DatabaseError riêng để trả JSON 503: lỗi CSDL có thể đi qua lỗi server Django.

Caller: app.js generic, orders.js riêng; inventory.js cũng DELETE khi Hủy. Generic local key `nt-draft:<user>:<key>`, order key `nt-order:<user>:<key>`; tên key là hợp đồng khôi phục dữ liệu, không đổi khi chỉ refactor.

## 4. Cấp mã sản phẩm — POST

Input `{name:'Cá mập', code_token:''}`. `name`/token phải là string, name tối đa 100 ký tự; JSON lỗi/token sai hoặc user token không khớp → 400 JSON error. CSDL lỗi → 503 JSON error.

`catalog.codes.reserve_code` lấy tối đa ba chữ ASCII chuẩn hóa từ từ đầu tên (dự phòng SP), mã đủ 5 ký tự; `Product.allocate_code` dùng IdentifierSequence. Token ký gắn user và code; token cùng tiền tố được dùng lại; tên rỗng chưa có reservation trả code/token rỗng. Không có max_age cho token reservation (khác receipt token 900 giây). Thành công 200 JSON code/code_token và `Cache-Control: no-store`.

Đây là POST có thể **tăng sequence/để hở số** dù chưa tạo sản phẩm, không phải GET chỉ đọc hay kiểm tra trùng tên. Submit thêm sản phẩm còn gọi reserve_code ở server và service tạo Product + Stock; không tin mã client gõ. Caller catalog.js khi blur tên/khôi phục nháp/submit.

## 5. Tìm khách của đơn — GET

`q` lấy tối đa 100 ký tự bằng cắt chuỗi (không báo lỗi nếu dài hơn). `orders.selectors.customers` chuẩn hóa NFC/casefold/dấu gạch qua core.text.search_key, tìm **tên**, không SĐT; duyệt kết quả trong Python, trả tối đa 20 theo name_key. q trống hoặc không thấy → rows rỗng, 200.

Mỗi row có `code`, `name`, `group_id`, `group__name`; name_key bị lấy ra để tìm, không còn trong row trả về. Không có phone/tổng đơn/doanh thu. DatabaseError → 503 `{error:'Có lỗi xảy ra!'}`. Caller orders.js debounce autocomplete. Không có endpoint JSON riêng tìm khách ở `/khach-hang/`; trang đó trả HTML.

## 6. Hai endpoint preview — POST

Input cart ví dụ chuỗi `{"MUC02":"2"}`, customer_code cho tạo mới. Endpoint sửa lấy khách/nhóm từ order snapshot, không cho client đổi khách qua customer_code. Không nhận giá nhập/giá bán làm đầu vào tính giá.

`orders.views.quote` dùng services.parse_cart/prices: cart không rỗng tối đa 100 mã, quantity str/int không bool, Decimal hữu hạn >0, tối đa 2 số lẻ, trong giới hạn lượng; sản phẩm phải đang kinh doanh, tổng trong giới hạn. Preview cho phép cart rỗng thành items=[]/total='0' nếu khách hợp lệ. Tạo mới thiếu khách → 400; sửa đơn không editable → 400; không có order → 404 HTML; DatabaseError → 503 JSON.

Thành công 200:

```json
{
  "customer": {"code":"KH00000001", "name":"Tên khách", "group__name":"Tên nhóm", "group_id":"LE"},
  "items": [{"product_id":"MUC02", "product__name":"Tên sản phẩm", "unit":"kg", "quantity":"2", "sale_price":"100000", "subtotal":"200000"}],
  "total":"200000"
}
```

Ví dụ minh họa shape, không phải bảng giá hoặc dữ liệu cố định. Preview sửa hiện không có group_id trong object customer (chỉ code/name/group__name); giữ khác biệt này khi tách code. Items/tổng dùng chuỗi Decimal; không trả cost_price_at_sale/phone/tổng doanh thu khách. Preview hiện không trả tồn, không kiểm/khóa tồn và không lưu đơn. Tồn đến từ picker selectors/template; kiểm vượt tồn và transaction ở lúc ghi vẫn là nguồn quyết định.

Caller orders.js fetch quote; form HTML cùng dùng helper quote cho SSR. Không nhân đôi công thức khi chuyển helper ra khỏi view.

## 7. Xuất Excel — response hỗn hợp

Query: `period=week|month|quarter|custom`, `start`/`end` định dạng dd/mm/yyyy hoặc yyyy-mm-dd khi custom, `product` code hoặc rỗng, `group` code hoặc rỗng. `ReportFilterForm` kiểm choice, ngày bắt buộc/thứ tự; choice sản phẩm lấy CSDL, nhóm từ GROUPS. Không custom thì ngày gửi thêm bị disabled/không dùng.

Thành công: workbook bytes, content type application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, attachment bao-cao-doanh-thu.xlsx, Cache-Control private/no-store. Không có JSON `{success:…}` khi thành công.

Lỗi 400 JSON khi filter không hợp lệ hoặc không có giao dịch; 503 JSON cho DatabaseError/OSError/ValueError được bắt. reports.js kiểm status/content type, tải blob, mới báo thành công. Report context dùng cùng build_report cho trang HTML và Excel; chỉ CH được biết số liệu.

## 8. Những HTTP route không phải JSON API

Login/logout, quản lý tài khoản/sản phẩm/khách/tồn, tạo/sửa/picker/action đơn và lọc/kết quả báo cáo trả HTML hoặc redirect dù được gọi bằng fetch. `/don-hang/<code>/<kind>/` chỉ nhận kind delete/pay hợp lệ, không webhook hay endpoint REST DELETE. `/dang-xuat/` POST xác nhận ghi audit rồi logout; GET chỉ mở hộp thoại. Trạng thái lỗi form vẫn là HTML. Không tự bổ sung JSON endpoints cho những route này.

Khi refactor cần test cả status/content-type/redirect/CSRF/quyền/schema lỗi, không chỉ JSON thành công. Không thay tất cả lỗi auth thành JSON nếu chưa có yêu cầu thay hợp đồng.
