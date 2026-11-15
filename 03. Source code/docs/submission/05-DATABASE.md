# 05. Database, ERD và data dictionary

SQLite qua Django ORM; DATABASE_URL có thể chỉ định file, rỗng dùng BASE_DIR/db.sqlite3. Không đổi schema/models/migrations trong 10D. Tất cả metadata dưới đây lấy từ models thật bằng tools/build_submission_inventory.py, không dựa tên bảng suy đoán trong SRS.

| Model | Ý nghĩa nghiệp vụ |
|---|---|
| accounts.Role | Ba vai trò CH/BH/KHO và tên/mô tả |
| accounts.User | Tài khoản SĐT, mật khẩu hash, vai trò, trạng thái và người/thời điểm xóa |
| catalog.Product | Sản phẩm, năm giá, ngưỡng sỉ, đơn vị, trạng thái kinh doanh |
| catalog.PriceHistory | Giá trị cũ/mới, nội dung sửa, người sửa và thời điểm |
| customers.CustomerGroup | Bốn nhóm khách cố định |
| customers.Customer | Tên/SĐT/địa chỉ/ghi chú, khóa tìm tên và nhóm hiện tại |
| inventory.Stock | Một dòng tồn theo sản phẩm, định mức và lượng nhập gần nhất |
| inventory.StockHistory | Nhập/xuất, lượng thay đổi, tồn trước/sau, ghi chú/người/thời điểm |
| orders.Order | Khách/nhóm snapshot/tổng/trạng thái, UUID, version và các actor/time |
| orders.OrderItem | Sản phẩm, lượng/đơn vị, giá bán/cost snapshot, thành tiền |
| core.IdentifierSequence | Bộ đếm theo namespace, không reset khi cập nhật |
| core.AuditLog | Nhật ký bắt buộc, đối tượng, chi tiết và người/thời điểm |
| core.Draft | Payload nhập dở theo user/form key, không phải đơn đã lưu |

## ERD

```mermaid
erDiagram
    ROLE ||--o{ USER : role
    USER o|--o{ USER : deleted_by
    CUSTOMER_GROUP ||--o{ CUSTOMER : current_group
    CUSTOMER_GROUP ||--o{ ORDER : snapshot_group
    CUSTOMER ||--o{ ORDER : customer
    USER ||--o{ ORDER : created_by
    USER o|--o{ ORDER : updated_deleted_paid_by
    ORDER ||--o{ ORDER_ITEM : items
    PRODUCT ||--o{ ORDER_ITEM : product
    PRODUCT ||--o| STOCK : stock
    STOCK ||--o{ STOCK_HISTORY : history
    USER ||--o{ STOCK_HISTORY : actor
    PRODUCT ||--o{ PRICE_HISTORY : history
    USER ||--o{ PRICE_HISTORY : actor
    USER ||--o{ AUDIT_LOG : actor
    USER ||--o{ DRAFT : user
    IDENTIFIER_SEQUENCE {
        string namespace PK
        bigint value
    }
```

ERD thể hiện 13 models ứng dụng; các cạnh updated/deleted/paid là ba FK nullable riêng trong Order (bảng dictionary ghi rõ). Product có tối đa một Stock ở schema; service tạo sản phẩm luôn tạo Stock0. Bảng auth/contenttypes/session và M2M permissions của Django nằm ngoài sơ đồ nghiệp vụ.

## Quan hệ và ràng buộc

Các FK nghiệp vụ/history/audit dùng PROTECT; Draft.user dùng CASCADE. Xóa mềm Product/User/Order không xóa FK lịch sử. Order.delete trực tiếp bị chặn để buộc đi qua service hoàn tồn. Không dùng QuerySet.delete thay dịch vụ chỉ vì model có delete hook.

Product name/name_key unique, có check giá >0/ngưỡng>1/mã; Customer.phone unique/10 số; User.phone PK/10 số; Stock.product OneToOne và lượng không âm; Order submission_key UUID unique, mã DH+5 số, total không âm; OrderItem lượng>0/giá không âm; Draft unique(user,form_key). Validators Django và constraints DB là hai ranh giới khác nhau: không giả định mọi trường có validator đều có DB check tương ứng.

