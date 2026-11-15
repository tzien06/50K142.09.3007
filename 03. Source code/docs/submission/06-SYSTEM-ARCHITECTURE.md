# 06. Kiến trúc hệ thống và luồng dữ liệu

## Django MVT monolith

```mermaid
flowchart TD
    B[Trình duyệt: Templates CSS JS] -->|Session và CSRF, HTML form hoặc fetch| U[config urls và app urls]
    U --> A[View: Auth Role Method Validation]
    A --> F[Forms: input và widgets]
    A --> R[Selectors: safe read projections]
    A --> S[Services: business và transactions]
    A --> Q[Orders quoting]
    Q --> P[Orders prices Decimal]
    S --> P
    R --> O[Django ORM Models]
    S --> O
    Q --> O
    O --> D[(SQLite)]
    A --> T[Context Templates hoặc JSON]
    T --> B
    A --> E[Reports exporter]
    E --> X[XLSX download]
```

FE sở hữu presentation/UX; views là HTTP/API boundary; services sở hữu quy tắc/ghi; selectors chỉ đọc; Models/ORM/migrations là persistence. Không có lớp API server độc lập, repository abstraction, event bus hoặc SPA. Các endpoint JSON phụ trợ dùng cùng session và business logic với HTML.

## Luồng tạo đơn và báo cáo

```mermaid
sequenceDiagram
    participant UI as Browser
    participant V as Orders View
    participant S as Orders Services
    participant DB as SQLite
    UI->>V: Tìm khách và quote cart
    V-->>UI: Safe customer/items/total (không cost/phone)
    UI->>V: Xác nhận (customer, cart, UUID)
    V->>S: create_order
    S->>DB: BEGIN IMMEDIATE (SQLite outermost)
    S->>DB: Kiểm UUID, nhóm, giá, tồn
    S->>DB: Order + Items + Stock + History + Draft cleanup
    S->>DB: COMMIT hoặc toàn bộ ROLLBACK
    V-->>UI: Redirect chi tiết + success
    UI->>V: Xác nhận thanh toán thủ công
    V->>S: pay_order
    S->>DB: Status, paid actor/time, AuditLog; không trừ tồn
    UI->>V: Mở báo cáo (Chủ)
    V->>DB: Đọc completed OrderItem snapshot
    V-->>UI: Doanh thu, chi phí, lợi nhuận hoặc Excel
```

Transaction IMMEDIATE dành writer trên SQLite từ đầu, tránh read-to-write upgrade contention. Nested atomic vẫn savepoint. Không có row lock thực từ select_for_update trên SQLite; compare-update guard và transaction/retry là lớp bảo vệ hiện tại. Một database SQLite không phải kiến trúc nhiều writer tải lớn.

## Nháp và trạng thái frontend

Generic form dùng nt-draft:user:key; order/picker dùng nt-order:user:key. Local storage ghi sớm, server debounce350ms; flush trước điều hướng; online retry; retire khi hủy/thành công. Draft HTTP → policy → read/write helpers, policy độc lập menu. Read lọc allowlist theo role mới nhất.

Không thể đồng bộ khi offline; local có thể mới hơn server. Chưa có hòa giải cùng form trên nhiều thiết bị. Password không nằm trong nháp; thêm khách không lưu SĐT vào nháp. Không đưa giá client thành nguồn tính giá server.

## Deployment boundary

PythonAnywhere WSGI hoặc reverse proxy/Gunicorn trên Linux → Django middleware/WhiteNoise → ORM → SQLite trên disk bền vững. Cấu hình hosting thực tế chưa được truy cập trong 10D. Static có thể do PythonAnywhere mapping phục vụ trực tiếp, không qua Django; phải trỏ đúng STATIC_ROOT. Backup/scheduler là vận hành, không tự chạy hay cài lịch từ source code.

Các lazy imports allocator lịch sử vẫn giữ nguyên callable/namespace để bảo vệ models/migrations; không có nhu cầu di chuyển Models giữa app. [10C](../architecture/refactor-10c-report.md) và [contracts](../architecture/module-contracts.md) ghi ranh giới/compatibility imports.
