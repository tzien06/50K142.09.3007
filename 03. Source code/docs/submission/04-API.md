# 04. Hợp đồng API/HTTP phụ trợ

Có 6 mẫu URL có thể trả JSON, 5 view xử lý; không có REST CRUD/DRF/JWT/QR. Session cookie + CSRF, cùng origin. Các form khác trả HTML/redirect dù fetch gọi chúng.

| URL | Methods | View/quyền | Input | Output/status |
|---|---|---|---|---|
| /nhap/<slug:form_key>/ | GET/POST/DELETE | core.draft_views.draft_view qua alias core.views; theo role/key/resource | POST JSON object allowlist, scalar; body ≤32768 bytes | GET `{payload:{...}}` no-store; POST/DELETE `{ok:true}`; payload sai400; role403; resource/key404 |
| /san-pham/cap-ma/ | POST | catalog.views.product_code; CH | JSON `{name,code_token}` | `{code,code_token}` no-store; sai kiểu/token/name400; DB503; reservation tăng sequence |
| /don-hang/khach-hang/ | GET | orders.views.customer_search; CH/BH | q (cắt 100 ký tự) | `{rows:[{code,name,group_id,group__name}]}`, tối đa20, rỗng200; DB503 |
| /don-hang/tinh-tien/ | POST | orders.views.preview; CH/BH | form customer_code/cart (cart là chuỗi JSON) | `{customer,items,total}`; missing/invalid400, DB503 |
| /don-hang/<code>/tinh-tien/ | POST | cùng preview; CH/BH | form cart, units optional JSON string; customer lấy snapshot | cùng shape, customer không group_id; finalized400; missing order404 HTML; DB503 |
| /bao-cao/excel/ | GET | reports.views.export; CH | period/start/end/product/group | XLSX attachment khi200; filter/no-data JSON400; DB/render error JSON503 |

## Response quote

```json
{"customer":{"code":"KH00000001","name":"Tên khách","group_id":"LE","group__name":"Khách lẻ"},"items":[{"product_id":"MUC02","product__name":"Mực khô","unit":"kg","quantity":"2","sale_price":"100000","subtotal":"200000"}],"total":"200000"}
```

Ví dụ chỉ mô tả schema, không là giá cố định. Quote sửa không có group_id trong customer. Các số tiền/lượng là chuỗi Decimal; không có cost/phone/tổng doanh thu khách. Cart rỗng `{}` với khách hợp lệ trả items=[] và total='0'; thiếu khách mới vẫn400. Quote không giữ/trừ tồn; write services tái kiểm lượng/tồn/giá. Optional units giữ backend compatibility, UI sửa dòng hiện readonly.

## Draft schemas

| Key | Role | Fields |
|---|---|---|
| products / product-edit-code | CH | name/unit và 5 giá; chỉ thêm có wholesale_threshold |
| accounts | CH | phone/full_name/role, không password |
| customer-add; customers alias | CH/BH | name/address/note, không phone |
| customer-edit-code | CH/BH | name/address/note; CH thêm phone |
| inventory-update-code | CH/KHO | quantity/note |
| orders / order-edit-code | CH/BH | cart/customer_code/version/submission_key/units |

Giữ aliases customer-edit/inventory và key legacy của policy. GET lọc lại theo role hiện tại; nháp rỗng bị xóa khi POST JSON. Bool được chấp nhận như scalar do isinstance(int), là contract hiện có, không siết tiện trong QA. Picker form có quy tắc lưu payload rỗng riêng.

## Biên bảo mật và kiểm thử

Anonymous302 đến login, sai role403 HTML, CSRF403 HTML, method không hỗ trợ405 sau auth. Không bảo đảm mọi lỗi là JSON. Draft DB errors chưa có JSON503 mapping riêng; giữ behavior hiện tại. Export là response hỗn hợp XLSX/JSON, không JSON success.

Ma trận mới `test_all_json_routes_authentication_authorization_and_method_contracts` kiểm cả 6 mẫu URL/3 role/anonymous/wrong method. `test_json_validation_privacy_errors_and_csrf` kiểm invalid cart, empty, missing customer/order,503 và CSRF. Existing tests bổ sung code reservation/token, schema/scalars/draft isolation, filter/export/no-data. Kết quả [07](07-TESTING.md); inventory kiến trúc chi tiết [10A–10C](../architecture/api-inventory.md).