Đơn chụp nhóm, tên nhóm, giá bán, giá vốn và đơn vị dòng. Không có payment_method, số tiền đã thu, chiết khấu, QR hoặc giao dịch ngân hàng. Không tạo cột để minh họa tính năng chưa tồn tại. AuditLog có 6 actions bắt buộc và actor/target/details/time. IdentifierSequence là dữ liệu cần giữ khi backup/restore.

Kho vẫn tính theo kg. Đổi chuỗi đơn vị của sản phẩm không chuyển đổi số lượng tự động; source không có bảng quy đổi đơn vị. Không suy ra chức năng quy đổi gói/thùng từ một ô nhãn editable.

## Migrations

| App | Files migration |
|---|---|
| accounts | `0001_initial.py` |
| catalog | `0001_initial.py`, `0002_remove_pricehistory_id_pricehistory_code.py`, `0003_product_name_key.py` |
| customers | `0001_initial.py`, `0002_customer_name_key.py` |
| inventory | `0001_initial.py`, `0002_remove_stockhistory_id_stockhistory_code.py` |
| orders | `0001_initial.py`, `0002_remove_orderitem_id_orderitem_code.py`, `0003_order_submission_key_order_version.py`, `0004_alter_order_submission_key.py` |
| reports | Không có models hoặc migration riêng |
| core | `0001_initial.py`, `0002_identifiersequence.py` |

Migration lịch sử giữ nguyên. Dry-run phải báo No changes detected. Fresh migrate chạy trên SQLite QA mới; không áp migration QA vào production. Test constraints, atomic rollback, concurrency last-stock, stock delta, soft delete, idempotency, snapshot report, backup/restore dùng DB riêng.

## Data dictionary đầy đủ

Các kiểu là Django field types; Decimal(max_digits,decimal_places), NULL, UNIQUE, default và on_delete ghi theo metadata. User gồm cả password/last_login/is_superuser kế thừa; mật khẩu chỉ hash. Đây là tài liệu cấu trúc, không chứa dữ liệu người dùng.

### accounts.Role — `accounts_role`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=4 |
| `name` / `name` | CharField | NOT NULL; max_length=100 |
| `description` / `description` | TextField | NOT NULL |

### accounts.User — `accounts_user`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `password` / `password` | CharField | NOT NULL; max_length=128 |
| `last_login` / `last_login` | DateTimeField | NULL |
| `is_superuser` / `is_superuser` | BooleanField | NOT NULL; default=False |
| `phone` / `phone` | CharField | PK; NOT NULL; max_length=10 |
| `full_name` / `full_name` | CharField | NOT NULL; max_length=100 |
| `role` / `role_id` | ForeignKey | NOT NULL; FK → accounts.Role; PROTECT |
| `is_active` / `isActive` | BooleanField | NOT NULL; default=True |
| `is_staff` / `is_staff` | BooleanField | NOT NULL; default=False |
| `created_at` / `created_at` | DateTimeField | NOT NULL; auto_now_add |
| `deleted_at` / `deleted_at` | DateTimeField | NULL |
| `deleted_by` / `deleted_by_id` | ForeignKey | NULL; FK → accounts.User; PROTECT |

Constraints: `user_phone_10_digits`.

Quan hệ M2M Django: `groups`, `user_permissions`.

### catalog.Product — `catalog_product`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=5 |
| `name` / `name` | CharField | UNIQUE; NOT NULL; max_length=100 |
| `name_key` / `name_key` | CharField | UNIQUE; NOT NULL; max_length=100 |
| `unit` / `unit` | CharField | NOT NULL; max_length=10; default='kg' |
| `cost_price` / `cost_price` | DecimalField | NOT NULL; Decimal(9,0) |
| `retail_price` / `retail_price` | DecimalField | NOT NULL; Decimal(9,0) |
| `wholesale_price` / `wholesale_price` | DecimalField | NOT NULL; Decimal(9,0) |
| `loyal_retail_price` / `loyal_retail_price` | DecimalField | NOT NULL; Decimal(9,0) |
| `loyal_wholesale_price` / `loyal_wholesale_price` | DecimalField | NOT NULL; Decimal(9,0) |
| `wholesale_threshold` / `wholesale_threshold` | PositiveIntegerField | NOT NULL |
| `status` / `status` | CharField | NOT NULL; max_length=50; default='Đang kinh doanh'; choices=[('Đang kinh doanh', 'Đang kinh doanh'), ('Ngừng kinh doanh', 'Ngừng kinh doanh')] |
| `created_at` / `created_at` | DateTimeField | NOT NULL; auto_now_add |
| `updated_at` / `updated_at` | DateTimeField | NOT NULL; auto_now |
| `deleted_at` / `deleted_at` | DateTimeField | NULL |

Constraints: `product_name_case_insensitive`, `product_code_format`, `wholesale_threshold_gt_1`, `cost_price_positive`, `retail_price_positive`, `wholesale_price_positive`, `loyal_retail_price_positive`, `loyal_wholesale_price_positive`.

### catalog.PriceHistory — `catalog_pricehistory`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=6 |
| `product` / `product_id` | ForeignKey | NOT NULL; FK → catalog.Product; PROTECT |
| `actor` / `actor_id` | ForeignKey | NOT NULL; FK → accounts.User; PROTECT |
| `change` / `change` | CharField | NOT NULL; max_length=200 |
| `old_value` / `old_value` | TextField | NOT NULL |
| `new_value` / `new_value` | TextField | NOT NULL |
| `created_at` / `created_at` | DateTimeField | NOT NULL; auto_now_add |

### customers.CustomerGroup — `customers_customergroup`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=10 |
| `name` / `name` | CharField | NOT NULL; max_length=100 |

### customers.Customer — `customers_customer`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=10 |
| `name` / `name` | CharField | NOT NULL; max_length=50 |
| `name_key` / `name_key` | CharField | NOT NULL; max_length=100 |
| `phone` / `phone` | CharField | UNIQUE; NOT NULL; max_length=10 |
| `address` / `address` | CharField | NOT NULL; max_length=100; default='' |
| `group` / `group_id` | ForeignKey | NOT NULL; FK → customers.CustomerGroup; PROTECT; default='LE' |
| `note` / `note` | CharField | NULL; max_length=100 |

Constraints: `customer_phone_10_digits`.

### inventory.Stock — `inventory_stock`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=5 |
| `product` / `product_id` | OneToOneField | UNIQUE; NOT NULL; FK → catalog.Product; PROTECT |
| `quantity` / `quantity` | DecimalField | NOT NULL; Decimal(9,2); default=0 |
| `minimum` / `minimum` | DecimalField | NOT NULL; Decimal(9,2); default=0 |
| `last_received` / `last_received` | DecimalField | NOT NULL; Decimal(9,2); default=0 |
| `updated_at` / `updated_at` | DateTimeField | NOT NULL; auto_now |

Constraints: `stock_quantity_nonnegative`, `stock_minimum_nonnegative`, `stock_last_received_nonnegative`.

### inventory.StockHistory — `inventory_stockhistory`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=6 |
| `stock` / `stock_id` | ForeignKey | NOT NULL; FK → inventory.Stock; PROTECT |
| `quantity` / `quantity` | DecimalField | NOT NULL; Decimal(9,2) |
| `before` / `before` | DecimalField | NOT NULL; Decimal(9,2) |
| `after` / `after` | DecimalField | NOT NULL; Decimal(9,2) |
| `kind` / `kind` | CharField | NOT NULL; max_length=4; choices=[('Nhập', 'Nhập'), ('Xuất', 'Xuất')] |
| `note` / `note` | TextField | NOT NULL |
| `created_at` / `created_at` | DateTimeField | NOT NULL; auto_now_add |
| `actor` / `actor_id` | ForeignKey | NOT NULL; FK → accounts.User; PROTECT |

Constraints: `stock_history_positive`, `stock_history_nonnegative`.

### orders.Order — `orders_order`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `submission_key` / `submission_key` | UUIDField | UNIQUE; NULL; max_length=32 |
| `version` / `version` | PositiveIntegerField | NOT NULL; default=0 |
| `code` / `code` | CharField | PK; NOT NULL; max_length=7 |
| `created_at` / `created_at` | DateTimeField | NOT NULL; auto_now_add |
| `status` / `status` | CharField | NOT NULL; max_length=20; default='Đang xử lý'; choices=[('Đang xử lý', 'Đang xử lý'), ('Đã hoàn tất', 'Đã hoàn tất'), ('Đã xóa', 'Đã xóa')] |
| `total` / `total` | DecimalField | NOT NULL; Decimal(9,0) |
| `customer` / `customer_id` | ForeignKey | NOT NULL; FK → customers.Customer; PROTECT |
| `customer_group` / `customer_group_id` | ForeignKey | NOT NULL; FK → customers.CustomerGroup; PROTECT |
| `customer_group_name` / `customer_group_name` | CharField | NOT NULL; max_length=100 |
| `created_by` / `created_by_id` | ForeignKey | NOT NULL; FK → accounts.User; PROTECT |
| `updated_by` / `updated_by_id` | ForeignKey | NULL; FK → accounts.User; PROTECT |
| `deleted_by` / `deleted_by_id` | ForeignKey | NULL; FK → accounts.User; PROTECT |
| `paid_by` / `paid_by_id` | ForeignKey | NULL; FK → accounts.User; PROTECT |
| `updated_at` / `updated_at` | DateTimeField | NULL |
| `deleted_at` / `deleted_at` | DateTimeField | NULL |
| `paid_at` / `paid_at` | DateTimeField | NULL |

Constraints: `order_total_nonnegative`, `order_code_format`.

### orders.OrderItem — `orders_orderitem`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `code` / `code` | CharField | PK; NOT NULL; max_length=10 |
| `order` / `order_id` | ForeignKey | NOT NULL; FK → orders.Order; PROTECT |
| `product` / `product_id` | ForeignKey | NOT NULL; FK → catalog.Product; PROTECT |
| `quantity` / `quantity` | DecimalField | NOT NULL; Decimal(9,2) |
| `unit` / `unit` | CharField | NOT NULL; max_length=10; default='kg' |
| `sale_price` / `sale_price` | DecimalField | NOT NULL; Decimal(9,0) |
| `cost_price_at_sale` / `cost_price_at_sale` | DecimalField | NOT NULL; Decimal(9,0) |
| `subtotal` / `subtotal` | DecimalField | NOT NULL; Decimal(9,0) |

Constraints: `item_quantity_positive`, `item_prices_nonnegative`.

### core.IdentifierSequence — `core_identifiersequence`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `namespace` / `namespace` | CharField | PK; NOT NULL; max_length=40 |
| `value` / `value` | PositiveBigIntegerField | NOT NULL; default=0 |

### core.AuditLog — `core_auditlog`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `id` / `id` | BigAutoField | PK; NOT NULL |
| `actor` / `actor_id` | ForeignKey | NOT NULL; FK → accounts.User; PROTECT |
| `action` / `action` | CharField | NOT NULL; max_length=40; choices=[('logout', 'logout'), ('inventory_update', 'inventory_update'), ('order_update', 'order_update'), ('order_delete', 'order_delete'), ('product_update', 'product_update'), ('payment_confirm', 'payment_confirm')] |
| `target` / `target` | CharField | NOT NULL; max_length=100 |
| `details` / `details` | JSONField | NOT NULL; default=dict() |
| `created_at` / `created_at` | DateTimeField | NOT NULL; auto_now_add |

### core.Draft — `core_draft`

| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |
|---|---|---|
| `id` / `id` | BigAutoField | PK; NOT NULL |
| `user` / `user_id` | ForeignKey | NOT NULL; FK → accounts.User; CASCADE |
| `form_key` / `form_key` | SlugField | NOT NULL; max_length=80 |
| `payload` / `payload` | JSONField | NOT NULL; default=dict() |
| `updated_at` / `updated_at` | DateTimeField | NOT NULL; auto_now |

Constraints: `one_draft_per_user_form`.

