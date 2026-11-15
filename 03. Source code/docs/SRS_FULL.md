# SRS đầy đủ: Hệ thống quản lý bán hàng NT Dried Seafood (nhóm 50K142.09.3007)

> Trích văn bản từ 50K142_09_3007.docx. Hình ảnh, sơ đồ không có trong file này; các phần "Hình N" chỉ còn tên hình.

# CHƯƠNG 1: TỔNG QUAN VỀ HỆ THỐNG

## Mục đích

Tài liệu này mô tả chi tiết các yêu cầu chức năng, phi chức năng, phạm vi và quy trình nghiệp vụ cho dự án phát triển “Hệ thống quản lý bán hàng hải sản khô”.

Tài liệu được xây dựng nhằm phục vụ cho:

- Giảng viên hướng dẫn môn học: Dùng để đánh giá tính khả thi, sự phù hợp của thiết kế hệ thống so với nghiệp vụ thực tế.

- Nhóm sinh viên: Làm căn cứ kỹ thuật chính xác để lập trình, thiết kế cơ sở dữ liệu và xây dựng giao diện người dùng (UI/UX).

- Chủ cửa hàng: Dùng để xác nhận hệ thống phản ánh đúng và giải quyết các bài toán nghiệp vụ kinh doanh thực tế.

## Mục tiêu kinh doanh

Hoạt động buôn bán hải sản khô (sỉ và lẻ) tại cửa hàng hiện vẫn phụ thuộc hoàn toàn vào cách làm thủ công. Việc nhận đơn từ khách quen được xử lý qua Zalo, ghi chép sổ tay hoặc lập file theo dõi đơn giản. Mỗi tuần, chủ cửa hàng phải tự tay vào kho đếm từng thùng hàng để nắm số lượng tồn. Mô hình vận hành này tạm thời đáp ứng được ở quy mô nhỏ, nhưng bắt đầu bộc lộ nhiều điểm nghẽn khi lượng khách tăng lên. 

Một trong những khó khăn lớn của cửa hàng nằm ở quản lý giá và theo dõi hiệu quả kinh doanh. Hải sản khô có đặc thù giá nhập thay đổi liên tục theo mùa vụ và giá nhiên liệu. Trong khi đó, chính sách giá bán lại phân hóa thành nhiều hạn mức (giá khách lẻ mới, giá khách quen, giá bán sỉ chia theo mốc số lượng). Việc nhẩm tính tiền và cộng lợi nhuận thủ công cho từng hóa đơn vừa tốn thời gian lại vừa dễ nhầm lẫn. Do việc tính toán qua quá nhiều sổ sách quá phức tạp, chủ cửa hàng gần như đành bỏ qua bước theo dõi lợi nhuận chi tiết, dẫn tới việc khó xác định đâu là nhóm khách hàng hay dòng sản phẩm mang lại nguồn thu chủ lực để tập trung đẩy mạnh. 

Bên cạnh đó, khâu kiểm kho gián đoạn khiến cửa hàng mất thời gian xác nhận số lượng mỗi khi khách đặt gấp. Việc lưu lịch sử giao dịch và Zalo đối tác riêng lẻ cũng tiềm ẩn rủi ro thất lạc thông tin. 

Nhằm giải quyết triệt để các hạn chế trên, dự án “Hệ thống quản lý bán hàng hải sản khô” được triển khai với mục tiêu số hóa toàn bộ quy trình bán hàng. Hệ thống hướng tới việc tối ưu hóa giao diện cho điện thoại để nhân viên thao tác nhanh tại quầy, đồng thời cung cấp bảng quản trị trên máy tính giúp chủ cửa hàng theo dõi doanh thu và lợi nhuận tổng thể. Phần mềm sẽ tự động tính chính xác biên lợi nhuận theo từng phân đoạn khách hàng, cập nhật biến động kho tức thời khi phát sinh đơn hàng và gửi thông báo khi lượng hàng trong kho chạm mức tối thiểu. 

## Phạm vi

*Organization Scope:* Hệ thống được triển khai áp dụng cho quy trình bán hàng của Cửa hàng hải sản khô. 

*User Scope:*

- Phân quyền truy cập cho 3 nhóm người dùng trực tiếp và 1 đơn vị tích hợp bên ngoài: 

- Chủ cửa hàng (Admin): Quản lý toàn bộ danh mục sản phẩm, cấu hình bảng giá bán/giá nhập, xem báo cáo doanh thu - lợi nhuận chi tiết, quản lý phân quyền tài khoản và thông tin khách hàng. 

- Nhân viên bán hàng: Tra cứu tồn kho tức thì, khởi tạo và xử lý đơn hàng sỉ/lẻ, cập nhật thông tin khách hàng (bị giới hạn không xem giá nhập kho, không xem báo cáo lợi nhuận tổng và bị ẩn số điện thoại giữa các khách sỉ của nhau). 

- Nhân viên kho: Tra cứu và cập nhật dữ liệu nhập kho, xuất kho, phơi sấy bảo quản thực tế. 

- Hệ thống Ngân hàng (External System): Tích hợp dịch vụ phản hồi và xác nhận trạng thái thanh toán chuyển khoản qua mã QR. 

*Functional Scope:*

-Hệ thống tập trung giải quyết 9 nhóm chức năng trọng tâm: 

- Quản lý giá: Cấu hình linh hoạt giá nhập và các hạn mức giá bán (lẻ, lẻ quen, sỉ theo khối lượng). 

- Quản lý sản phẩm: Quản lý thông tin hải sản khô, quy cách đóng gói (thùng 10kg, gói 1kg) và điều chỉnh trạng thái hàng hóa. 

- Quản lý tài khoản & phân quyền: Tạo mới, sửa, xóa và cấp quyền truy cập theo đúng vai trò nhân viên. 

- Xem báo cáo doanh thu & lợi nhuận: Trích xuất báo cáo doanh thu, chi phí, lợi nhuận gộp theo tuần/tháng/quý và phân tích hiệu quả từng nhóm khách hàng. 

- Quản lý khách hàng: Đăng ký, phân loại đối tượng khách hàng để tự động áp giá chiết khấu. 

- Xem số lượng tồn kho: Hỗ trợ nhân viên tra cứu nhanh số lượng hàng sẵn có trên thiết bị di động. 

- Quản lý đơn hàng: Tiếp nhận, tạo đơn, sửa/hủy đơn, tự động tính tiền theo nhóm khách và trừ kho tự động. 

- Quản lý tồn kho: Ghi nhận lịch sử nhập/xuất kho và tự động kích hoạt cảnh báo khi tồn kho xuống dưới ngưỡng an toàn. 

- Xác nhận thanh toán: Tự động tạo mã QR chuyển khoản và tiếp nhận thông báo xác nhận giao dịch thành công từ ngân hàng. 

*Integration Scope: *

- Cổng thanh toán / Ngân hàng: Tích hợp sinh mã VietQR động cho từng đơn hàng và nhận tín hiệu xác nhận thanh toán tự động (Webhook). 

- Thiết bị ngoại vi: Kết nối máy in hóa đơn/phiếu bán hàng tại quầy. 

*Out of Scope:*

- Tích hợp tự động với các đơn vị vận chuyển (GHN, Viettel Post, Grab...): Hệ thống không đẩy đơn trực tiếp qua API hãng xe; việc đặt giao hàng do người bán tự thực hiện bên ngoài. 

- Ứng dụng di động thuần túy (Native App trên App Store/Google Play): Phần mềm được xây dựng dưới dạng Web Responsive chạy mượt mà trên trình duyệt di động.

- Nghiệp vụ kế toán - tài chính nâng cao: Không quản lý tài sản cố định, khấu hao, tính lương nhân viên hay báo cáo thuế. 

- Website E-commerce cho khách tự đặt hàng: Phần mềm là công cụ quản trị nội bộ, không phải sàn thương mại điện tử cho người mua tự đăng ký tài khoản mua sắm trực tuyến.

# CHƯƠNG 2: MÔ TẢ TỔNG QUAN

## 2.1. Yêu cầu người dùng

### **2.1.1. Yêu cầu kinh doanh**

| **Stakeholder** | **Requirement** |
| --- | --- |
| BR-01 | Số hóa và quản lý quy trình bán hàng, tạo và quản lý đơn hàng của cửa hàng. |
| BR-02 | Quản lý tập trung thông tin sản phẩm, khách hàng và số lượng hàng tồn kho. |
| BR-03 | Hỗ trợ quản lý giá sản phẩm và thay đổi giá phù hợp với từng loại khách hàng. |
| BR-04 | Hỗ trợ theo dõi và cập nhật số lượng hàng tồn kho của cửa hàng. |
| BR-05 | Cung cấp thông tin và báo cáo doanh thu, lợi nhuận để hỗ trợ chủ cửa hàng theo dõi tình hình kinh doanh. |
| BR-06 | Kiểm soát quyền truy cập và quản lý tài khoản người dùng theo vai trò. |
| BR-07 | Hỗ trợ quản lý và phân loại khách hàng để áp dụng chính sách phù hợp. |
| BR-08 | Hỗ trợ xác nhận và quản lý trạng thái thanh toán của đơn hàng. |

### **2.1.2. Yêu cầu các bên liên quan**

| **Stakeholder** | **Requirement** |
| --- | --- |
| Chủ cửa hàng | Quản lý sản phẩm, giá bán, khách hàng, nhà cung cấp, nhân viên; theo dõi doanh thu, lợi nhuận và tồn kho. |
| Nhân viên bán hàng | Tạo và xử lý đơn hàng, tra cứu sản phẩm, giá bán, tồn kho và thông tin khách hàng. |
| Nhân viên kho | Quản lý nhập, xuất và cập nhật số lượng tồn kho. |
| Ngân hàng | Cung cấp thông tin xác nhận trạng thái thanh toán chuyển khoản để hệ thống cập nhật trạng thái thanh toán của đơn hàng. |

## Sơ đồ luồng nghiệp vụ hệ thống (business workflow)  

## Sơ đồ use case diagram

# CHƯƠNG 3: YÊU CẦU CHỨC NĂNG

## 3.1  Usecase Quản lý sản phẩm

Nhóm chức năng “Quản lý sản phẩm” (UC_01) gồm 4 use case con, dành cho: Chủ cửa hàng, Nhân viên bán hàng. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

Danh sách use case con:

| **ID** | **Tên use case** | **Actor** | **Độ ưu tiên** |
| --- | --- | --- | --- |
| UC_01.1 | Tra cứu sản phẩm | Chủ cửa hàng, Nhân viên bán hàng | Cao |
| UC_01.2 | Thêm sản phẩm | Chủ cửa hàng | Cao |
| UC_01.3 | Sửa sản phẩm | Chủ cửa hàng | Cao |
| UC_01.4 | Xóa sản phẩm | Chủ cửa hàng | Trung bình |

### **3.1.1 Business rules**

| **ID** | **Business rules** |
| --- | --- |
| BR-UC1-01 | [UC_01.1] Chỉ hiển thị thông tin sản phẩm trong phạm vi quyền truy cập của người dùng (Nhân viên bán hàng không xem được Giá nhập; chỉ Chủ cửa hàng mới được xem Giá nhập). |
| BR-UC1-02 | [UC_01.1] Tìm kiếm thực hiện theo cơ chế gần đúng (không phân biệt chữ hoa, chữ thường) dựa trên Tên sản phẩm. |
| BR-UC1-03 | [UC_01.1] Danh sách sắp xếp theo sản phẩm mới nhất và có phân trang khi có nhiều dữ liệu. |
| BR-UC1-04 | [UC_01.1] Quá trình tra cứu và xem chi tiết không làm thay đổi dữ liệu sản phẩm trên hệ thống. |
| BR-UC1-05 | [UC_01.2] Tất cả 8 trường dữ liệu (Tên sản phẩm, Đơn vị tính, Giá nhập, Giá bán lẻ, Giá bán sỉ, Giá bán lẻ cho khách hàng thân thiết, Giá bán sỉ cho khách hàng thân thiết, Số lượng đạt mức sỉ) đều bắt buộc phải nhập. |
| BR-UC1-06 | [UC_01.2] Trường Tên sản phẩm giới hạn tối đa 100 ký tự. |
| BR-UC1-07 | [UC_01.2] Tên sản phẩm có tính duy nhất trong hệ thống (không phân biệt chữ hoa, chữ thường). |
| BR-UC1-08 | [UC_01.2] Các trường Giá nhập, Giá bán lẻ, Giá bán sỉ, Giá bán lẻ cho khách hàng thân thiết, Giá bán sỉ cho khách hàng thân thiết phải là số nguyên lớn hơn 0; trường Số lượng đạt mức sỉ phải là số nguyên lớn hơn 1. |
| BR-UC1-09 | [UC_01.2] Sản phẩm khi thêm mới luôn được tự động gán trạng thái là "Đang kinh doanh". |
| BR-UC1-10 | [UC_01.2] Mã sản phẩm do hệ thống tự sinh theo quy tắc và hiển thị ở dạng chỉ đọc, không cho phép chỉnh sửa. |
| BR-UC1-11 | [UC_01.2] Trường Đơn vị tính được hệ thống tự động gán giá trị mặc định là "kg" khi mở màn hình thêm sản phẩm. |
| BR-UC1-12 | [UC_01.3] Chỉ tài khoản có vai trò Chủ cửa hàng mới có quyền thực hiện chức năng sửa sản phẩm. |
| BR-UC1-13 | [UC_01.3] Trường Tên sản phẩm và Đơn vị tính là bắt buộc; Tên sản phẩm giới hạn tối đa 100 ký tự và không được trùng với sản phẩm khác (không phân biệt chữ hoa, chữ thường). |
| BR-UC1-14 | [UC_01.3] Các trường giá khi thay đổi phải là số nguyên lớn hơn 0. |
| BR-UC1-15 | [UC_01.3] Trạng thái "Đang kinh doanh" của sản phẩm được giữ nguyên trong suốt quá trình chỉnh sửa. |
| BR-UC1-16 | [UC_01.3] Mã sản phẩm hiển thị ở dạng chỉ đọc, không được phép chỉnh sửa. |
| BR-UC1-17 | [UC_01.4] Chỉ tài khoản có vai trò Chủ cửa hàng mới có phép thực hiện thao tác xóa sản phẩm. |
| BR-UC1-18 | [UC_01.4] Hệ thống áp dụng cơ chế "Xóa mềm" (Soft Delete): Cập nhật trạng thái thành "Ngừng kinh doanh", dữ liệu sản phẩm không bị xóa cứng khỏi cơ sở dữ liệu nhằm bảo toàn lịch sử bán hàng và báo cáo doanh thu. |
| BR-UC1-19 | [UC_01.4] Không cho phép chuyển trạng thái sang "Ngừng kinh doanh" nếu sản phẩm vẫn đang tồn tại trong các đơn hàng chưa hoàn tất. |

### **3.1.2 Đặc tả usecase Tra cứu sản phẩm**

| **Use case ID** | UC_01.1 |
| --- | --- |
| **Use case name** | Tra cứu sản phẩm |
| **Description** | Là Người dùng, tôi muốn xem danh sách và tìm kiếm sản phẩm theo tên để kiểm tra thông tin, giá bán và chọn sản phẩm cần xem chi tiết, sửa hoặc xóa. |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng |
| **Priority** | Cao |
| **Triggers** | Người dùng chọn mục “Quản lý sản phẩm” từ thanh menu của hệ thống. |
| **Pre-conditions** | 1. Người dùng đã đăng nhập vào hệ thống. 2. Người dùng có quyền truy cập vào màn hình Quản lý sản phẩm. |
| **Post-conditions** | 1. Danh sách hoặc kết quả tra cứu sản phẩm được hiển thị phù hợp với phạm vi quyền hạn của tài khoản. 2. Thông tin chi tiết của sản phẩm hiển thị đầy đủ khi được yêu cầu. 3. Dữ liệu sản phẩm không bị thay đổi. |
| **Main flow** | 1. Người dùng chọn mục “Quản lý sản phẩm” từ thanh menu. 2. Hệ thống chuyển hướng đến màn hình Quản lý sản phẩm, hiển thị ô tìm kiếm, nút “Tìm kiếm”, “Thêm sản phẩm” và danh sách các sản phẩm. Tại mỗi dòng sản phẩm hiển thị Mã sản phẩm, Tên sản phẩm cùng các nút "Xem chi tiết", "Sửa", "Xóa". 3. Người dùng nhập từ khóa tìm kiếm (Tên sản phẩm) vào ô tìm kiếm. 4. Người dùng nhấn nút “Tìm kiếm”. 5. Hệ thống tìm kiếm các sản phẩm có tên khớp với từ khóa đã nhập. 6. Hệ thống hiển thị danh sách kết quả phù hợp. 7. Người dùng nhấn nút “Xem chi tiết” tại dòng sản phẩm cần xem. 8. Hệ thống hiển thị đầy đủ thông tin chi tiết của sản phẩm gồm: Mã sản phẩm, Tên sản phẩm, Đơn vị tính, Giá nhập, Giá bán lẻ, Giá bán sỉ, Giá bán lẻ cho khách hàng thân thiết, Giá bán sỉ cho khách hàng thân thiết, Số lượng đạt mức sỉ và Trạng thái kinh doanh. |
| **Alternative flows** | 3a. Người dùng nhấn nút "Xem chi tiết" ngay trong danh sách ban đầu mà không tìm kiếm: 3a.1. Người dùng nhấn nút “Xem chi tiết” tại dòng sản phẩm cần xem trong danh sách hiển thị ở Bước 2. Use case tiếp tục ở Bước 8. |
| **Exception flows** | 2a. Hệ thống không tải được danh sách sản phẩm: 2a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!”. Use case kết thúc. 5a. Không tìm thấy sản phẩm nào phù hợp: 5a.1. Hệ thống hiển thị thông báo “Không tìm thấy sản phẩm phù hợp!”. Use case quay lại Bước 3. |
| **Business rules** | BR-UC1-01, BR-UC1-02, BR-UC1-03, BR-UC1-04 (xem mục 3.1.1) |
| **Non-functional requirement** | - Danh sách hiển thị gọn, dễ xem và thao tác thuận tiện trên điện thoại. - Tốc độ tra cứu nhanh, phản hồi kết quả gần như tức thì. - Tuyệt đối ẩn trường Giá nhập đối với tài khoản không phải là Chủ cửa hàng. |

***Activity diagram – Tra cứu sản phẩm (UC_01.1)***

### **3.1.3 Đặc tả usecase Thêm sản phẩm**

| **Use case ID** | UC_01.2 |
| --- | --- |
| **Use case name** | Thêm sản phẩm |
| **Description** | Là Chủ cửa hàng, tôi muốn thêm một mặt hàng hải sản khô mới vào hệ thống với đầy đủ các mức giá và trạng thái kinh doanh mặc định để quản lý và tạo đơn hàng. |
| **Actors** | Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Nhân viên nhấn nút “Thêm sản phẩm” tại giao diện màn hình Quản lý sản phẩm. |
| **Pre-conditions** | 1. Nhân viên đã đăng nhập vào hệ thống với vai trò Chủ cửa hàng. 2. Nhân viên đang ở màn hình Quản lý sản phẩm. |
| **Post-conditions** | 1. Thông tin sản phẩm mới được lưu trữ thành công vào cơ sở dữ liệu với trạng thái mặc định là "Đang kinh doanh". 2. Hệ thống tự động làm mới trang và hiển thị sản phẩm vừa thêm vào danh sách sản phẩm. |
| **Main flow** | 1. Nhân viên nhấn nút “Thêm sản phẩm” tại màn hình Quản lý sản phẩm. 2. Hệ thống hiển thị màn hình "Thêm sản phẩm" gồm trường Mã sản phẩm (chỉ đọc), 8 trường nhập liệu: Tên sản phẩm, Đơn vị tính (mặc định là "kg"), Giá nhập, Giá bán lẻ, Giá bán sỉ, Giá bán lẻ cho khách hàng thân thiết, Giá bán sỉ cho khách hàng thân thiết, Số lượng đạt mức sỉ và các nút "Lưu", "Hủy". 3. Nhân viên nhập dữ liệu vào các trường thông tin. 4. Nhân viên nhấn nút “Lưu”. 5. Hệ thống kiểm tra tính hợp lệ của toàn bộ dữ liệu vừa nhập. 6. Hệ thống lưu thông tin sản phẩm mới vào cơ sở dữ liệu và tự động gán trạng thái mặc định là "Đang kinh doanh". 7. Hệ thống quay lại màn hình Quản lý sản phẩm, cập nhật danh sách sản phẩm và hiển thị thông báo “Thêm sản phẩm thành công!”. |
| **Alternative flows** | 4a. Nhân viên nhấn nút "Hủy": 4a.1. Hệ thống hủy thao tác thêm sản phẩm, xóa bản nháp tạm thời và điều hướng quay lại màn hình Quản lý sản phẩm. Use case kết thúc. |
| **Exception flows** | 5a. Có trường thông tin bắt buộc bị bỏ trống: 5a.1. Hệ thống hiển thị cảnh báo “Không được để trống” ngay bên dưới trường dữ liệu bị bỏ trống. Use case quay lại Bước 3. 5b. Tên sản phẩm đã tồn tại trong cơ sở dữ liệu: 5b.1. Hệ thống hiển thị cảnh báo bên dưới trường Tên sản phẩm với nội dung “Tên sản phẩm đã tồn tại”. Use case quay lại Bước 3. 5c. Nhập ký tự khác số hoặc giá trị nhỏ hơn hoặc bằng 0 vào các trường giá: 5c.1. Hệ thống hiển thị cảnh báo bên dưới trường tương ứng với nội dung “Giá trị phải là số lớn hơn 0”. Use case quay lại Bước 3. 5d. Nhập ký tự khác số hoặc giá trị nhỏ hơn hoặc bằng 1 vào trường "Số lượng đạt mức sỉ": 5d.1. Hệ thống hiển thị cảnh báo bên dưới trường tương ứng với nội dung “Số lượng đạt mức sỉ phải lớn hơn 1”. Use case quay lại Bước 3. 5e. Sự cố kết nối mạng hoặc lỗi hệ thống trong quá trình lưu: 5e.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và giữ lại dữ liệu đã nhập. Use case kết thúc. |
| **Business rules** | BR-UC1-05, BR-UC1-06, BR-UC1-07, BR-UC1-08, BR-UC1-09, BR-UC1-10, BR-UC1-11 (xem mục 3.1.1) |
| **Non-functional requirement** | - Thông tin Giá nhập là dữ liệu bảo mật kinh doanh, chỉ tài khoản Chủ cửa hàng mới được phép nhìn thấy và truy cập. - Giao diện hiển thị gọn gàng, trực quan, dễ xem và thao tác thuận tiện trên điện thoại. - Dữ liệu đang nhập được tự động lưu nháp theo thời gian thực, không bị mất khi mất mạng, mất điện hoặc sự cố thiết bị. |

***Activity diagram – Thêm sản phẩm (UC_01.2)***

### **3.1.4 Đặc tả usecase Sửa sản phẩm**

| **Use case ID** | UC_01.3 |
| --- | --- |
| **Use case name** | Sửa sản phẩm |
| **Description** | Là Chủ cửa hàng, tôi muốn chỉnh sửa thông tin của sản phẩm để quản lý dữ liệu chính xác và phù hợp với tình hình kinh doanh. |
| **Actors** | Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Nhân viên nhấn nút “Sửa” tại dòng sản phẩm cần chỉnh sửa trên màn hình Quản lý sản phẩm. |
| **Pre-conditions** | 1. Nhân viên đã đăng nhập vào hệ thống với vai trò Chủ cửa hàng. 2. Sản phẩm cần sửa đã tồn tại trong danh sách và có trạng thái là "Đang kinh doanh". |
| **Post-conditions** | 1. Thông tin sản phẩm được cập nhật thành công vào cơ sở dữ liệu. 2. Hệ thống hiển thị thông tin mới nhất của sản phẩm trên bảng danh sách. |
| **Main flow** | 1. Nhân viên nhấn nút “Sửa” tại dòng sản phẩm cần thay đổi. 2. Hệ thống hiển thị hộp thoại "Sửa sản phẩm" gồm: Mã sản phẩm (chỉ đọc), Tên sản phẩm, Đơn vị tính, các trường giá (Giá nhập, Giá bán lẻ, Giá bán sỉ, Giá bán lẻ cho khách hàng thân thiết, Giá bán sỉ cho khách hàng thân thiết) cùng nút "Lưu" và nút "Hủy". 3. Nhân viên chỉnh sửa thông tin cần thay đổi của sản phẩm. 4. Nhân viên nhấn nút “Lưu”. 5. Hệ thống kiểm tra tính hợp lệ của toàn bộ dữ liệu vừa chỉnh sửa. 6. Hệ thống lưu thông tin mới của sản phẩm vào cơ sở dữ liệu. 7. Hệ thống quay lại màn hình Quản lý sản phẩm, cập nhật danh sách sản phẩm và hiển thị thông báo “Cập nhật thông tin thành công!”. |
| **Alternative flows** | 4a. Nhân viên nhấn nút "Hủy": 4a.1. Hệ thống xóa bản nháp tạm, giữ nguyên dữ liệu ban đầu và quay về màn hình Quản lý sản phẩm. Use case kết thúc. |
| **Exception flows** | 5a. Trường Tên sản phẩm hoặc Đơn vị tính bị để trống: 5a.1. Hệ thống hiển thị cảnh báo “Không được để trống” ngay bên dưới trường tương ứng. Use case quay lại Bước 3. 5b. Tên sản phẩm thay đổi bị trùng với tên sản phẩm khác trong hệ thống: 5b.1. Hệ thống hiển thị cảnh báo bên dưới trường Tên sản phẩm với nội dung “Tên sản phẩm đã tồn tại”. Use case quay lại Bước 3. 5c. Giá mới bị nhập ký tự khác số hoặc có giá trị nhỏ hơn hoặc bằng 0: 5c.1. Hệ thống hiển thị cảnh báo bên dưới ô giá tương ứng với nội dung “Giá trị phải là số lớn hơn 0”. Use case quay lại Bước 3. 5d. Sự cố kết nối mạng hoặc lỗi hệ thống trong quá trình lưu: 5d.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và giữ lại dữ liệu đang sửa. Use case kết thúc. |
| **Business rules** | BR-UC1-12, BR-UC1-13, BR-UC1-14, BR-UC1-15, BR-UC1-16 (xem mục 3.1.1) |
| **Non-functional requirement** | - Đảm bảo tính toàn vẹn dữ liệu: Việc thay đổi tên, đơn vị tính hoặc giá không làm sai lệch hay phá hỏng liên kết dữ liệu với lịch sử các đơn hàng đã bán trước đó. - Dữ liệu đang sửa được tự động lưu nháp theo thời gian thực, phòng ngừa mất dữ liệu khi mất kết nối mạng bất ngờ. - Kiểm tra nghiêm ngặt quyền Chủ cửa hàng và bảo mật thông tin Giá nhập. - Giao diện hiển thị rõ ràng, phân biệt rõ các trường thông tin và thuận tiện thao tác trên điện thoại. |

***Activity diagram – Sửa sản phẩm (UC_01.3)***

### **3.1.5 Đặc tả usecase Xóa sản phẩm **

| **Use case ID** | UC_01.4 |
| --- | --- |
| **Use case name** | Xóa sản phẩm |
| **Description** | Cho phép Chủ cửa hàng chuyển trạng thái sản phẩm sang "Ngừng kinh doanh" (xóa mềm) và ẩn mặt hàng đó khỏi danh sách bán hàng để tránh chọn nhầm khi tạo đơn mới. |
| **Actors** | Chủ cửa hàng |
| **Priority** | Trung bình |
| **Triggers** | Nhân viên nhấn nút “Xóa” tại dòng sản phẩm tương ứng trên màn hình Quản lý sản phẩm. |
| **Pre-conditions** | 1. Nhân viên đã đăng nhập vào hệ thống với vai trò Chủ cửa hàng. 2. Sản phẩm cần xóa đang hiển thị trên danh sách và có trạng thái là "Đang kinh doanh". |
| **Post-conditions** | 1. Trạng thái của sản phẩm được cập nhật thành "Ngừng kinh doanh" trong cơ sở dữ liệu. 2. Sản phẩm bị ẩn khỏi bảng danh sách sản phẩm hiện tại và danh sách chọn hàng khi tạo đơn mới. |
| **Main flow** | 1. Nhân viên nhấn nút “Xóa” tại dòng thông tin của sản phẩm cần loại bỏ. 2. Hệ thống hiển thị hộp thoại xác nhận với nội dung: "Bạn có chắc chắn muốn xóa sản phẩm này?" cùng nút "Đồng ý" và nút "Hủy". 3. Nhân viên nhấn nút “Đồng ý”. 4. Hệ thống kiểm tra các điều kiện ràng buộc dữ liệu của sản phẩm. 5. Hệ thống cập nhật giá trị cột trạng thái của sản phẩm thành "Ngừng kinh doanh" trong cơ sở dữ liệu. 6. Hệ thống quay lại màn hình Quản lý sản phẩm, cập nhật danh sách sản phẩm và hiển thị thông báo “Xóa sản phẩm thành công!”. |
| **Alternative flows** | 3a. Nhân viên nhấn nút "Hủy" trên hộp thoại xác nhận: 3a.1. Hệ thống đóng hộp thoại xác nhận, giữ nguyên trạng thái sản phẩm và điều hướng quay lại màn hình Quản lý sản phẩm. Use case kết thúc. |
| **Exception flows** | 4a. Sản phẩm đang nằm trong đơn hàng có trạng thái “Đang xử lý”: 4a.1. Hệ thống đóng hộp thoại xác nhận và hiển thị cảnh báo “Không thể xóa sản phẩm đang nằm trong đơn hàng có trạng thái “Đang xử lý”!”. Use case kết thúc. 5a. Sự cố kết nối mạng hoặc lỗi hệ thống trong quá trình lưu: 5a.1. Hệ thống đóng hộp thoại xác nhận và hiển thị thông báo “Có lỗi xảy ra!”. Use case kết thúc. |
| **Business rules** | BR-UC1-17, BR-UC1-18, BR-UC1-19 (xem mục 3.1.1) |
| **Non-functional requirement** | - Giao diện hiển thị gọn gàng, nút bấm và hộp thoại xác nhận dễ thao tác trên điện thoại. - Đảm bảo thao tác ẩn sản phẩm không làm gián đoạn hay sai lệch các báo cáo doanh thu, lợi nhuận và thống kê bán hàng của cửa hàng. |

***Activity diagram – Xóa sản phẩm (UC_01.4)***

## 3.2 Usecase Quản lý tài khoản và phân quyền 

Use case “Quản lý tài khoản và phân quyền” (UC_02) dành cho: Chủ cửa hàng. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

### **3.2.1 Business rules**

| **ID** | **Business rules** |
| --- | --- |
| BR-UC2-01 | Các trường “Tên đăng nhập”, “Mật khẩu” ,  “Tên nhân viên” không được để trống, “ Vai trò” bắt buộc phải chọn |
| BR-UC2-02 | Tên đăng nhập là số điện thoại, và không được trùng với tên đã có |
| BR-UC2-03 | Tài khoản bị xóa không đăng nhập được; dữ liệu đơn hàng và lịch sử của tài khoản đó được giữ nguyên |

### **3.2.2 Đặc tả usecase Quản lý tài khoản và phân quyền**

| **Use case ID** | UC_02 |
| --- | --- |
| **Use case name** | Quản lý tài khoản và phân quyền |
| **Description** | Là Chủ cửa hàng, tôi muốn cấp tài khoản sử dụng cho nhân viên và phân quyền trong hệ thống, để bảo mật giá nhập và thông tin khách sỉ, đồng thời mỗi nhân viên chỉ dùng được chức năng và xem thông tin theo đúng vai trò được gán. |
| **Actors** | Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Chủ cửa hàng chọn chức năng “Quản lý tài khoản và phân quyền” |
| **Pre-conditions** | Chủ cửa hàng đăng nhập thành công vào hệ thống. |
| **Post-conditions** | Tài khoản của nhân viên và vai trò được gán được lưu vào hệ thống; nhân viên đăng nhập chỉ sử dụng được chức năng và xem thông tin theo đúng vai trò được gán. Tài khoản đã xóa không đăng nhập được. Nếu Chủ cửa hàng hủy hoặc lưu không thành công thì không có tài khoản nào được tạo. |
| **Main flow** | 1. Tại màn hình chính, Chủ cửa hàng chọn “Quản lý tài khoản và phân quyền” 2. Hệ thống hiển thị danh sách tài khoản hiện có và các nút “Thêm tài khoản”, “Xóa tài khoản” 3. Chủ cửa hàng bấm nút “Thêm tài khoản” 4. Hệ thống hiển thị form Thêm tài khoản gồm các trường “Tên đăng nhập”, “Mật khẩu”, “ Tên nhân viên”, “Vai trò” và các nút “Lưu”, “Hủy” 5. Chủ cửa hàng nhập “Tên đăng nhập”, “Mật khẩu”, “Tên nhân viên” và chọn “Vai trò” (Nhân viên bán hàng, Nhân viên kho) 6. Chủ cửa hàng bấm nút “Lưu” 7. Hệ thống kiểm tra thông tin nhập 8. Hệ thống lưu tài khoản và vai trò được gán 9. Hệ thống quay lại màn hình Quản lý tài khoản và phân quyền, cập nhật danh sách tài khoản và hiển thị thông báo “Cập nhật thành công!” |
| **Alternative flows** | 3a. Chủ cửa hàng chọn tài khoản muốn xóa 3a.1. Chủ của hàng bấm nút “Xóa tài khoản” 3a.2. Hệ thống hiển thị hộp thoại xác nhận “Bạn có chắc muốn xóa tài khoản này?” 3a.3. Chủ cửa hàng bấm nút “Xác nhận” Use case tiếp tục bước 9 3a.2a. Chủ cửa hàng bấm nút “Hủy”. Hệ thống đóng hộp thoại, không xóa tài khoản và giữ nguyên danh sách .Use case kết thúc 6a. Chủ cửa hàng bấm nút “Hủy”. Hệ thống không lưu thông tin, đóng form. Use case kết thúc |
| **Exception flows** | 7a. Chủ cửa hàng bỏ trống “Tên đăng nhập”, “Mật khẩu” “ Tên nhân viên” hoặc chưa chọn “Vai trò”, 7a.1. Hệ thống hiển thị thông báo “Không được để trống” ngay dưới trường bị bỏ trống Use case quay lại bước 5 7b. Tên đăng nhập đã tồn tại 7b.1. Hệ thống hiển thị thông báo “Tên đăng nhập đã tồn tại” ngay dưới trường “Tên đăng nhập” Use case quay lại bước 5 8a. Lưu không thành công hoặc mất kết nối 8a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra” Use case quay lại bước 5 |
| **Business rules** | BR-UC2-01, BR-UC2-02, BR-UC2-03 (xem mục 3.2.1) |
| **Non-functional requirement** | Giao diện đơn giản, thao tác nhập đơn nhanh và dùng được trên điện thoại |

***Activity diagram – Quản lý tài khoản và phân quyền (UC_02)***

## 3.3  Usecase Xem báo cáo doanh thu/ lợi nhuận

Use case “Xem báo cáo doanh thu / lợi nhuận” (UC_03) dành cho: Chủ cửa hàng. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

### **3.3.1 Business rules**

| **ID** | **Business rules** |
| --- | --- |
| BR-UC3-01 | Chức năng này chỉ dành riêng cho Chủ cửa hàng. Nhân viên bán hàng và nhân viên kho tuyệt đối không được truy cập. |
| BR-UC3-02 | Quy tắc thời gian báo cáo: Doanh thu/lợi nhuận tính theo Tuần, Tháng, Quý (không khuyến khích đánh giá theo ngày). |
| BR-UC3-03 | Lợi nhuận được tính dựa trên giá vốn (giá nhập) lưu tại thời điểm chốt đơn hàng, bảo đảm tính chính xác khi giá hải sản nhập vào biến động nhiều lần trong tháng. |
| BR-UC3-04 | Bảo mật thông tin: Mọi số liệu chi phí giá nhập và lợi nhuận ròng phải được bảo mật tuyệt đối. |

### **3.3.2 Đặc tả usecase Xem báo cáo doanh thu/ lợi nhuận**

| **Use case ID** | UC_03 |
| --- | --- |
| **Use case name** | Xem báo cáo doanh thu / lợi nhuận |
| **Description** | Là Chủ cửa hàng, muốn xem báo cáo tổng hợp doanh thu và lợi nhuận phân loại theo khoảng thời gian (tuần/tháng/quý) và theo từng nhóm khách hàng (sỉ, lẻ, lẻ thân thiết, sỉ thân thiết) để đánh giá hiệu quả kinh doanh và đề ra chiến lược phù hợp. |
| **Actors** | Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Chủ cửa hàng chọn mục "Báo cáo doanh thu" trên menu hệ thống. |
| **Pre-conditions** | Chủ cửa hàng đã đăng nhập vào hệ thống với quyền Chủ cửa hàng. |
| **Post-conditions** | Hệ thống xuất và hiển thị bảng dữ liệu thống kê doanh thu, giá nhập, và lợi nhuận ròng chính xác theo điều kiện lọc. |
| **Main flow** | 1. Chủ cửa hàng nhấn chọn mục "Báo cáo doanh thu" trên thanh menu. 2. Hệ thống hiển thị màn hình Báo cáo Doanh thu với bộ lọc điều kiện. 3. Chủ cửa hàng chọn khoảng thời gian cần xem (theo tuần, theo tháng, theo quý). 4. Chủ cửa hàng chọn sản phẩm cần xem (Tất cả / cá đét / cá bò / …) 5. Chủ cửa hàng chọn Nhóm khách hàng cần xem (Tất cả / Khách lẻ/ Khách lẻ thân thiết / Khách sỉ / Khách sỉ thân thiết). 6. Chủ cửa hàng nhấn nút "Xem báo cáo". 7. Hệ thống lọc điều kiện tìm kiếm. 8. Hệ thống thực hiện truy vấn CSDL, tự động tính toán doanh thu, chi phí, lợi nhuận. 9. Hệ thống hiển thị báo cáo dưới dạng Bảng chi tiết lợi nhuận theo từng phân đoạn nhóm khách hàng / mặt hàng |
| **Alternative flows** | 6.a. Nhấn nút hủy 6.a.1. Hệ thống xóa dữ liệu đã chọn 6.a.2. Hệ thống hiển thị thông báo “Hủy thành công” 9.a. Chủ cửa hàng có nhu cầu lưu báo cáo: 9.a.1. Chủ cửa hàng nhấn nút “Xuất file Excel” 9.a.2. Hệ thống đóng gói dữ liệu thành file Excel và xuất dữ liệu 9.a.3. Hệ thống thông báo “Xuất file thành công” |
| **Exception flows** | 8a. Không có dữ liệu giao dịch trong khoảng thời gian chọn: 8a.1. Hệ thống hiển thị thông báo "Không có dữ liệu giao dịch trong khoảng thời gian này". |
| **Business rules** | BR-UC3-01, BR-UC3-02, BR-UC3-03, BR-UC3-04 (xem mục 3.3.1) |
| **Non-functional requirement** | Dễ dùng: giao diện đơn giản, dễ nhìn, cách dùng tiện lợi, để người không rành công nghệ vẫn hiểu và dùng được In ấn: bản tổng hợp theo tháng hoặc quý có thể in ra |

***Activity diagram – Xem báo cáo doanh thu / lợi nhuận (UC_03)***

## 3.4  Usecase Quản lý khách hàng

Nhóm chức năng “Quản lý khách hàng” (UC_04) gồm 4 use case con, dành cho: Chủ cửa hàng, Nhân viên bán hàng. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

Danh sách use case con:

| **ID** | **Tên use case** | **Actor** | **Độ ưu tiên** |
| --- | --- | --- | --- |
| UC_04.1 | Tra cứu khách hàng | Chủ cửa hàng, Nhân viên bán hàng | Cao |
| UC_04.2 | Thêm mới khách hàng | Chủ cửa hàng, Nhân viên bán hàng | Cao |
| UC_04.3 | Sửa thông tin khách hàng | Chủ cửa hàng, Nhân viên bán hàng | Trung bình |
| UC_04.4 | Thay đổi phân loại khách hàng | Chủ cửa hàng | Cao |

### **3.4.1 Business rules **

| **ID** | **Business rules** |
| --- | --- |
| BR-UC4-01 | [UC_04.1] Phân quyền hiển thị: Chủ cửa hàng xem tên, số điện thoại, địa chỉ, ghi chú, nhóm khách hàng, tổng số đơn và tổng doanh thu; Nhân viên bán hàng chỉ xem tên, ghi chú và nhóm khách hàng, không xem số điện thoại, tổng số đơn và tổng doanh thu. |
| BR-UC4-02 | [UC_04.1] Nhân viên bán hàng chỉ tìm kiếm theo tên; Chủ cửa hàng tìm theo tên hoặc số điện thoại. |
| BR-UC4-03 | [UC_04.1] Khi không nhập từ khóa và không chọn điều kiện lọc, hệ thống hiển thị toàn bộ danh sách khách hàng |
| BR-UC4-04 | [UC_04.1] Danh sách sắp xếp theo tên khách hàng và phân trang khi có nhiều khách hàng. |
| BR-UC4-05 | [UC_04.1] Tra cứu không làm thay đổi dữ liệu khách hàng. |
| BR-UC4-06 | [UC_04.1] Điều kiện lọc nhóm khách hàng gồm 4 nhóm khách hàng: Khách lẻ, Khách lẻ thân thiết, Khách sỉ, Khách sỉ thân thiết. |
| BR-UC4-07 | [UC_04.1] Nút “Thay đổi phân loại” chỉ hiển thị với Chủ cửa hàng. |
| BR-UC4-08 | [UC_04.2, UC_04.3] Tên khách hàng và Số điện thoại là 2 trường bắt buộc. |
| BR-UC4-09 | [UC_04.2] Số điện thoại có tính duy nhất để định danh từng khách hàng. |
| BR-UC4-10 | [UC_04.2] Khách hàng mới tạo mặc định sẽ thuộc nhóm "Khách lẻ". Trường Nhóm khách hàng ở chế độ chỉ đọc; việc phân loại do Chủ cửa hàng thực hiện tại UC_04.4. |
| BR-UC4-11 | [UC_04.2] Khi báo trùng số điện thoại, hệ thống không được tiết lộ thông tin (tên, nhóm) của khách hàng đang sở hữu số đó cho người dùng. |
| BR-UC4-12 | [UC_04.3] Nhân viên bán hàng không được phép tự ý thay đổi Nhóm khách hàng tại chức năng này (việc phân loại nhóm khách do Chủ cửa hàng đảm nhận ở UC_04.4). |
| BR-UC4-13 | [UC_04.3] Số điện thoại có tính duy nhất (Unique); khi kiểm tra trùng, hệ thống loại trừ chính khách hàng đang được sửa. |
| BR-UC4-14 | [UC_04.3] Nhân viên bán hàng không được xem đầy đủ và không được sửa số điện thoại của khách hàng; chỉ Chủ cửa hàng được thực hiện. |
| BR-UC4-15 | [UC_04.3] Việc kiểm tra quyền (bước 3) được thực hiện mỗi lần mở màn hình sửa, không lưu lại quyền của lần trước. |
| BR-UC4-16 | [UC_04.4] Chỉ duy nhất Chủ cửa hàng có quyền thay đổi phân loại khách hàng. |
| BR-UC4-17 | [UC_04.4] Áp dụng mức ưu đãi giá theo phân loại. |
| BR-UC4-18 | [UC_04.4] Việc thay đổi phân loại chỉ áp dụng cho các đơn hàng tạo sau thời điểm cập nhật, không làm đổi giá các đơn hàng cũ. |

### **3.4.2 Đặc tả usecase Tra cứu khách hàng**

| **Use case ID** | UC_04.1 |
| --- | --- |
| **Use case name** | Tra cứu khách hàng |
| **Description** | Là Chủ cửa hàng hoặc Nhân viên bán hàng, tôi muốn tìm kiếm, lọc và xem thông tin khách hàng theo quyền được cấp để nắm nhóm khách hàng và các thông tin cần thiết khi bán hàng |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng |
| **Priority** | Cao |
| **Triggers** | Người dùng chọn chức năng “Quản lý khách hàng” trên menu chính của hệ thống |
| **Pre-conditions** | Người dùng đã đăng nhập vào hệ thống thành công Người dùng được phân quyền xem thông tin khách hàng |
| **Post-conditions** | Danh sách khách hàng phù hợp với điều kiện tìm kiếm được hiển thị theo đúng quyền của người dùng Thông tin chi tiết của khách hàng được chọn được hiển thị theo đúng quyền của người dùng Dữ liệu khách hàng không bị thay đổi |
| **Main flow** | 1. Người dùng chọn chức năng “Quản lý khách hàng” 2. Hệ thống hiển thị danh sách khách hàng theo quyền của người dùng 3. Người dùng nhập từ khóa (tên hoặc số điện thoại) hoặc chọn điều kiện lọc (nhóm khách hàng) 4. Người dùng nhấn nút “Tìm kiếm” 5. Hệ thống tìm các khách hàng phù hợp với từ khóa và điều kiện lọc đã chọn 6. Hệ thống hiển thị danh sách khách hàng tìm được 7. Người dùng nhấn nút “Xem chi tiết” của một khách hàng. 8. Hệ thống hiển thị màn hình chi tiết khách hàng theo quyền của người dùng, kèm nút “Sửa” (UC_04.3) và nút “Thay đổi phân loại” (UC_04.4, chỉ hiển thị với Chủ cửa hàng) |
| **Alternative flows** | 3a. Người dùng không tìm kiếm mà chọn khách hàng ngay trong danh sách ban đầu 3a.1. Người dùng nhấn “Xem chi tiết” một khách hàng trong danh sách hiển thị ở bước 2 Use case tiếp tục ở bước 8 |
| **Exception flows** | 2a. Hệ thống không tải được dữ liệu khách hàng 2a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 5a. Hệ thống không tìm kiếm được dữ liệu: 5a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!”. Use case quay lại bước 3. 5b. Không có khách hàng nào phù hợp với điều kiện tìm kiếm: 5b.1. Hệ thống hiển thị thông báo “Không tìm thấy khách hàng phù hợp!” và danh sách trống. Use case quay lại bước 3. |
| **Business rules** | BR-UC4-01, BR-UC4-02, BR-UC4-03, BR-UC4-04, BR-UC4-05, BR-UC4-06, BR-UC4-07 (xem mục 3.4.1) |
| **Non-functional requirement** | - Tra cứu nhanh, phản hồi gần như tức thì, không chậm đi khi số khách hàng tăng. - Danh sách hiển thị gọn, dễ xem trên điện thoại. - Số điện thoại, tổng số đơn, tổng doanh thu được ẩn ở phía máy chủ đối với nhân viên bán hàng. |

***Activity diagram – Tra cứu khách hàng (UC_04.1)***

### **3.4.3 Đặc tả usecase Thêm mới khách hàng**

| **Use case ID** | UC_04.2 |
| --- | --- |
| **Use case name** | Thêm mới khách hàng |
| **Description** | Cho phép người dùng tạo hồ sơ khách hàng mới để lưu trữ thông tin, phục vụ cho việc tạo đơn hàng và áp dụng chính sách giá. |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng |
| **Priority** | Cao |
| **Triggers** | Người dùng nhấn nút "+ Thêm khách hàng" tại màn hình Danh sách khách hàng. |
| **Pre-conditions** | Người dùng đã đăng nhập vào hệ thống. Người dùng đang ở màn hình Quản lý khách hàng (UC_04.1). |
| **Post-conditions** | Thông tin khách hàng mới được lưu trữ thành công vào CSDL Khách hàng. |
| **Main flow** | 1. Người dùng nhấn nút "+ Thêm khách hàng". 2. Hệ thống hiển thị màn hình “Thêm khách hàng” gồm 5 trường: Tên khách hàng, Số điện thoại, Địa chỉ, Ghi chú, Nhóm khách hàng (mặc định “Khách lẻ”, chỉ đọc) và các nút “Lưu”, “Hủy” 3. Người dùng nhập đầy đủ thông tin bắt buộc và nhấn "Lưu". 4. Hệ thống kiểm tra tính hợp lệ của dữ liệu đầu vào. 5. Hệ thống lưu thông tin khách hàng mới vào CSDL Khách hàng. 6. Hệ thống hiển thị thông báo "Thêm khách hàng thành công" 7. Hệ thống làm mới và hiển thị bảng danh sách khách hàng ứng với quyền của người dùng(UC_04.1). |
| **Alternative flows** | 3a. Người dùng nhấn nút "Hủy": 3a.1. Hệ thống đóng màn hình thêm, hủy mọi dữ liệu vừa nhập và quay lại màn hình quản lý khách hàng. |
| **Exception flows** | 4a. Bỏ trống thông tin bắt buộc: 4a.1. Hệ thống hiển thị cảnh báo đỏ "Không được để trống" tại trường Tên khách hàng và Số điện thoại. Use case quay lại bước 3 4b. Số điện thoại không hợp lệ hoặc đã tồn tại: 4b.1. Hệ thống hiển thị thông báo lỗi "Số điện thoại phải đủ 10 chữ số và chưa từng tồn tại trên hệ thống". Use case quay lại bước 3 |
| **Business rules** | BR-UC4-08, BR-UC4-09, BR-UC4-10, BR-UC4-11 (xem mục 3.4.1) |
| **Non-functional requirement** | - Biểu mẫu dùng được trên điện thoại, giao diện đơn giản, dễ dùng. - Kiểm tra trùng số điện thoại trả kết quả ngay khi nhấn “Lưu”. - Dữ liệu đang nhập được tự lưu nháp. - Lưu không thành công thì giữ nguyên dữ liệu. - Dữ liệu nhập tuân theo ràng buộc độ dài của CSDL. |

***Activity diagram – Thêm mới khách hàng (UC_04.2)***

### **3.4.4 Đặc tả usecase Sửa thông tin khách hàng**

| **Use case ID** | UC_04.3 |
| --- | --- |
| **Use case name** | Sửa thông tin khách hàng |
| **Description** | Cho phép người dùng chỉnh sửa các thông tin cơ bản của khách hàng (Tên, SĐT, Địa chỉ, Ghi chú) khi có sự thay đổi. Quyền thay đổi SDT phụ thuộc vào vai trò của người dùng. |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng |
| **Priority** | Trung bình |
| **Triggers** | Người dùng nhấn nút “Sửa” khi có nhu cầu sửa thông tin khách hàng tại màn hình chi tiết khách |
| **Pre-conditions** | 1. Người dùng đã đăng nhập vào hệ thống. 2. Người dùng đang ở màn hình Chi tiết khách hàng. 3. Khách hàng cần sửa đã tồn tại trong CSDL. |
| **Post-conditions** | Thông tin khách hàng được cập nhật thay đổi thành công vào CSDL.SDT chỉ được thay đổi khi người thực hiện là Chủ cửa hàng. |
| **Main flow** | 1. Người dùng tìm và chọn khách hàng cần sửa (thực hiện use case UC_04.1 Tra cứu khách hàng) để mở màn hình Chi tiết khách hàng. 2. Người dùng nhấn nút “Sửa” 3. Hệ thống kiểm tra quyền truy cập của người dùng. 4. Người dùng thực hiện chỉnh sửa các thông tin cần thiết và nhấn "Lưu". 5. Hệ thống kiểm tra tính hợp lệ của thông tin mới ứng với quyền của người dùng. 6. Hệ thống lưu các thay đổi vào CSDL Khách hàng. 7. Hệ thống hiển thị thông báo "Cập nhật thông tin khách hàng thành công". 8. Hệ thống hiển thị màn hình chi tiết thông tin khách hàng sau khi sửa. |
| **Alternative flows** | 3a.1. Nếu là chủ cửa hàng: hệ thống hiển thị màn hình “Sửa thông tin khách hàng” kèm toàn bộ dữ liệu hiện tại, trường SDT hiển thị đầy đủ và cho phép sửa. Use case  tiếp tục bước 4 3a.2. Nếu là Nhân viên: hệ thống hiển thị màn hình “Sửa thông tin khách hàng”, trường SDT bị ẩn toàn bộ () và bị khóa. Use case tiếp tục bước 4 4a. Người dùng nhấn nút "Hủy": 4a.1. Hệ thống đóng màn hình, hủy các thay đổi và giữ nguyên thông tin khách hàng. 4a.2. Hệ thống quay lại màn hình Chi tiết khách hàng. |
| **Exception flows** | 5a. Bỏ trống thông tin bắt buộc: 5a.1. Hệ thống hiển thị cảnh báo đỏ "Không được để trống" tại trường Tên khách hàng hoặc Số điện thoại (đối với chủ cửa hàng). Use case quay lại bước 4 5b. Số điện thoại không hợp lệ hoặc đã tồn tại (đối với chủ cửa hàng): 5b.1. Hệ thống hiển thị thông báo lỗi "Số điện thoại phải đủ 10 chữ số và chưa từng tồn tại trên hệ thống": Use case quay lại bước 4 |
| **Business rules** | BR-UC4-08, BR-UC4-12, BR-UC4-13, BR-UC4-14, BR-UC4-15 (xem mục 3.4.1) |
| **Non-functional requirement** | - Biểu mẫu dùng được trên điện thoại, giao diện đơn giản, dễ dùng. - Kiểm tra trùng số điện thoại trả kết quả ngay khi nhấn “Lưu”. - Dữ liệu đang sửa được tự lưu nháp. - Lưu không thành công thì giữ nguyên dữ liệu. - Dữ liệu nhập tuân theo ràng buộc độ dài của CSDL. |

***Activity diagram – Sửa thông tin khách hàng (UC_04.3)***

### **3.4.5 Đặc tả usecase Thay đổi phân loại khách hàng**

| **Use case ID** | UC_04.4 |
| --- | --- |
| **Use case name** | Thay đổi phân loại khách hàng |
| **Description** | Cho phép Chủ cửa hàng thay đổi phân loại nhóm (Khách lẻ, Khách lẻ thân thiết, Khách sỉ thân thiết, Khách sỉ) để hệ thống tự động áp dụng chính sách giá ưu đãi tương ứng khi tạo đơn. |
| **Actors** | Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Chủ cửa hàng nhấn nút “Phân loại khách hàng” khi có nhu cầu thay đổi phân loại khách hàng tại màn hình chi tiết khách hàng. |
| **Pre-conditions** | Chủ cửa hàng đã đăng nhập và đang ở màn hình chi tiết khách hàng. Khách hàng cần phân loại đã tồn tại trong CSDL |
| **Post-conditions** | Nhóm khách hàng được cập nhật thành công. Các đơn hàng khởi tạo sau thời điểm này sẽ áp dụng bảng giá của nhóm mới. |
| **Main flow** | 1. Chủ cửa hàng tìm và chọn khách hàng cần thay đổi phân loại(thực hiện use case UC_04.1 Tra cứu khách hàng) 2. Chủ cửa hàng nhấn nút “Thay đổi phân loại” 3. Hệ thống hiển thị hộp thoại gồm Phân loại cũ, Lịch sử mua hàng (Tổng số đơn, Tổng doanh số) và danh sách phân loại: Khách lẻ, Khách lẻ thân thiết, Khách sỉ, Khách sỉ thân thiết. 4. Chủ cửa hàng chọn phân loại mới cho khách hàng (ví dụ: chuyển sang Khách lẻ thân thiết hoặc Khách sỉ). 5. Chủ cửa hàng nhấn nút "Xác nhận". 6. Hệ thống lưu nhóm khách hàng mới vào CSDL Khách hàng. 7. Hệ thống hiển thị thông báo “Thay đổi phân loại khách hàng thành công". 8. Hệ thống hiển thị màn hình chi tiết khách hàng với nhóm mới |
| **Alternative flows** | 4a. Hệ thống kiểm tra chủ cửa hàng chọn lại nhóm trùng với nhóm hiện tại: 4a.1. Hệ thống vô hiệu hóa nút “Xác nhận” Use case quay lại bước 4 5a. Chủ cửa hàng chọn “Hủy”: 5a.1. Hệ thống đóng hộp thoại và giữ nguyên nhóm khách hàng cũ. |
| **Exception flows** | 6a. Lỗi hệ thống khi lưu dữ liệu: 6a.1. Hệ thống hiển thị thông báo “Thay đổi phân loại thất bại!”, giữ nguyên nhóm cũ của khách hàng và kết thúc. |
| **Business rules** | BR-UC4-16, BR-UC4-17, BR-UC4-18 (xem mục 3.4.1) |
| **Non-functional requirement** | - Thao tác chọn phân loại dễ dùng trên điện thoại. - Lưu không thành công thì giữ nguyên phân loại cũ. |

***Activity diagram – Thay đổi phân loại khách hàng (UC_04.4)***

## 3.5  Usecase Xem số lượng tồn kho

Use case “Xem số lượng tồn kho” (UC_05) dành cho: Chủ cửa hàng, Nhân viên bán hàng. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

### **3.5.1 Business rules **

| **ID** | **Business rules** |
| --- | --- |
| BR-UC5-01 | Số lượng tồn hiển thị theo kg (1 thùng tính bằng 10 kg) |
| BR-UC5-02 | Chức năng tra cứu chỉ đọc, không làm thay đổi tồn kho và không tạo giao dịch. |

### **3.5.2 Đặc tả usecasse Xem số lượn tồn kho**

| **Use case ID** | UC_05 |
| --- | --- |
| **Use case name** | Xem số lượng tồn kho |
| **Description** | Là người dùng, tôi muốn xem nhanh số lượng tồn của sản phẩm (khi khách vừa đặt hàng hoặc khi đang lập đơn) để nắm bắt tình hình còn đủ hàng hay không kịp thời tư vấn, báo giá và chốt đơn cho khách hàng, không phải chờ kho kiểm tra. |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng |
| **Priority** | Cao |
| **Triggers** | Người dùng nhấn nút “Xem số lượng tồn kho” trên màn hình. |
| **Pre-conditions** | Người dùng đã có tài khoản trong hệ thống và có quyền xem số lượng tồn kho. |
| **Post-conditions** | Hệ thống hiển thị danh sách sản phẩm cùng số lượng tồn kho và trạng thái hàng hóa. Dữ liệu tồn kho không bị thay đổi. |
| **Main flow** | 1. Người dùng nhấn nút “Xem số lượng tồn kho” 2. Hệ thống hiển thị giao diện tìm kiếm gồm ô “Từ khóa”, nút “Tìm kiếm” và nút “Xem tất cả” 3. Người dùng nhập tên sản phẩm cần xem vào ô “Từ khóa” 4. Người dùng nhấn nút “Tìm kiếm” 5. Hệ thống kiểm tra điều kiện tìm kiếm hợp lệ 6. Hệ thống truy vấn CSDL tồn kho theo điều kiện tìm kiếm hợp lệ 7. Hệ thống hiển thị kết quả gồm: tên sản phẩm, số lượng, đơn vị tính, trạng thái, ngày cập nhật gần nhất |
| **Alternative flows** | 3a. Người dùng nhấn nút “Xem tất cả” 3a1. Hệ thống hiển thị toàn bộ danh sách sản phẩm có trong kho Use case tiếp tục Bước 7 |
| **Exception flows** | 3b. Hệ thống không tải ược danh sách sản phẩm 3b.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 5a. Điều kiện tìm kiếm không hợp lệ 5a.1. Nếu ô “Từ khóa” để trống, hệ thống hiển thị thông báo “Vui lòng nhập từ khóa hoặc nhấn Xem tất cả” Use case quay lại Bước 2 5a.2. Nếu từ khóa chứa ký tự không cho phép hệ thống hiển thị thông báo “Từ khóa không hợp lệ” ngay dưới ô “Từ khóa” Use case quay lại Bước 3 6a. Truy vấn dữ liệu bị lỗi hoặc mất kết nối: 6a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 7a. Nếu không có sản phẩm nào khớp với từ khóa tìm kiếm, hệ thống hiển thị thông báo “Không tìm thấy sản phẩm phù hợp!”. Use case quay lại Bước 3 |
| **Business rules** | BR-UC5-01, BR-UC5-02 (xem mục 3.5.1) |
| **Non-functional requirement** | Giao diện hiển thị gọn, dễ xem và dễ thao tác trên điện thoại |

***Activity diagram – Xem số lượng tồn kho (UC_05)***

## 3.6 Usecase Quản lý đơn hàng 

Nhóm chức năng “Quản lý đơn hàng” (UC_06) gồm 5 use case con, dành cho: Nhân viên bán hàng, Chủ cửa hàng. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

Danh sách use case con:

| **ID** | **Tên use case** | **Actor** | **Độ ưu tiên** |
| --- | --- | --- | --- |
| UC_06.1 | Tạo đơn hàng | Nhân viên bán hàng, Chủ cửa hàng | Cao |
| UC_06.2 | Sửa đơn hàng | Nhân viên bán hàng, Chủ cửa hàng | Trung bình |
| UC_06.3 | Xóa đơn hàng | Nhân viên bán hàng, Chủ cửa hàng | Thấp |
| UC_06.4 | Tra cứu đơn hàng | Nhân viên bán hàng, Chủ cửa hàng | Cao |
| UC_06.5 | Xác nhận thanh toán | Nhân viên bán hàng, Chủ cửa hàng | Cao |

### **3.6.1 Business rules **

| **ID** | **Business rules** |
| --- | --- |
| BR-UC6-01 | [UC_06.1] Số lượng bán phải lớn hơn 0 và tính theo đơn vị bán hàng đã thiết lập cho sản phẩm |
| BR-UC6-02 | [UC_06.1] Giá bán do hệ thống tự áp theo nhóm khách hàng và mức số lượng mua mà Chủ cửa hàng đã thiết lập, nhân viên không sửa giá khi tạo đơn |
| BR-UC6-03 | [UC_06.1] Nhân viên chỉ xem giá bán, không xem giá nhập; số điện thoại khách hàng sỉ không hiển thị cho nhân viên |
| BR-UC6-04 | [UC_06.1] Đơn hàng lưu kèm nhóm khách hàng và giá bán áp dụng tại thời điểm tạo đơn để tính lợi nhuận theo nhóm khách hàng |
| BR-UC6-05 | [UC_06.1] Chỉ thông báo tạo đơn thành công sau khi đơn hàng đã được lưu và tồn kho đã được cập nhật, lưu đơn và cập nhật tồn kho là thao tác chung nếu một trong hai không thành công thì hoàn tác và giữ nguyên dữ liệu ban đầu |
| BR-UC6-06 | [UC_06.1] Tồn kho được trừ theo số lượng bán ngay khi đơn hàng được lưu thành công, kể cả khi khách chưa thanh toán |
| BR-UC6-07 | [UC_06.1] Đơn hàng mới tạo có trạng thái “Đang xử lý” (chưa thanh toán); việc xác nhận thanh toán và chuyển sang “Đã hoàn tất” được thực hiện trong UC_06.5. Đơn hàng “Đã hoàn tất” không được sửa hoặc xóa |
| BR-UC6-08 | [UC_06.2] Chỉ sửa được đơn hàng chưa hoàn tất (trạng thái “Đang xử lý”) |
| BR-UC6-09 | [UC_06.2] Khi thay đổi thông tin sản phẩm hoặc số lượng, hệ thống tự áp lại giá theo nhóm khách hàng và số lượng mua, nhân viên không sửa giá thủ công |
| BR-UC6-10 | [UC_06.2] Hệ thống ghi nhận người thực hiện và thời điểm cập nhật mỗi khi đơn hàng được sửa thành công |
| BR-UC6-11 | [UC_06.2] Chỉ thông báo sửa thành công sau khi thay đổi đã được lưu và tồn kho đã được cập nhật |
| BR-UC6-12 | [UC_06.2] Khi sửa đơn hàng thành công, tồn kho được cập nhật theo chênh lệch số lượng, lưu thay đổi và cập nhật tồn kho là một thao tác chung, nếu một trong hai không thành công thì hoàn tác và giữ nguyên dữ liệu ban đầu |
| BR-UC6-13 | [UC_06.2] Đơn hàng đã trừ tồn kho khi tạo, nên khi sửa hệ thống chỉ điều chỉnh tồn kho theo phần chênh lệch giữa số lượng mới và số lượng cũ |
| BR-UC6-14 | [UC_06.3] Chỉ xóa được đơn hàng chưa hoàn tất |
| BR-UC6-15 | [UC_06.3] Hệ thống áp dụng cơ chế “Xóa mềm” (Soft Delete): cập nhật trạng thái đơn hàng thành “Đã xóa”, dữ liệu đơn hàng không bị xóa khỏi cơ sở dữ liệu nhằm bảo toàn tính chính xác cho các báo cáo doanh thu và lịch sử bán hàng trước đó |
| BR-UC6-16 | [UC_06.3] Phải có xác nhận của nhân viên trước khi xóa đơn hàng |
| BR-UC6-17 | [UC_06.3] Hệ thống ghi lại người xóa và thời điểm xóa đơn hàng |
| BR-UC6-18 | [UC_06.3] Đơn hàng đã xóa không được sửa lại |
| BR-UC6-19 | [UC_06.3] Khi xóa đơn hàng thành công, số lượng hàng của đơn hàng được hoàn lại vào tồn kho, việc chuyển trạng thái “Đã xóa” và hoàn lại tồn kho là một thao tác chung, nếu một trong hai không thành công thì hoàn tác và giữ nguyên dữ liệu ban đầu |
| BR-UC6-20 | [UC_06.4] Chỉ hiển thị đơn hàng trong phạm vi quyền truy cập của nhân viên |
| BR-UC6-21 | [UC_06.4] Kết quả tìm kiếm phải phù hợp với điều kiện mà nhân viên nhập |
| BR-UC6-22 | [UC_06.4] Danh sách sắp xếp theo đơn hàng mới nhất trước và phân trang khi có nhiều đơn |
| BR-UC6-23 | [UC_06.4] Tra cứu để xem thông tin chi tiết đơn hàng không làm thay đổi dữ liệu đơn hàng |
| BR-UC6-24 | [UC_06.4] Mỗi đơn hàng trong danh sách hiển thị các thao tác “Xem chi tiết”, “Sửa” và “Xóa”; nút “Sửa” và “Xóa” chỉ khả dụng với đơn hàng “Đang xử lý” và được ẩn hoặc vô hiệu hóa với đơn hàng “Đã hoàn tất”, “Đã xóa”, việc thực hiện thao tác phải tuân theo quyền của người dùng |
| BR-UC6-25 | [UC_06.4] Chỉ đơn hàng có trạng thái “Đang xử lý” mới được phép sửa hoặc xóa; đơn hàng “Đã hoàn tất” hoặc “Đã xóa” không được phép sửa hoặc xóa. |
| BR-UC6-26 | [UC_06.4] Nút “Xác nhận thanh toán” chỉ hiển thị tại màn hình chi tiết của đơn hàng có trạng thái “Đang xử lý”, thao tác chuyển sang UC_06.5 |
| BR-UC6-27 | [UC_06.5] Chỉ được xác nhận thanh toán cho đơn hàng có trạng thái “Đang xử lý” |
| BR-UC6-28 | [UC_06.5] Nút “Xác nhận thanh toán” có thể xuất hiện tại màn hình tạo đơn thành công (UC_06.1) hoặc màn hình chi tiết đơn “Đang xử lý” (UC_06.4) |
| BR-UC6-29 | [UC_06.5] Hệ thống phải hiển thị hộp thoại xác nhận và yêu cầu nhân viên chọn “Đồng ý” hoặc “Hủy” trước khi cập nhật |
| BR-UC6-30 | [UC_06.5] Chỉ chuyển đơn hàng thành “Đã hoàn tất” sau khi cập nhật trạng thái được lưu thành công; đơn đã hoàn tất không được sửa hoặc xóa |
| BR-UC6-31 | [UC_06.5] Hệ thống ghi nhận người xác nhận và thời điểm xác nhận thanh toán |
| BR-UC6-32 | [UC_06.5] Xác nhận thanh toán không trừ tồn kho lần nữa vì tồn kho đã được cập nhật khi tạo đơn |
| BR-UC6-33 | [UC_06.5] Nếu xác nhận bị hủy, trạng thái không hợp lệ hoặc lưu thất bại, trạng thái đơn hàng ban đầu không thay đổi |

### **3.6.2 Đặc tả usecase Tạo đơn hàng**

| **Use case ID** | UC_06.1 |
| --- | --- |
| **Use case name** | Tạo đơn hàng |
| **Description** | Là Nhân viên bán hàng, tôi muốn tạo đơn hàng theo yêu cầu mua hàng của khách để hệ thống tự áp giá theo nhóm khách hàng, tính tiền, cập nhật tồn kho. Nếu khách thanh toán ngay, nhân viên có thể sử dụng chức năng Xác nhận thanh toán (UC_06.5) từ màn hình tạo đơn thành công. |
| **Actors** | Nhân viên bán hàng, Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Nhân viên nhấn nút “Tạo đơn hàng” khi nhận được yêu cầu mua hàng của khách |
| **Pre-conditions** | Nhân viên đã đăng nhập vào hệ thống Nhân viên được phân quyền tạo đơn hàng Sản phẩm và giá bán đã được Chủ cửa hàng thiết lập trong hệ thống |
| **Post-conditions** | Đơn hàng được lưu vào hệ thống kèm khách hàng, nhóm khách hàng, danh sách sản phẩm, số lượng, giá bán áp dụng và tổng tiền Tồn kho được cập nhật theo số lượng bán của đơn hàng Đơn hàng mới tạo được ghi nhận ở trạng thái “Đang xử lý” |
| **Main flow** | 1. Nhân viên nhấn nút “Tạo đơn hàng” 2. Hệ thống hiển thị màn hình tạo đơn hàng gồm khu vực chọn khách hàng và khu vực thêm sản phẩm vào đơn hàng 3. Nhân viên tìm và chọn khách hàng 4. Hệ thống hiển thị tên khách hàng và nhóm khách hàng (khách sỉ thân thiết /lẻ thân thiết / sỉ / lẻ) 5. Nhân viên nhấn nút “Chọn sản phẩm” và nhập sản phẩm cần tìm vào ô tìm kiếm 6. Hệ thống hiển thị danh sách sản phẩm kèm đơn vị tính 7. Nhân viên chọn sản phẩm 8. Nhân viên nhập số lượng khách hàng yêu cầu 9. Hệ thống kiểm tra số lượng nhập vào có hợp lệ 10. Nhân viên nhấn “Xong” sau khi chọn đủ sản phẩm khách yêu cầu 11. Hệ thống xác định giá bán theo nhóm khách hàng và số lượng mua 12. Hệ thống tính thành tiền của từng sản phẩm và tổng tiền đơn hàng 13. Nhân viên kiểm tra lại thông tin và nhấn nút “Xác nhận đơn” 14. Hệ thống kiểm tra đủ thông tin bắt buộc (đã chọn khách hàng và có ít nhất một sản phẩm) 15. Hệ thống gán trạng thái “Đang xử lý” cho đơn hàng 16. Hệ thống lưu đơn hàng, khi lưu thành công, hệ thống cập nhật tồn kho theo số lượng bán của đơn hàng 17. Hệ thống hiển thị thông báo “Tạo đơn hàng thành công!” kèm thông tin chi tiết đơn hàng và nút “Xác nhận thanh toán”, “Đóng” 18. Nhân viên nhấn nút “Đóng” để đóng màn hình tạo đơn hàng thành công, đơn hàng vẫn ở trạng thái “Đang xử lý” và kết thúc use case |
| **Alternative flows** | 3a. Khách hàng chưa có trong hệ thống 3a.1. Hệ thống không tìm thấy khách hàng, nhân viên chọn “Thêm khách hàng”. Use case kết thúc Hệ thống chuyển sang use case UC_04.2 Thêm khách hàng. Sau khi thêm khách hàng, nhân viên thực hiện tạo đơn hàng lại từ bước 1 13a. Nhân viên hủy tạo đơn hàng 13a.1. Nhân viên nhấn nút “Hủy” thay cho “Xác nhận đơn” 13a.2. Hệ thống hủy đơn hàng đang nhập, bỏ dữ liệu nhập nháp và kết thúc 18a. Khách hàng thanh toán ngay sau khi tạo đơn 18a.1. Nhân viên nhấn nút “Xác nhận thanh toán” tại màn hình tạo đơn hàng thành công. Use case kết thúc Hệ thống chuyển sang UC_06.5 – Xác nhận thanh toán. |
| **Exception flows** | 9a. Nhân viên để trống số lượng hoặc nhập số lượng nhỏ hơn hoặc bằng 0 9a.1. Hệ thống hiển thị thông báo “Số lượng không hợp lệ!” và quay lại bước 8 14a. Thiếu thông tin bắt buộc (chưa chọn khách hàng hoặc chưa có sản phẩm nào) 14a.1. Hệ thống hiển thị thông báo “Không được để trống!” tại thông tin còn thiếu và quay lại bước 13 16a. Lưu đơn hàng hoặc cập nhật tồn kho không thành công 16a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!”, dữ liệu đã được lưu nháp trong quá trình nhập. Use case kết thúc |
| **Business rules** | BR-UC6-01, BR-UC6-02, BR-UC6-03, BR-UC6-04, BR-UC6-05, BR-UC6-06, BR-UC6-07 (xem mục 3.6.1) |
| **Non-functional requirement** | Giao diện đơn giản, thao tác nhập đơn nhanh và dùng được trên điện thoại Dữ liệu đang nhập được tự động lưu, không bị mất khi mất mạng, mất điện hoặc sự cố thiết bị |

### **3.6.3 Đặc tả usecase Sửa đơn hàng**

| **Use case ID** | UC_06.2 |
| --- | --- |
| **Use case name** | Sửa đơn hàng |
| **Description** | Là Nhân viên bán hàng, tôi muốn sửa thông tin đơn hàng chưa hoàn tất khi khách thay đổi yêu cầu trong lúc cửa hàng đang soạn hàng |
| **Actors** | Nhân viên bán hàng, Chủ cửa hàng |
| **Priority** | Trung bình |
| **Triggers** | Nhân viên chọn đơn hàng cần sửa tại danh sách tra cứu (UC_06.4) và nhấn nút “Sửa” khi khách thay đổi yêu cầu |
| **Pre-conditions** | Nhân viên đã đăng nhập vào hệ thống và tìm thấy đơn hàng cần sửa ở danh sách tra cứu đơn hàng (UC_06.4) Nhân viên được phân quyền sửa đơn hàng Đơn hàng cần sửa đã tồn tại và chưa hoàn tất (trạng thái “Đang xử lý”) |
| **Post-conditions** | Thông tin đơn hàng được cập nhật và lưu vào hệ thống; giá bán, thành tiền và tổng tiền được tính lại theo thông tin mới Tồn kho được cập nhật theo thay đổi của đơn hàng Nếu việc sửa không hợp lệ hoặc không lưu được, thông tin đơn hàng ban đầu được giữ nguyên |
| **Main flow** | 1. Nhân viên nhấn nút “Sửa” 2. Hệ thống kiểm tra trạng thái của đơn hàng được chọn 3. Hệ thống hiển thị thông tin chi tiết của đơn hàng 4. Nhân viên thay đổi thông tin đơn hàng (sản phẩm hoặc số lượng ) 5. Hệ thống kiểm tra tính hợp lệ của thông tin mới 6. Hệ thống xác định lại nhóm khách hàng và giá bán theo thông tin mới 7. Hệ thống tính lại thành tiền của từng sản phẩm và tổng tiền đơn hàng 8. Nhân viên kiểm tra thông tin sau chỉnh sửa và nhấn nút “Lưu” 9. Hệ thống lưu thông tin đơn hàng đã cập nhật, khi lưu thành công, hệ thống cập nhật tồn kho theo thay đổi của đơn hàng 10. Hệ thống hiển thị thông báo “Cập nhật đơn hàng thành công!” |
| **Alternative flows** | 8a. Nhân viên hủy việc sửa đơn hàng 8a.1. Nhân viên nhấn nút “Hủy” thay cho “Lưu” 8a.2. Hệ thống hủy các thay đổi, giữ nguyên đơn hàng ban đầu và kết thúc |
| **Exception flows** | 2a. Đơn hàng đã hoàn tất 2a.1. Hệ thống hiển thị thông báo “Đơn hàng đã hoàn tất, không thể sửa!”. Use case kết thúc 5a. Số lượng để trống hoặc nhỏ hơn hoặc bằng 0 5a.1. Hệ thống hiển thị thông báo “Số lượng không hợp lệ!” 5a.2. Nhân viên nhập lại số lượng và use case quay lại bước 5 9a. Lưu thay đổi hoặc cập nhật tồn kho không thành công 9a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!”, hoàn tác thay đổi (giữ nguyên thông tin đơn hàng ban đầu và tồn kho). Use case kết thúc |
| **Business rules** | BR-UC6-08, BR-UC6-09, BR-UC6-10, BR-UC6-11, BR-UC6-12, BR-UC6-13 (xem mục 3.6.1) |
| **Non-functional requirement** | Dùng được trên điện thoại Dữ liệu đơn hàng ban đầu không bị mất khi quá trình sửa bị gián đoạn |

### **3.6.4 Đặc tả usecase Xóa đơn hàng**

| **Use case ID** | UC_06.3 |
| --- | --- |
| **Use case name** | Xóa đơn hàng |
| **Description** | Là Nhân viên bán hàng, tôi muốn xóa (hủy) đơn hàng chưa hoàn tất khi khách không mua nữa hoặc đơn hàng được tạo nhầm |
| **Actors** | Nhân viên bán hàng, Chủ cửa hàng |
| **Priority** | Thấp |
| **Triggers** | Nhân viên chọn đơn hàng cần xóa tại danh sách tra cứu (UC_06.4) và nhấn nút “Xóa” khi khách yêu cầu hủy đơn hoặc đơn hàng được tạo nhầm |
| **Pre-conditions** | Nhân viên đã đăng nhập vào hệ thống tìm thấy đơn hàng cần xóa ở danh sách tra cứu đơn hàng (UC_06.4) Nhân viên được phân quyền xóa đơn hàng Đơn hàng cần xóa đã tồn tại và chưa hoàn tất |
| **Post-conditions** | Đơn hàng chuyển sang trạng thái “Đã xóa” và không được tính vào doanh thu, lợi nhuận Số lượng hàng của đơn hàng được hoàn lại vào tồn kho Nếu thao tác không hợp lệ hoặc không hoàn tất, đơn hàng được giữ nguyên |
| **Main flow** | 1. Nhân viên nhấn nút “Xóa” 2. Hệ thống kiểm tra trạng thái của đơn hàng được chọn 3. Hệ thống hiển thị hộp thoại xác nhận “Bạn có chắc chắn muốn xóa đơn hàng này?” kèm nút “Đồng ý”, “Hủy” 4. Nhân viên nhấn nút “Đồng ý” 5. Hệ thống chuyển đơn hàng sang trạng thái “Đã xóa” và lưu thay đổi, khi lưu thành công, hệ thống hoàn lại số lượng hàng của đơn hàng vào tồn kho 6. Hệ thống hiển thị thông báo “Xóa đơn hàng thành công!”. Use case kết thúc |
| **Alternative flows** | 4a. Nhân viên không đồng ý xóa đơn hàng 4a.1. Nhân viên nhấn nút “Hủy” 4a.2. Hệ thống đóng hộp thoại, giữ nguyên đơn hàng. Use case kết thúc |
| **Exception flows** | 2a. Đơn hàng đã hoàn tất 2a.1. Hệ thống hiển thị thông báo “Đơn hàng đã hoàn tất, không thể xóa!”. Use case kết thúc 5a. Xóa đơn hàng hoặc hoàn lại tồn kho không thành công 5a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!”, hoàn tác thay đổi (giữ nguyên đơn hàng và tồn kho). Use case kết thúc |
| **Business rules** | BR-UC6-14, BR-UC6-15, BR-UC6-16, BR-UC6-17, BR-UC6-18, BR-UC6-19 (xem mục 3.6.1) |
| **Non-functional requirement** | Dùng được trên điện thoại |

### **3.6.5 Đặc tả usecase Tra cứu đơn hàng**

| **Use case ID** | UC_06.4 |
| --- | --- |
| **Use case name** | Tra cứu đơn hàng |
| **Description** | Là Nhân viên bán hàng, tôi muốn tra cứu đơn hàng để thực hiện các thao tác xem chi tiết (để xem thông tin hoặc xác nhận thanh toán cho đơn hàng), sửa hoặc xóa đơn hàng để kiểm tra thông tin và quản lý các đơn hàng đã tạo. |
| **Actors** | Nhân viên bán hàng, Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Nhân viên nhấn nút “Tra cứu đơn hàng” |
| **Pre-conditions** | Nhân viên đã đăng nhập vào hệ thống Nhân viên được phân quyền xem đơn hàng |
| **Post-conditions** | Danh sách hoặc kết quả tra cứu đơn hàng được hiển thị trong phạm vi quyền của nhân viên Nhân viên có thể lựa chọn xem chi tiết, sửa hoặc xóa đơn hàng từ danh sách kết quả tra cứu, tại chi tiết đơn “Đang xử lý”, nhân viên có thể chọn xác nhận thanh toán Khi chọn sửa, xóa hoặc xác nhận thanh toán, hệ thống chuyển sang UC tương ứng để xử lý |
| **Main flow** | 1. Nhân viên nhấn nút “Tra cứu đơn hàng” 2. Hệ thống hiển thị khung tìm kiếm và danh sách đơn hàng hiện có (gồm mã đơn, ngày lập, tên khách hàng, trạng thái đơn) 3. Nhân viên nhập từ khóa hoặc chọn điều kiện lọc (mã đơn, ngày lập, tên khách hàng, trạng thái) 4. Nhân viên nhấn nút “Tìm kiếm” 5. Hệ thống kiểm tra điều kiện tìm kiếm 6. Hệ thống tìm các đơn hàng phù hợp với điều kiện 7. Hệ thống hiển thị danh sách kết quả 8. Nhân viên chọn một đơn hàng trong danh sách kết quả và nhấn nút “Xem chi tiết” 9. Hệ thống hiển thị thông tin chi tiết của đơn hàng gồm mã đơn, ngày lập, khách hàng, nhóm khách hàng, sản phẩm, số lượng, giá bán, tổng tiền và trạng thái, với đơn có trạng thái đang xử lý có kèm nút “Xác nhận thanh toán” |
| **Alternative flows** | 3a. Nhân viên chọn thao tác trực tiếp trên danh sách ban đầu mà không tìm kiếm 3a.1. Nhân viên chọn thao tác tại một đơn hàng trong danh sách hiển thị ở bước 2 Use case tiếp tục ở bước 8 hoặc chuyển sang luồng 8a nếu thao tác là chọn nút “Sửa” hoặc “Xóa” 8a. Nhân viên chọn sửa hoặc xóa đơn hàng 8a.1. Nhân viên chọn một đơn hàng và nhấn nút “Sửa” hoặc “Xóa”. Use case kết thúc. Hệ thống chuyển sang UC_06.2 Sửa đơn hàng hoặc UC_06.3 Xóa đơn hàng tương ứng 9a. Nhân viên chọn xác nhận thanh toán tại màn hình chi tiết đơn hàng 9a.1. Nhân viên nhấn nút “Xác nhận thanh toán” đối với đơn hàng “Đang xử lý”. Use case kết thúc Hệ thống chuyển sang UC_06.5 Xác nhận thanh toán |
| **Exception flows** | 2a. Hệ thống không tải được danh sách đơn hàng hiện có 2a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 5a. Điều kiện tìm kiếm không hợp lệ (ví dụ khoảng ngày lập sai) 5a.1. Hệ thống hiển thị thông báo “Điều kiện tìm kiếm không hợp lệ!” và quay lại bước 3 6a. Không có đơn hàng nào phù hợp 6a.1. Hệ thống hiển thị thông báo “Không tìm thấy đơn hàng phù hợp!” 6a.2. Nếu nhân viên tiếp tục tìm kiếm, use case quay lại bước 3; nếu không, use case kết thúc |
| **Business rules** | BR-UC6-20, BR-UC6-21, BR-UC6-22, BR-UC6-23, BR-UC6-24, BR-UC6-25, BR-UC6-26 (xem mục 3.6.1) |
| **Non-functional requirement** | Danh sách hiển thị gọn, dễ xem trên điện thoại Tra cứu nhanh |

### **3.6.6 Đặc tả usecase Xác nhận thanh toán**

| **Use case ID** | UC_06.5 |
| --- | --- |
| **Use case name** | Xác nhận thanh toán |
| **Description** | Là Nhân viên bán hàng, tôi muốn xác nhận khách hàng đã thanh toán cho đơn hàng trạng thái “Đang xử lý” để hệ thống ghi nhận và chuyển trạng thái đơn hàng thành “Đã hoàn tất”. |
| **Actors** | Nhân viên bán hàng, Chủ cửa hàng |
| **Priority** | Cao |
| **Triggers** | Nhân viên nhấn nút “Xác nhận thanh toán” sau khi nhận đủ tiền từ khách hàng, tại màn hình “Tạo đơn hàng thành công!” (UC_06.1) hoặc màn hình chi tiết của đơn hàng trạng thái “Đang xử lý” (UC_06.4) |
| **Pre-conditions** | Nhân viên đã đăng nhập vào hệ thống Đơn hàng đã tồn tại và đang ở trạng thái “Đang xử lý” |
| **Post-conditions** | Đơn hàng được cập nhật trạng thái “Đã hoàn tất” Đơn hàng đã hoàn tất không được sửa hoặc xóa Nếu nhân viên hủy hoặc lưu không thành công, trạng thái đơn hàng được giữ nguyên |
| **Main flow** | 1. Nhân viên nhấn nút “Xác nhận thanh toán” sau khi nhận đủ tiền từ khách hàng 2. Hệ thống hiển thị hộp thoại xác nhận với nội dung “Xác nhận khách hàng đã thanh toán?” kèm nút “Đồng ý”, “Hủy” 3. Nhân viên nhấn nút “Đồng ý” 4. Hệ thống cập nhật trạng thái đơn hàng thành “Đã hoàn tất” và lưu thay đổi 5. Hệ thống hiển thị thông báo “Xác nhận thanh toán thành công!” cùng thông tin chi tiết đơn hàng với trạng thái “Đã hoàn tất”. Use case kết thúc |
| **Alternative flows** | 3a. Nhân viên không đồng ý xác nhận thanh toán 3a.1. Nhân viên nhấn nút “Hủy” 3a.2. Hệ thống đóng hộp thoại, giữ nguyên đơn hàng. Use case kết thúc |
| **Exception flows** | 4a. Lưu trạng thái không thành công 4a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!”, giữ nguyên trạng thái đơn hàng. Use case kết thúc |
| **Business rules** | BR-UC6-27, BR-UC6-28, BR-UC6-29, BR-UC6-30, BR-UC6-31, BR-UC6-32, BR-UC6-33 (xem mục 3.6.1) |
| **Non-functional requirement** | Giao diện đơn giản, dùng được trên điện thoại. Không làm mất thông tin đơn hàng khi xác nhận không thành công |

## 3.7 Usecase Quản lý tồn kho 

Nhóm chức năng “Quản lý tồn kho” (UC_07) gồm 2 use case con, dành cho: Chủ cửa hàng, Nhân viên kho. Người dùng phải đăng nhập trước khi sử dụng (include UC_08 Đăng nhập).

Danh sách use case con:

| **ID** | **Tên use case** | **Actor** | **Độ ưu tiên** |
| --- | --- | --- | --- |
| UC_07.1 | Tra cứu tồn kho | Chủ cửa hàng, Nhân viên kho | Cao |
| UC_07.2 | Cập nhật tồn kho | Chủ cửa hàng, Nhân viên kho | Cao |

### **3.7.1 Business rules**

| **ID** | **Business rules** |
| --- | --- |
| BR-UC7-01 | [UC_07.1] Người dùng phải nhập từ khóa hoặc chọn trạng thái tồn trước khi tìm kiếm. |
| BR-UC7-02 | [UC_07.1] Trạng thái tồn được xác định như sau: “Hết hàng” khi tồn bằng 0; “Sắp hết” khi lớn hơn 0 và không vượt định mức tối thiểu (mặc định 20% lượng nhập gần nhất); còn lại là “Còn đủ”. |
| BR-UC7-03 | [UC_07.1] Số lượng tồn hiển thị theo kg (1 thùng tính bằng 10 kg |
| BR-UC7-04 | [UC_07.1] Chức năng tra cứu chỉ đọc, không làm thay đổi tồn kho và không tạo giao dịch. |
| BR-UC7-05 | [UC_07.2] Nhân viên kho phải chọn sản phẩm cần cập nhật trước khi thực hiện lưu thông tin. |
| BR-UC7-06 | [UC_07.2] Mọi thao tác cập nhật phải được hệ thống ghi vết lịch sử (nhân viên, thời gian, số lượng thay đổi). |
| BR-UC7-07 | [UC_07.2] Số lượng nhập thêm phải là số hợp lệ và lớn hơn 0. |
| BR-UC7-08 | [UC_07.2] Số lượng tồn kho mới bằng số lượng tồn kho hiện tại cộng số lượng nhập thêm. |

### **3.7.2 Đặc tả usecase Tra cứu tồn kho**

| **Use case ID** | UC_07.1 |
| --- | --- |
| **Use case name** | Tra cứu tồn kho |
| **Description** | Là người dùng, tôi muốn tra cứu số lượng tồn của sản phẩm để nắm được kho còn bao nhiêu hàng để nhập thêm, thay vì phải vào kho đếm thủ công. |
| **Actors** | Chủ cửa hàng, Nhân viên kho |
| **Priority** | Cao |
| **Triggers** | Người dùng nhấn nút “Tra cứu” trên màn hình Quản lý tồn kho |
| **Pre-conditions** | Người dùng đã có tài khoản trong hệ thống và có quyền quản lý tồn kho. Người dùng đang ở màn hình Quản lý tồn kho. |
| **Post-conditions** | Hệ thống hiển thị danh sách sản phẩm và số lượng tồn khớp điều kiện tra cứu. Dữ liệu tồn kho không bị thay đổi vì chức năng chỉ đọc dữ liệu. |
| **Main flow** | 1. Người dùng nhấn nút “Tra cứu” trên màn hình Quản lý tồn kho 2. Hệ thống hiển thị danh sách tên sản phẩm cùng khu vực tìm kiếm gồm ô “Từ khóa”, danh sách chọn “Trạng thái tồn” và nút “Tìm kiếm” 3. Người dùng nhập “Từ khóa” hoặc chọn “Trạng thái tồn” cần tra cứu 4. Người dùng nhấn nút “Tìm kiếm” 5. Hệ thống kiểm tra điều kiện tìm kiếm hợp lệ 6. Hệ thống truy vấn CSDL tồn kho theo điều kiện tìm kiếm hợp lệ 7. Hệ thống hiển thị danh sách kết quả gồm: tên sản phẩm, số lượng, đơn vị tính, định mức tối thiểu, trạng thái, ngày cập nhật gần nhất; sản phẩm hết hàng và sắp hết được xếp lên đầu |
| **Alternative flows** | 3a. Người dùng chọn sản phẩm ngay trong danh sách ban đầu mà không tìm kiếm Use case tiếp tục Bước 7 |
| **Exception flows** | 2a. Hệ thống không tải được danh sách sản phẩm 2a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra” và kết thúc 5a. Điều kiện tìm kiếm không hợp lệ 5a.1. Nếu ô “Từ khóa” và “Trạng thái tồn” để trống, hệ thống hiển thị thông báo “Vui lòng nhập từ khóa hoặc chọn trạng thái tồn” ngay dưới ô “Từ khóa” Use case quay lại Bước 3 5a.2. Nếu từ khóa chứa ký tự không cho phép hệ thống hiển thị thông báo “Từ khóa không hợp lệ” ngay dưới ô “Từ khóa” Use case quay lại Bước 3 6a. Truy vấn dữ liệu bị lỗi hoặc mất kết nối 6a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 7a. Nếu không có sản phẩm nào khớp với điều kiện tìm kiếm, hệ thống hiển thị thông báo “Không tìm thấy sản phẩm phù hợp!” và kết thúc |
| **Business rules** | BR-UC7-01, BR-UC7-02, BR-UC7-03, BR-UC7-04 (xem mục 3.7.1) |
| **Non-functional requirement** | Giao diện hiển thị gọn, dễ xem và dễ thao tác trên điện thoại |

***Activity diagram – Tra cứu tồn kho (UC_07.1)***

### **3.7.3 Đặc tả usecase Cập nhật tồn kho**

| **Use case ID** | UC_07.2 |
| --- | --- |
| **Use case name** | Cập nhật tồn kho |
| **Description** | Là người dùng, tôi muốn ghi nhận các biến động của sản phẩm trong kho để đảm bảo dữ liệu trên hệ thống luôn đồng bộ với thực tế kho. |
| **Actors** | Chủ cửa hàng, Nhân viên kho |
| **Priority** | Cao |
| **Triggers** | Nhân viên kho nhấn nút “Cập nhật” trên màn hình Quản lý tồn kho. |
| **Pre-conditions** | Nhân viên kho đã có tài khoản trong hệ thống và có quyền quản lý tồn kho. Nhân viên kho đang ở màn hình Quản lý tồn kho. |
| **Post-conditions** | Số lượng tồn kho, trạng thái hoặc ghi chú của sản phẩm được cập nhật thành công vào hệ thống. |
| **Main flow** | 1. Nhân viên kho nhấn nút “Cập nhật” trên màn hình Quản lý tồn kho 2. Hệ thống hiển thị danh sách sản phẩm cùng khu vực tìm kiếm 3. Nhân viên kho nhập từ khóa để tìm kiếm 4. Hệ thống kiểm tra điều kiện tìm kiếm hợp lệ 5. Hệ thống truy vấn CSDL tồn kho theo điều kiện tìm kiếm hợp lệ 6. Hệ thống hiển thị danh sách kết quả gồm: tên sản phẩm và tồn hiện có 7. Người dùng chọn sản phẩm cần cập nhật 8. Hệ thống hiển thị form cập nhật gồm: “Tên sản phẩm”, “Số lượng nhập thêm”, “Ghi chú” và các nút “Lưu”, “Hủy” 9. Nhân viên kho nhập đầy đủ các thông tin (nhập “Ghi chú” nếu cần) 10. Nhân viên kho nhấn nút “Lưu” 11. Hệ thống kiểm tra tính hợp lệ của dữ liệu đầu vào 12. Hệ thống hiển thị tồn trước và tồn sau cập nhật của sản phẩm để nhân viên kho xác nhận 13. Người dùng nhấn nút “Xác nhận” 14. Hệ thống cập nhật dữ liệu tồn kho mới vào CSDL và tự động ghi nhận ngày/giờ 15. Hệ thống hiển thị thông báo “Cập nhật tồn kho thành công!” |
| **Alternative flows** | 3a. Nhân viên kho chọn sản phẩm ngay trong danh sách ban đầu mà không tìm kiếm Use case tiếp tục Bước 8 10a. Nếu nhân viên kho nhấn nút “Hủy” 10a.1. Hệ thống hủy bỏ toàn bộ dữ liệu vừa nhập Use case quay lại Bước 2 |
| **Exception flows** | 2a. Hệ thống không tải được danh sách sản phẩm 2a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 5a. Điều kiện tìm kiếm không hợp lệ 5a.1. Nếu từ khóa chứa ký tự không cho phép, hệ thống hiển thị thông báo “Từ khóa không hợp lệ” ngay dưới khu vực tìm kiếm. Use case quay lại Bước 3 6a. Truy vấn dữ liệu bị lỗi hoặc mất kết nối 6a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” và kết thúc 6b. Không có sản phẩm nào khớp với điều kiện tìm kiếm 6b.1. Hệ thống hiển thị thông báo “Không tìm thấy sản phẩm phù hợp!”. Use case quay lại Bước 3 12a. Dữ liệu nhập vào không hợp lệ 12a.1. Nếu nhân viên nhập số lượng là số âm hoặc bằng 0 hoặc không phải định dạng số, hệ thống hiển thị thông báo “Số lượng không hợp lệ” Use case quay lại Bước 9 10a. Cập nhật dữ liệu bị lỗi hoặc mất kết nối: 10a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra!” giữ lại dữ liệu đã nhập và kết thúc |
| **Business rules** | BR-UC7-05, BR-UC7-06, BR-UC7-07, BR-UC7-08 (xem mục 3.7.1) |
| **Non-functional requirement** | Giao diện hiển thị gọn, dễ xem và dễ thao tác trên điện thoại |

***Activity diagram – Cập nhật tồn kho (UC_07.2)***

## 3.8  Usecase Đăng nhập

Use case “Đăng nhập” (UC_08) dành cho: Chủ cửa hàng, Nhân viên bán hàng, Nhân viên kho. 

### **3.8.1 Business rules**

| **ID** | **Business rules** |
| --- | --- |
| BR-UC8-01 | Chủ tài khoản do Chủ cửa hàng cấp và chưa bị xóa mới đăng nhập được. |
| BR-UC8-02 | Tên đăng nhập là số điện thoại |
| BR-UC8-03 | Các trường “Tên đăng nhập”, “Mật khẩu” không được để trống |
| BR-UC8-04 | Khi tên đăng nhập hoặc mật khẩu không đúng, hệ thống hiển thị thông báo “Tên đăng nhập hoặc mật khẩu không đúng” |
| BR-UC8-05 | Sau khi đăng nhập, người dùng chỉ thấy chức năng và thông tin đúng theo vai trò được cấp |

### **3.8.2 Đặc tả usecase Đăng nhập**

| **Use case ID** | UC_08 |
| --- | --- |
| **Use case name** | Đăng nhập |
| **Description** | Là Chủ cửa hàng hoặc Nhân viên, tôi muốn đăng nhập vào hệ thống để sử dụng các chức năng và xem thông tin theo quyền được cấp. Đây là use case dùng chung (Include) cho các use case khác |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng, Nhân viên kho |
| **Priority** | Cao |
| **Triggers** | Người dùng truy cập vào hệ thống và thực hiện đăng nhập |
| **Pre-conditions** | Người dùng đã được Chủ cửa hàng cấp tài khoản và tài khoản chưa bị xóa |
| **Post-conditions** | Người dùng đăng nhập thành công vào hệ thống và chỉ sử dụng được các chức năng, xem thông tin theo đúng quyền được cấp |
| **Main flow** | 1. Người dùng truy cập hệ thống 2. Hệ thống hiển thị màn hình đăng nhập gồm “Tên đăng nhập” và “Mật khẩu” và các dòng ghi chú hỗ trợ người dùng. 3. Người dùng nhập “Tên đăng nhập” ( chỉ sử dụng số điện thoại) và “Mật khẩu” 4. Người dùng bấm nút “Đăng nhập” 5. Hệ thống kiểm tra điều kiện đăng nhập 6. Hệ thống xác định quyền của tài khoản 7. Hệ thống hiển thị màn hình chính với các chức năng, thông tin tương ứng với vai trò của tài khoản |
| **Alternative flows** | N/A |
| **Exception flows** | 5a. Người dùng bỏ trống trường “Tên đăng nhập” hoặc “Mật khẩu” 5a.1. Hệ thống hiển thị thông báo “Không được để trống” ngay dưới trường bị bỏ trống Use case quay lại bước 3 5b. Tên đăng nhập hoặc mật khẩu không đúng 5b.1. Hệ thống hiển thị thông báo “Tên đăng nhập hoặc mật  khẩu không đúng” Use case quay lại bước 3 |
| **Business rules** | BR-UC8-01, BR-UC8-02, BR-UC8-03, BR-UC8-04, BR-UC8-05 (xem mục 3.8.1) |
| **Non-functional requirement** | Giao diện đơn giản, thao tác nhập đơn nhanh và dùng được trên điện thoại. Ô tên đăng nhập chỉ sử dụng số điện thoại. |

***Activity diagram – Đăng nhập (UC_08)***

## 3.9 Usecase Đăng xuất

Use case “Đăng xuất” (UC_09) dành cho: Chủ cửa hàng, Nhân viên bán hàng, Nhân viên kho. 

### **3.9.1 Business rules**

| **ID** | **Business rules** |
| --- | --- |
| BR-UC9-01 | Dữ liệu đang nhập chưa lưu được lưu nháp theo tài khoản và hiển thị lại khi tài khoản đăng nhập lại (theo yêu cầu dữ liệu không bị mất) |
| BR-UC9-02 | Mọi lần đăng xuất được ghi nhật ký gồm tài khoản và thời điểm |

### **3.9.2 Đặc tả usecase Đăng xuất**

| **Use case ID** | UC_09 |
| --- | --- |
| **Use case name** | Đăng xuất |
| **Description** | Là Chủ cửa hàng hoặc Nhân viên, tôi muốn đăng xuất khỏi hệ thống khi hết ca làm việc để người khác dùng chung thiết bị không xem hay sửa được dữ liệu của cửa hàng |
| **Actors** | Chủ cửa hàng, Nhân viên bán hàng, Nhân viên kho |
| **Priority** | Cao |
| **Triggers** | Người dùng nhấn nút “Đăng xuất” trên màn hình |
| **Pre-conditions** | Người dùng đã đăng nhập thành công vào hệ thống |
| **Post-conditions** | Phiên làm việc kết thúc, thông tin đăng nhập trên thiết bị bị xóa. Hệ thống quay về màn hình Đăng nhập; người dùng phải đăng nhập lại mới dùng được các chức năng |
| **Main flow** | 1. Người dùng nhấn nút “Đăng xuất” trên màn hình 2. Hệ thống dữ liệu đang nhập chưa lưu 3. Hệ thống hiển thị hộp thoại xác nhận “Bạn có chắc muốn đăng xuất?” cùng hai nút “Đăng xuất”, “Hủy” 4. Người dùng nhấn nút “Đăng xuất” trên hộp thoại 5. Hệ thống hủy phiên làm việc và xóa thông tin đăng nhập đang lưu trên thiết bị 6. Hệ thống ghi nhận tài khoản và thời điểm đăng xuất 7. Hệ thống chuyển về màn hình Đăng nhập |
| **Alternative flows** | 2a. Người dùng đang có dữ liệu nhập chưa lưu (ví dụ đơn hàng đang tạo, form cập nhật tồn kho) 2a.1. Hệ thống tự lưu nháp dữ liệu đang nhập 2a.2. Hệ thống hiển thị thông báo “Dữ liệu đang nhập đã được lưu nháp” Use case tiếp tục Bước 3 4a. Người dùng nhấn nút “Hủy” trên hộp thoại 4a.1. Hệ thống đóng hộp thoại, giữ nguyên phiên làm việc và màn hình hiện tại, use case kết thúc |
| **Exception flows** | 5a. Hủy phiên bị lỗi hoặc mất kết nối 5a.1. Hệ thống hiển thị thông báo “Có lỗi xảy ra” và kết thúc |
| **Business rules** | BR-UC9-01, BR-UC9-02 (xem mục 3.9.1) |
| **Non-functional requirement** | Không mất dữ liệu: dữ liệu đang nhập phải được lưu tự động, kể cả khi mất mạng hoặc hư máy, và mở lại vẫn còn Dễ dùng trên điện thoại: thao tác đăng xuất đơn giản, dùng được trên điện thoại |

***Activity diagram – Đăng xuất (UC_09)***

# CHƯƠNG 4: CÁC YÊU CẦU PHI CHỨC NĂNG

Các yêu cầu phi chức năng được tổng hợp từ buổi phỏng vấn Chủ cửa hàng, thiết kế cơ sở dữ liệu và yêu cầu phi chức năng trong đặc tả từng use case.

## 4.1 Các yêu cầu về hiệu năng

| **ID** | **Non-functional requirements** |
| --- | --- |
| NFR-01 | Các chức năng tra cứu (sản phẩm, khách hàng, tồn kho, đơn hàng) phải phản hồi nhanh, gần như tức thì, để nhân viên kiểm tra được hàng còn hay hết ngay khi đang giao dịch hoặc đang di chuyển. |
| NFR-02 | Khi nhập tên sản phẩm lúc tạo đơn, hệ thống phải hiển thị ngay số lượng tồn của sản phẩm đó để nhân viên biết còn đủ bán hay không. |
| NFR-03 | Hệ thống phải xử lý ổn định khối lượng dự kiến khoảng 300 đơn hàng/tháng (theo ước lượng dung lượng của cơ sở dữ liệu) và vẫn còn dư địa để tăng thêm. |
| NFR-04 | Hệ thống phục vụ cửa hàng quy mô nhỏ, khoảng 3–5 tài khoản sử dụng (Chủ cửa hàng, nhân viên bán hàng, nhân viên kho), các tài khoản có thể thao tác đồng thời mà không làm sai lệch số liệu tồn kho). |
| NFR-05 | Dung lượng lưu trữ dữ liệu ước lượng sau 1 năm vận hành khoảng 5.5 MB (5.754.315 byte) theo thiết kế cơ sở dữ liệu của nhóm; hệ thống lưu trữ phải đáp ứng và có thể mở rộng. |
| NFR-06 | Tốc độ tra cứu khách hàng không giảm đáng kể khi số lượng khách hàng tăng theo ước lượng khoảng 100 khách hàng mới mỗi tháng (khoảng 1.200 khách hàng mỗi năm). |
| NFR-07 | Việc kiểm tra trùng số điện thoại khi thêm hoặc sửa khách hàng phải trả kết quả ngay khi người dùng nhấn “Lưu”. |

## 4.2 Các yêu cầu về khả năng hỗ trợ

| **ID** | **Non-functional requirements** |
| --- | --- |
| NFR-08 | Hệ thống là ứng dụng web, ưu tiên sử dụng trên điện thoại vì nhân viên vừa cầm điện thoại vừa bán hàng hoặc kiểm hàng; thao tác nhập đơn, tra cứu tồn kho phải dùng được thuận tiện trên màn hình điện thoại. |
| NFR-09 | Hệ thống dùng được trên máy tính. Các màn hình tổng hợp như báo cáo doanh thu, lợi nhuận được thiết kế để xem thuận tiện trên máy tính. |
| NFR-10 | Không bắt buộc kết nối máy in đối với thao tác nhập liệu trên điện thoại; các bảng tổng hợp theo tuần, tháng, quý có thể xem hoặc in từ máy tính khi cần. |

## 4.3 Các yêu cầu về tính khả dụng

| **ID** | **Non-functional requirements** |
| --- | --- |
| NFR-11 | Giao diện phải đơn giản, dễ nhìn, dễ hiểu để người ít kinh nghiệm về công nghệ như Chủ cửa hàng sử dụng được mà không cần hướng dẫn phức tạp. |
| NFR-12 | Thao tác nhập đơn hàng phải nhanh, ít bước; thông tin nhập được ở đâu thì lưu ở đó, có nút “Thay đổi” (sửa) khi cần chỉnh lại. |
| NFR-13 | Tên đăng nhập là số điện thoại (không dùng email) để đăng nhập thuận tiện. |
| NFR-14 | Màu sắc, bố cục giao diện không bị ràng buộc bởi khách hàng, ưu tiên đơn giản và dễ nhìn. |

## 4.4 Các yêu cầu về bảo mật

| **ID** | **Non-functional requirements** |
| --- | --- |
| NFR-15 | Hệ thống phân quyền theo vai trò: sau khi đăng nhập, người dùng chỉ thấy chức năng và dữ liệu đúng với vai trò được cấp. |
| NFR-16 | Giá nhập là dữ liệu bảo mật kinh doanh, chỉ Chủ cửa hàng được xem; các nhân viên không được xem giá nhập. |
| NFR-17 | Nhân viên kho chỉ không xem được giá nhập. |
| NFR-18 | Số điện thoại khách hàng sỉ không hiển thị cho nhân viên bán hàng, nhằm tránh việc nhân viên lấy khách của cửa hàng. |
| NFR-19 | Báo cáo doanh thu, chi phí giá nhập và lợi nhuận chỉ Chủ cửa hàng được truy cập. |
| NFR-20 | Tài khoản do Chủ cửa hàng cấp; tài khoản đã bị xóa không đăng nhập được. Mật khẩu không được lưu dưới dạng văn bản thô. |
| NFR-21 | Hệ thống ghi nhật ký các thao tác quan trọng (đăng xuất, cập nhật tồn kho, sửa/xóa đơn hàng,sửa sản phẩm, xác nhận thanh toán) gồm người thực hiện và thời điểm. |
| NFR-22 | Số điện thoại, tổng số đơn và tổng doanh thu của khách hàng được ẩn ở phía máy chủ đối với nhân viên bán hàng; dữ liệu này không được gửi về thiết bị của nhân viên (không chỉ ẩn trên giao diện). |

## 4.5 Các yêu cầu về độ tin cậy và bảo vệ dữ liệu

| **ID** | **Non-functional requirements** |
| --- | --- |
| NFR-23 | Hệ thống phải tự động sao lưu dữ liệu định kỳ để tránh mất dữ liệu. |
| NFR-24 | Dữ liệu đang nhập phải được tự động lưu nháp; khi mất mạng, mất điện hoặc hỏng thiết bị, người dùng mở lại hệ thống vẫn thấy phần đã nhập và làm tiếp được. |
| NFR-25 | Nếu mất kết nối Internet, hệ thống tối thiểu phải giữ lại dữ liệu người dùng đã nhập đến thời điểm đó; việc dùng được một số chức năng khi không có Internet là mong muốn bổ sung. |
| NFR-26 | Việc lưu đơn hàng và cập nhật tồn kho là một giao dịch chung: nếu một trong hai không thành công thì hoàn tác và giữ nguyên dữ liệu ban đầu. |
| NFR-27 | Dữ liệu sản phẩm, đơn hàng bị xóa chỉ chuyển sang trạng thái không hoạt động (xóa mềm) và lịch sử thay đổi giá, tồn kho được lưu lại, để không làm sai lệch báo cáo doanh thu, lợi nhuận trước đó. |
| NFR-28 | Thêm, sửa khách hàng và đổi phân loại là thao tác trọn vẹn: nếu lưu không thành công thì dữ liệu khách hàng giữ nguyên như trước. |
| NFR-29 | Dữ liệu khách hàng tuân theo thiết kế CSDL: mã khách hàng 10 ký tự, tên tối đa 50 ký tự, số điện thoại 10 ký tự, địa chỉ tối đa 100 ký tự, ghi chú (cột ghiChu) tối đa 100 ký tự; có 4 nhóm cố định gồm Khách lẻ, Khách lẻ thân thiết, Khách sỉ, Khách sỉ thân thiết. |

# CHƯƠNG 5: THIẾT KẾ SƠ ĐỒ LỚP

## 5.1 Sơ đồ lớp   

# CHƯƠNG 6: THIẾT KẾ CƠ SỞ DỮ LIỆU

## 6.1 Thiết kế logic cơ sở dữ liệu

### **6.1.1 Chuyển sơ đồ thành các bảng**

- SanPham (**maSanPham**, tenSanPham, donViTinh, giaNhap, giaBanLe, giaBanSi, giaBanLeKHThanThiet, giaBanSiKHThanThiet, soLuongDatMucSi, trangThai)

- LichSuCapNhatSanPham (**maLichSu**, maSanPham (FK), tenDangNhap (FK), noiDungThayDoi, giaTriCu, giaTriMoi, thoiDiemThayDoi)

- DonHang (**maDonHang**, ngayTao, trangThaiDon, tongTien, *maKH (FK), tenDangNhap(FK)*)

- ChiTietDonHang (**maChiTietDonHang**, *maDonHang (FK)*, *maSanPham (FK)*, soLuong, donViTinh, donGia, thanhTien)

- TonKho (**maTonKho**, *maSanPham (FK)*, soLuongTon, dinhMucToiThieu, luongNhapGanNhat, ngayCapNhatGanNhat)

- LichSuTonKho (**maLichSuTonKho**, *maTonKho (FK)*, soLuongThayDoi, tonTruoc, tonSau, loaiThayDoi, ghiChu, thoiGian, nhanVien) 

- NhomKH (**maNhom**, tenNhom) 

- KhachHang (**maKH**, tenKH, SDT, diaChi, *maNhom *(FK), ghiChu)

- VaiTro (**maVaiTro**, tenVaiTro, moTa)

- TaiKhoan (**tenDangNhap**, matKhau, hoTen, *maVaiTro (FK)*)

### **6.1.2 Chuẩn hóa các bảng**

- SanPham (**maSanPham**, tenSanPham, donViTinh, giaNhap, giaBanLe, giaBanSi, giaBanLeKHThanThiet, giaBanSiKHThanThiet, soLuongDatMucSi, trangThai)

- LichSuCapNhatSanPham (**maLichSu**, maSanPham (FK), tenDangNhap (FK), noiDungThayDoi, giaTriCu, giaTriMoi, thoiDiemThayDoi)

- DonHang (**maDonHang**, ngayTao, trangThaiDon, tongTien, *maKH (FK), tenDangNhap(FK)*)

- ChiTietDonHang (**maChiTietDonHang**, *maDonHang (FK)*, *maSanPham (FK)*, soLuong, donViTinh, donGia, thanhTien)

- TonKho (**maTonKho**, *maSanPham (FK)*, soLuongTon, dinhMucToiThieu, luongNhapGanNhat, ngayCapNhatGanNhat)

- LichSuTonKho (**maLichSuTonKho**, *maTonKho (FK)*, soLuongThayDoi, tonTruoc, tonSau, loaiThayDoi, ghiChu, thoiGian, nhanVien) 

- NhomKH (**maNhom**, tenNhom) 

- KhachHang (**maKH**, tenKH, SDT, diaChi, *maNhom *(FK), ghiChu)

- VaiTro (**maVaiTro**, tenVaiTro, moTa)

- TaiKhoan (**tenDangNhap**, matKhau, hoTen, *maVaiTro (FK)*)

### **6.1.3 Sơ đồ quan hệ **

## 6.2 Thiết kế vật lý cơ sở dữ liệu

| **STT** | **Tên cột** | **Kiểu dữ liệu** | **Ràng buộc** | **Ghi chú** |
| --- | --- | --- | --- | --- |
| **SanPham** |
| 1 | maSanPham | Char(5) | PK, NOT NULL |  |
| 2 | tenSanPham | Nvarchar(100) | NOT NULL, UNIQUE |  |
| 3 | donViTinh | Nvarchar(10) | NOT NULL |  |
| 4 | giaNhap | Decimal(9, 0) | CHECK (giaNhap > 0) |  |
| 5 | giaBanLe | Decimal(9, 0) | CHECK (giaBanLe > 0) |  |
| 6 | giaBanSi | Decimal(9, 0) | CHECK (giaBanSi > 0) |  |
| 7 | giaBanLeKHThanThiet | Decimal(9, 0) | CHECK (giaBanLeKHThanThiet > 0) |  |
| 8 | giaBanSiKHThanThiet | Decimal(9, 0) | CHECK (giaBanSiKHThanThiet > 0) |  |
| 9 | soLuongDatMucSi | Int | CHECK (soLuongDatMucSi > 1) |  |
| 10 | trangThai | Nvarchar(50) | NOT NULL, DEFAULT N'Đang kinh doanh' |  |
| **LichSuThayDoiGia** |
| 1 | maLichSu | Char(6) | PK, NOT NULL | ** ** |
| 2 | maSanPham | Char(5) | FK, NOT NULL | ** ** |
| 3 | tenDangNhap | Char(10) | FK, NOT NULL |  |
| 4 | noiDungThayDoi | Nvarchar(50) | NOT NULL |  |
| 5 | giaTriCu | Nvarchar(100) | NOT NULL |  |
| 6 | giaTriMoi | Nvarchar(100) | NOT NULL |  |
| 7 | thoiDiemThayDoi | Datetime | NOT NULL, DEFAULT GETDATE() |  |
| **DonHang** |
| 1 | maDonHang | Char(10) | PK |  |
| 2 | ngayTao | Datetime | NOT NULL |  |
| 3 | trangThaiDon | Nvarchar(50) | NOT NULL |  |
| 4 | tongTien | Decimal(9,0) | NOT NULL, CHECK (tongTien >= 0) |  |
| 5 | maKH | Char(10) | FK, NOT NULL |  |
| 6 | tenDangNhap | Char(10) | FK, CHECK (LEN(tenDangNhap)=10 AND tenDangNhap NOT LIKE ‘%[^0-9]%’ | Tài khoản tạo đơn |
| **ChiTietDonHang** |
| 1 | maChiTietDonHang | Char(10) | PK |  |
| 2 | maDonHang | Char(10) | FK, NOT NULL |  |
| 3 | maSanPham | Char(5) | FK, NOT NULL |  |
| 4 | soLuong | Decimal(9,2) | NOT NULL, CHECK (soLuong > 0) |  |
| 5 | donViTinh | Nvarchar(10) | NOT NULL |  |
| 6 | donGia | Decimal(9,0) | NOT NULL, CHECK (donGia >= 0) |  |
| 7 | thanhTien | Decimal(9,0) | NOT NULL, CHECK (thanhTien >= 0) |  |
| **TonKho** |
| 1 | maTonKho | Char(5) | PK, NOT NULL |  |
| 2 | maSanPham | Char(5) | FK, UNIQUE, NOT NULL |  |
| 3 | soLuongTon | Decimal(9,2) | NOT NULL, CHECK (soLuongTon >= 0) |  |
| 4 | dinhMucToiThieu | Decimal(9,0) | NOT NULL, CHECK (dinhMucToiThieu >= 0) | Mặc định 20% lượng nhập gần nhất |
| 5 | luongNhapGanNhat | Decimal(9,2) | NOT NULL, CHECK (luongNhapGanNhat >= 0) | Dùng để tính định mức |
| 6 | ngayCapNhatGanNhat | DateTime | NOT NULL |  |
| **LichSuTonKho** |
| 1 | maLichSuTonKho | Char(6) | PK, NOT NULL |  |
| 2 | maTonKho | Char(5) | FK, NOT NULL |  |
| 3 | soLuongThayDoi | Decimal(9,2) | NOT NULL, CHECK (soLuongThayDoi > 0) | Số lượng nhập hoặc xuất |
| 4 | tonTruoc | Decimal(9,2) | NOT NULL, CHECK (tonTruoc >= 0) |  |
| 5 | tonSau | Decimal(9,2) | NOT NULL, CHECK  (tonSau >= 0) |  |
| 6 | loaiThayDoi | Nvarchar(4) | NOT NULL, CHECK (loaiThayDoi IN (N'Nhập', N'Xuất')) | Phân biệt nhập và xuất |
| 6 | ghiChu | Nvarchar (50) | NULL |  |
| 7 | thoiGian | Datetime | NOT NULL, CHECK (thoiGian <=GETDATE()) |  |
| 8 | nhanVien | Nvarchar (20) | NOT NULL | Người thực hiện |
| **NhomKH** |
| 1 | maNhom | Char(10) | PK |  |
| 2 | tenNhom | Nvarchar(50) | NOT NULL |  |
| **KhachHang** |
| 1 | maKH | Char(10) | PK |  |
| 2 | tenKH | Nvarchar(50) | NOT NULL |  |
| 3 | SDT | Char(10) | NOT NULL, UNIQUE |  |
| 4 | diaChi | Nvarchar(100) | NOT NULL |  |
| 5 | maNhom | Char(10) | FK, NOT NULL |  |
| 6 | ghiChu | Nvarchar(100) |  |  |
| **VaiTro** |
| 1 | maVaiTro | Char(4) | PK |  |
| 2 | tenVaiTro | Nvarchar(50) | NOT NULL |  |
| 3 | moTa | Nvarchar(255) | NULL |  |
| **TaiKhoan** |
| 1 | tenDangNhap | Char(10) | PK, CHECK (LEN(tenDangNhap)=10 AND tenDangNhap NOT LIKE ‘%[^0-9]% |  |
| 2 | matKhau | Varchar(20) | NOT NULL |  |
| 3 | hoTen | Nvarchar(100) | NOT NULL |  |
| 4 | maVaiTro | Char(4) | FK,NOT NULL |  |

## 6.3 Ước lượng dung lượng lưu trữ

| **Bảng Sản phẩm** | **Tên cột / Chỉ số** | **Dung lượng (byte)** |
| --- | --- | --- |
|  | maSanPham | 5 |
|  | tenSanPham | 200 |
|  | donViTinh | 20 |
|  | giaNhap | 5 |
|  | giaBanLe | 5 |
|  | giaBanSi | 5 |
|  | giaBanLeKHThanThiet | 5 |
|  | giaBanSiKHThanThiet | 5 |
|  | soLuongDatMucSi | 4 |
|  | trangThai | 100 |
|  | **Tổng** | **354** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **460.2** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **50** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **23010** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **5** |
|  | **Dung lượng lưu trữ sau 1 năm** | **50622** |
| **Bảng Lịch sử thay đổi giá** | **Tên cột / Chỉ số** | **Dung lượng (byte)** |
|  | maLichSu | 6 |
|  | maSanPham | 5 |
|  | tenDangNhap | 10 |
|  | noiDungThayDoi | 100 |
|  | giaTriCu | 200 |
|  | giaTriMoi | 200 |
|  | thoiDiemThayDoi | 8 |
|  | **Tổng** | **529** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **687.7** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **50** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **34385** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **20** |
|  | **Dung lượng lưu trữ sau 1 năm** | **199433** |
| **Bảng Đơn hàng** | **Tên cột** | **Dung lượng (byte)** |
|  | maDonHang | 10 |
|  | ngayTao | 8 |
|  | trangThaiDon | 100 |
|  | tongTien | 5 |
|  | maKH | 10 |
|  | tenDangNhap | 10 |
|  | **Tổng** | 143 |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | 185.9 |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **0** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **0** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **300** |
|  | **Dung lượng lưu trữ sau 1 năm** | **669240** |
| **Bảng Chi tiết đơn hàng** | **Tên cột** | **Dung lượng (byte)** |
|  | maChiTietDonHang | 10 |
|  | maDonHang | 10 |
|  | maSanPham | 5 |
|  | soLuong | 5 |
|  | donViTinh | 20 |
|  | donGia | 5 |
|  | thanhTien | 5 |
|  | **Tổng** | 60 |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | 78 |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **0** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **0** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **900** |
|  | **Dung lượng lưu trữ sau 1 năm** | **842400** |
| **Bảng Tồn kho** | **Tên cột** | **Dung lượng (byte)** |
|  | maTonKho | 5 |
|  | maSanPham | 5 |
|  | soLuongTon | 5 |
|  | dinhMucToiThieu | 5 |
|  | luongNhapGanNhat | 5 |
|  | ngayCapNhatGanNhat | 8 |
|  | **Tổng** | **33** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **42.9** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **50** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **2145** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **5** |
|  | **Dung lượng lưu trữ sau 1 năm** | **4719** |
| **Bảng Lịch sử tồn kho** | **Tên cột** | **Dung lượng (byte)** |
|  | maLichSuTonKho | 6 |
|  | maTonKho | 5 |
|  | soLuongThayDoi | 5 |
|  | tonTruoc | 5 |
|  | tonSau | 5 |
|  | loaiThayDoi | 8 |
|  | ghiChu | 100 |
|  | thoiGian | 8 |
|  | nhanVien | 40 |
|  | **Tổng** | **182** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **236.6** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **50** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **11830** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **200** |
|  | **Dung lượng lưu trữ sau 1 năm** | **579670** |
| **Bảng Nhóm khách hàng** | **Tên cột** | **Dung lượng (byte)** |
|  | maNhom | 10 |
|  | tenNhom | 100 |
|  | **Tổng** | **110** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **143** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **4** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **572** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **0** |
|  | **Dung lượng lưu trữ sau 1 năm** | **572** |
| **Bảng Khách hàng ** | **Tên cột** | **Dung lượng (byte)** |
|  | maKH | 10 |
|  | tenKH | 100 |
|  | SDT | 10 |
|  | diaChi | 200 |
|  | maNhom | 10 |
|  | ghiChu | 200 |
|  | **Tổng** | **530** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **689** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **0** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **0** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **100** |
|  | **Dung lượng lưu trữ sau 1 năm** | **826.800** |
| **Bảng Tài Khoản** | **Tên cột** | **Dung lượng (byte)** |
|  | tenDangNhap | 10 |
|  | matKhau | 20 |
|  | hoTen | 200 |
|  | maVaiTro | 4 |
|  | **Tổng** | **234** |
|  | **Overhead** | **30%** |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **305** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **3** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **915** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **2** |
|  | **Dung lượng lưu trữ sau 1 năm** | **8235** |
| **Bảng Vai Trò** | **Tên cột** | **Dung lượng (byte)** |
|  | maVaiTro | 4 |
|  | tenVaiTro | 100 |
|  | moTa | 510 |
|  | Tổng | 614 |
|  | Overhead | 30% |
|  | **Tổng dung lượng lưu trữ cho 1 bản ghi** | **798** |
|  | **Số lượng bản ghi khởi tạo ban đầu** | **3** |
|  | **Tổng dung lượng lưu trữ ban đầu** | **2394** |
|  | **Ước lượng dữ liệu gia tăng/tháng** | **0** |
|  | **Dung lượng lưu trữ sau 1 năm** | **2394** |

# CHƯƠNG 7: THIẾT KẾ VÀ ĐẶC TẢ GIAO DIỆN

## 7.1 Sơ đồ luồng màn hình

## 7.2 Bảng tổng hợp màn hình 

*Danh sách màn hình

| **Mã** | **Tên màn hình** | **Người dùng** | **Mô tả** |
| --- | --- | --- | --- |
| UI1 | Đăng nhập | Chủ cửa hàng/ nhân viên bán hàng/ nhân viên kho | Mô tả nhập số điện thoại và mật khẩu, hai kiểu báo lỗi (bỏ trống, sai thông tin) và việc đăng nhập đúng thì chuyển đến trang chủ theo quyền. |
| UI2 | Trang chủ | Chủ cửa hàng/ nhân viên bán hàng/ nhân viên kho | Mô tả lời chào, vai trò, danh sách chức năng theo từng vai trò (Chủ cửa hàng, nhân viên bán hàng , nhân viên kho ) và nút Đăng xuất. |
| UI3 | Đăng xuất | Chủ cửa hàng/ nhân viên bán hàng/ nhân viên kho | Cho phép người dùng kết thúc phiên làm việc khi hết ca. Hệ thống hiện hộp thoại xác nhận, tự lưu nháp dữ liệu đang nhập dở (nếu có), rồi quay về màn hình Đăng nhập. Nếu có lỗi hoặc mất kết nối thì báo “Có lỗi xảy ra”. |
| UI4 | Quản lý sản phẩm | Chủ cửa hàng/Nhân viên bán hàng | Cho phép người dùng xem danh sách và tìm kiếm sản phẩm theo tên để kiểm tra thông tin, giá bán và chọn sản phẩm cần xem chi tiết, sửa hoặc xóa. |
| UI5 | Thêm sản phẩm | Chủ cửa hàng | Cho phép chủ cửa hàng thêm một mặt hàng hải sản khô mới vào hệ thống với đầy đủ các mức giá và trạng thái kinh doanh mặc định để quản lý và tạo đơn hàng. |
| UI6 | Sửa sản phẩm | Chủ cửa hàng | Cho phép chủ cửa hàng chỉnh sửa thông tin của sản phẩm để quản lý dữ liệu chính xác và phù hợp với tình hình kinh doanh. |
| UI7 | Chi tiết sản phẩm | Chủ cửa hàng/ Nhân viên bán hàng | Cho phép người dùng xem đầy đủ thông tin chi tiết của sản phẩm, trong đó Giá nhập chỉ hiển thị với chủ cửa hàng. |
| UI8 | Quản lý tài khoản và phân quyền | Chủ cửa hàng | Hiển thị trang chủ Quản lý và phân quyên và nút Thêm tài khoản ,Xóa tài khoản, và danh sách nhân viên |
| UI9 | Xóa tài khoản | Chủ cửa hàng | Hộp thoại xác nhận xóa tài khoản đã chọn, hiển thị tên và số điện thoại; tài khoản bị xóa không đăng nhập được nhưng dữ liệu đơn hàng và lịch sử vẫn được giữ nguyên |
| UI10 | Thêm tài khoản | Chủ cửa hàng | Nhập tên đăng nhập (số điện thoại), mật khẩu, tên nhân viên và chọn vai trò (Nhân viên bán hàng hoặc Nhân viên kho); báo lỗi khi bỏ trống hoặc tên đăng nhập đã tồn tại. |
| UI11 | Báo cáo doanh thu | Chủ cửa hàng | Cho phép chủ cửa hàng xem doanh thu, chi phí nhập và lợi nhuận theo kỳ (tuần, tháng, quý hoặc khoảng ngày), có thể lọc theo sản phẩm và nhóm khách hàng. Kết quả có thể xuất ra file Excel. |
| UI12 | Quản lý khách hàng | Chủ cửa hàng/ Nhân viên bán hàng | Hiển thị danh sách khách hàng theo quyền của người dùng; cho phép tìm kiếm theo tên hoặc số điện thoại, lọc theo nhóm khách hàng; có nút thêm khách hàng. |
| UI13 | Chi tiết khách hàng | Chủ cửa hàng/ Nhân viên bán hàng | Hiển thị thông tin chi tiết của khách hàng được chọn theo quyền của người dùng; có nút Sửa và nút Thay đổi phân loại (chỉ Chủ cửa hàng). |
| UI14 | Sửa thông tin khách hàng | Chủ cửa hàng/ Nhân viên bán hàng | Cho phép chỉnh sửa tên, số điện thoại, địa chỉ, ghi chú của khách hàng; quyền sửa số điện thoại phụ thuộc vai trò của người dùng. |
| UI15 | Phân loại khách hàng | Chủ cửa hàng | Hiển thị phân loại hiện tại, lịch sử mua hàng (tổng số đơn, tổng doanh số) và cho phép chọn nhóm khách hàng mới (Khách lẻ, Khách lẻ thân thiết, Khách sỉ, Khách sỉ thân thiết). |
| UI16 | Thêm khách hàng | Chủ cửa hàng, Nhân viên bán hàng | Cho phép nhập thông tin khách hàng mới gồm tên, số điện thoại, địa chỉ, ghi chú; nhóm khách hàng mặc định là Khách lẻ. |
| UI17 | Quản lý đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng | Cho phép truy cập Tạo đơn hàng và Tra cứu đơn hàng, xem các đơn gần đây. |
| UI18 | Tạo đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng | Nhập và chọn khách hàng, kiểm tra thông tin và tạo đơn hàng. Sau khi tạo thành công, hiển thị chi tiết đơn vừa tạo |
| UI19 | Chọn sản phẩm | Chủ cửa hàng/ Nhân viên bán hàng | Tìm kiếm, chọn sản phẩm và nhập số lượng để thêm vào đơn hàng đang tạo |
| UI20 | Tra cứu đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng | Hiển thị danh sách, tìm kiếm và chọn lọc đơn hàng; có thao tác xem chi tiết, sửa hoặc xóa đơn đủ điều kiện |
| UI21 | Chi tiết đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng | Xem thông tin chi tiết đơn hàng; có thể xác nhận thanh toán nếu đơn ở trạng thái “Đang xử lý” |
| UI22 | Sửa đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng | Chỉnh sửa thông tin sản phẩm, số lượng của đơn hàng “Đang xử lý” và lưu thay đổi |
| UI23 | Xem số lượng tồn kho | Chủ cửa hàng/Nhân viên bán hàng | Cho phép Chủ cửa hàng/Nhân viên bán hàng xem nhanh số lượng hiện còn của từng sản phẩm trong kho |
| UI24 | Quản lý tồn kho | Chủ cửa hàng/Nhân viên kho | Là màn hình tổng quan phục vụ việc quản lý kho hàng. |
| UI25 | Tra cứu tồn kho | Chủ cửa hàng/Nhân viên bán hàng | Cho phép Chủ cửa hàng/Nhân viên kho tìm kiếm thông tin tồn kho của một sản phẩm. |
| UI26 | Cập nhật tồn kho | Chủ cửa hàng/Nhân viên bán hàng | Cho phép Chủ cửa hàng/Nhân viên kho điều chỉnh số lượng tồn kho. |

*Danh sách use case

| **STT** | **Mã Use case** | **Tên use case** | **Actor** |
| --- | --- | --- | --- |
| 1 | UC_01.1 | Tra cứu sản phẩm | Chủ cửa hàng/Nhân viên bán hàng |
| 2 | UC_01.2 | Thêm sản phẩm | Chủ cửa hàng |
| 3 | UC_01.3 | Sửa sản phẩm | Chủ cửa hàng |
| 4 | UC_01.4 | Xóa sản phẩm | Chủ cửa hàng |
| 5 | UC_02 | Quản lý tài khoản và phân quyền | Chủ cửa hàng |
| 6 | UC_03 | Xem báo cáo doanh thu/lợi nhuận | Chủ cửa hàng |
| 7 | UC_04.1 | Tra cứu khách hàng | Chủ cửa hàng/Nhân viên bán hàng |
| 8 | UC_04.2 | Thêm mới khách hàng | Chủ cửa hàng/Nhân viên bán hàng |
| 9 | UC_04.3 | Sửa thông tin khách hàng | Chủ cửa hàng/Nhân viên bán hàng |
| 10 | UC_04.4 | Thay đổi phân loại khách hàng | Chủ cửa hàng |
| 11 | UC_05 | Xem số lượng tồn kho | Chủ cửa hàng/ Nhân viên bán hàng |
| 12 | UC_06.1 | Tạo đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng |
| 13 | UC_06.2 | Sửa đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng |
| 14 | UC_06.3 | Xóa đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng |
| 15 | UC_06.4 | Tra cứu đơn hàng | Chủ cửa hàng/ Nhân viên bán hàng |
| 16 | UC_06.5 | Xác nhận thanh toán | Chủ cửa hàng/ Nhân viên bán hàng |
| 17 | UC_07.1 | Tra cứu tồn kho | Chủ cửa hàng/Nhân viên kho |
| 18 | UC_07.2 | Cập nhật tồn kho | Chủ cửa hàng/Nhân viên kho |
| 19 | UC_08 | Đăng nhập | Chủ cửa hàng/Nhân viên bán hàng/Nhân viên kho |
| 20 | UC_09 | Đăng xuất | Chủ cửa hàng/ Nhân viên bán hàng/Nhân viên kho |

*Bảng ánh xạ use case-màn hình

| UI\UC | 01.1 | 01.2 | 01.3 | 01.4 | 02 | 03 | 04.1 | 04.2 | 04.3 | 04.4 | 05 | 06.1 | 06.2 | 06.3 | 06.4 | 06.5 | 07.1 | 07.2 | 08 | 09 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UI1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |  |
| UI2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |  |
| UI3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |
| UI4 | x | x | x | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI5 |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI6 |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI7 | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI8 |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI9 |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI10 |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI11 |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| UI12 |  |  |  |  |  |  | x | x |  |  |  |  |  |  |  |  |  |  |  |  |
| UI13 |  |  |  |  |  |  | x |  | x | x |  |  |  |  |  |  |  |  |  |  |
| UI14 |  |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |
| UI15 |  |  |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |
| UI16 |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |
| UI17 |  |  |  |  |  |  |  |  |  |  |  | x |  |  | x |  |  |  |  |  |
| UI18 |  |  |  |  |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |
| UI19 |  |  |  |  |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |
| UI20 |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x |  |  |  |  |  |
| UI21 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x |  |  |  |  |
| UI22 |  |  |  |  |  |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |
| UI23 |  |  |  |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |
| UI24 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x |  |  |
| UI25 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |  |  |  |
| UI26 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |  |  |

## 7.3 Đặc tả giao diện

A1.  Tra cứu sản phẩm (UC_01.1)

A1.1 · Danh sách sản phẩm

Hình 1: Danh sách sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Danh sách sản phẩm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Card | Hiển thị thẻ sản phẩm như hình trên Các thẻ còn lại hiển thị tương tự | Sắp xếp theo sản phẩm mới nhất |
| 9 | Text | Hiển thị mã sản phẩm như hình trên |  |
| 10 | Text | Hiển thị tên sản phẩm như hình trên |  |
| 11 | Button | Hiển thị nút “Xem chi tiết” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Chi tiết sản phẩm |  |
| 12 | Button | Hiển thị nút “Sửa” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Sửa sản phẩm |  |
| 13 | Button | Hiển thị nút “Xóa” Sự kiện: Khi nhấn vào nút sẽ hiển thị hộp thoại xác nhận xóa sản phẩm |  |
| 14 | Icon | Hiển thị icon mũi tên “‹” Sự kiện: Khi nhấn vào icon sẽ chuyển về trang trước |  |
| 15 | Button | Hiển thị số trang như hình trên Sự kiện: Khi nhấn vào số trang sẽ hiển thị danh sách của trang đó |  |
| 16 | Icon | Hiển thị icon mũi tên “›” Sự kiện: Khi nhấn vào icon sẽ chuyển sang trang kế tiếp |  |

 

A1.2 · Kết quả tìm kiếm

Hình 2: Kết quả tìm kiếm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị từ khóa đã nhập như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Kết quả tìm kiếm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Card | Hiển thị thẻ các sản phẩm khớp từ khóa như hình trên |  |
| 9 | Text | Hiển thị mã sản phẩm như hình trên |  |
| 10 | Text | Hiển thị tên sản phẩm như hình trên |  |
| 11 | Button | Hiển thị nút “Xem chi tiết” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Chi tiết sản phẩm |  |
| 12 | Button | Hiển thị nút “Sửa” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Sửa sản phẩm |  |
| 13 | Button | Hiển thị nút “Xóa” Sự kiện: Khi nhấn vào nút sẽ hiển thị hộp thoại xác nhận xóa sản phẩm |  |
| 14 | Icon | Hiển thị icon mũi tên “‹” Sự kiện: Khi nhấn vào icon sẽ chuyển về trang trước |  |
| 15 | Button | Hiển thị số trang như hình trên Sự kiện: Khi nhấn vào số trang sẽ hiển thị danh sách của trang đó |  |
| 16 | Icon | Hiển thị icon mũi tên “›” Sự kiện: Khi nhấn vào icon sẽ chuyển sang trang kế tiếp |  |

 

A1.3 · Không tìm thấy sản phẩm

Hình 3: Không tìm thấy sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị từ khóa đã nhập như hình trên Sự kiện: nhập lại tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Text | Hiển thị thông báo “Không tìm thấy sản phẩm phù hợp!” như hình trên |  |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 7 | Text | Hiển thị cứng “Kết quả tìm kiếm” như hình trên |  |
| 8 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |

 

A1.4 · Không tải được danh sách

Hình 4: Không tải được danh sách

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Danh sách sản phẩm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Text | Hiển thị thông báo “Có lỗi xảy ra!” như hình trên |  |

 

A1.5 · Chi tiết sản phẩm (Chủ cửa hàng)

Hình 5: Chi tiết sản phẩm (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Chi tiết sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Thông tin sản phẩm” như hình trên |  |
| 4 | Text | Hiển thị cứng “Mã sản phẩm” và hiển thị mã sản phẩm như hình trên |  |
| 5 | Text | Hiển thị cứng “Tên sản phẩm” và hiển thị tên sản phẩm như hình trên |  |
| 6 | Text | Hiển thị cứng “Đơn vị tính” và hiển thị đơn vị tính như hình trên |  |
| 7 | Text | Hiển thị cứng “Giá nhập” và hiển thị giá như hình trên | Chỉ Chủ cửa hàng được xem |
| 8 | Text | Hiển thị cứng “Giá bán lẻ” và hiển thị giá như hình trên |  |
| 9 | Text | Hiển thị cứng “Giá bán sỉ” và hiển thị giá như hình trên |  |
| 10 | Text | Hiển thị cứng “Giá lẻ KH thân thiết” và hiển thị giá như hình trên |  |
| 11 | Text | Hiển thị cứng “Giá sỉ KH thân thiết” và hiển thị giá như hình trên |  |
| 12 | Text | Hiển thị cứng “Số lượng đạt mức sỉ” và hiển thị số lượng đạt mức sỉ như hình trên |  |
| 13 | Text | Hiển thị cứng “Trạng thái” và hiển thị trạng thái kinh doanh như hình trên |  |

 A1.6 · Danh sách sản phẩm (Nhân viên)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu (3 gạch ngang). Sự kiện: khi nhấn vào icon, hệ thống mở thanh menu điều hướng. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khối tìm kiếm “Tìm kiếm sản phẩm”. |  |
| 4 | InputText | Hiển thị ô trống như hình trên. Sự kiện: nhập tên sản phẩm cần tìm. | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm”. Sự kiện: khi nhấn nút, hệ thống tìm các sản phẩm có tên khớp với từ khóa đã nhập và hiển thị danh sách kết quả. |  |
| 6 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 7 | Card | Thẻ sản phẩm. Các thẻ còn lại hiển thị tương tự. | Sắp xếp theo sản phẩm mới nhất |
| 8 | Text | Hiển thị mã sản phẩm trong nhãn nền vàng. |  |
| 9 | Text | Hiển thị tên sản phẩm. |  |
| 10 | Button | Hiển thị cứng nút “Xem chi tiết”. Sự kiện: khi nhấn nút, hệ thống chuyển đến màn hình Chi tiết sản phẩm của sản phẩm tương ứng. |  |
| 11 | Icon | Hiển thị icon mũi tên “‹”. Sự kiện: khi nhấn, hệ thống chuyển về trang danh sách trước đó. |  |
| 12 | Button | Hiển thị các số trang (1, 2, 3); trang đang xem được tô nền nâu. Sự kiện: khi nhấn vào số trang, hệ thống hiển thị danh sách của trang tương ứng. |  |
| 13 | Icon | Hiển thị icon mũi tên “›”. Sự kiện: khi nhấn, hệ thống chuyển sang trang danh sách kế tiếp. |  |

A1.7 · Chi tiết sản phẩm (Nhân viên)

Hình 6: Chi tiết sản phẩm (Nhân viên)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Chi tiết sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Thông tin sản phẩm” như hình trên |  |
| 4 | Text | Hiển thị cứng “Mã sản phẩm” và hiển thị mã sản phẩm như hình trên |  |
| 5 | Text | Hiển thị cứng “Tên sản phẩm” và hiển thị tên sản phẩm như hình trên |  |
| 6 | Text | Hiển thị cứng “Đơn vị tính” và hiển thị đơn vị tính như hình trên |  |
| 7 | Text | Hiển thị cứng “Giá bán lẻ” và hiển thị giá như hình trên |  |
| 8 | Text | Hiển thị cứng “Giá bán sỉ” và hiển thị giá như hình trên |  |
| 9 | Text | Hiển thị cứng “Giá lẻ KH thân thiết” và hiển thị giá như hình trên |  |
| 10 | Text | Hiển thị cứng “Giá sỉ KH thân thiết” và hiển thị giá như hình trên |  |
| 11 | Text | Hiển thị cứng “Số lượng đạt mức sỉ” và hiển thị số lượng đạt mức sỉ như hình trên |  |
| 12 | Text | Hiển thị cứng “Trạng thái” và hiển thị trạng thái kinh doanh như hình trên |  |

A2 · Thêm sản phẩm (UC_01.2)

A2.1 · Form thêm sản phẩm

Hình 7: Form thêm sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Thêm sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã do hệ thống tự động tạo như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập như hình trên Sự kiện: nhập tên sản phẩm | - Placeholder: VD: Cá chỉ vàng |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập như hình trên Sự kiện: nhập đơn vị tính | - Mặc định: kg |
| 6 | InputText | Hiển thị cứng “Số lượng đạt mức sỉ” và ô nhập như hình trên Sự kiện: nhập số lượng đạt mức sỉ | - Placeholder: VD: 10 |
| 7 | InputText | Hiển thị cứng “Giá nhập” và ô nhập như hình trên Sự kiện: nhập giá nhập | - Placeholder: VD: 230.000 |
| 8 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập như hình trên Sự kiện: nhập giá bán lẻ | - Placeholder: VD: 280.000 |
| 9 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập như hình trên Sự kiện: nhập giá bán sỉ | - Placeholder: VD: 260.000 |
| 10 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá lẻ kh thân thiết | - Placeholder: VD: 270.000 |
| 11 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá sỉ kh thân thiết | - Placeholder: VD: 250.000 |
| 12 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 13 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có sản phẩm đã được thêm | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo thêm sản phẩm thành công |

 

A2.2 · Bỏ trống trường bắt buộc

Hình 8: Bỏ trống trường bắt buộc

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Thêm sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã do hệ thống tự động tạo như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập như hình trên Sự kiện: nhập tên sản phẩm | - Placeholder: VD: Cá chỉ vàng |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập như hình trên Sự kiện: nhập đơn vị tính | - Mặc định: kg |
| 6 | InputText | Hiển thị cứng “Số lượng đạt mức sỉ” và ô nhập như hình trên Sự kiện: nhập số lượng đạt mức sỉ | - Placeholder: VD: 10 |
| 7 | InputText | Hiển thị cứng “Giá nhập” và ô nhập như hình trên Sự kiện: nhập giá nhập | - Placeholder: VD: 230.000 |
| 8 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập như hình trên Sự kiện: nhập giá bán lẻ | - Placeholder: VD: 280.000 |
| 9 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập như hình trên Sự kiện: nhập giá bán sỉ | - Placeholder: VD: 260.000 |
| 10 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá lẻ kh thân thiết | - Placeholder: VD: 270.000 |
| 11 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá sỉ kh thân thiết | - Placeholder: VD: 250.000 |
| 12 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 13 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có sản phẩm đã được thêm | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo thêm sản phẩm thành công |
| 14 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Tên sản phẩm |  |
| 15 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Số lượng đạt mức sỉ |  |
| 16 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Giá nhập |  |
| 17 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Giá bán lẻ |  |
| 18 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Giá bán sỉ |  |
| 19 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Giá lẻ KH thân thiết |  |
| 20 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Giá sỉ KH thân thiết |  |

 

A2.3 · Nhập sai thông tin

Hình 9: Nhập sai thông tin

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Thêm sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã do hệ thống tự động tạo như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập như hình trên Sự kiện: nhập tên sản phẩm | - Placeholder: VD: Cá chỉ vàng |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập như hình trên Sự kiện: nhập đơn vị tính | - Mặc định: kg |
| 6 | InputText | Hiển thị cứng “Số lượng đạt mức sỉ” và ô nhập như hình trên Sự kiện: nhập số lượng đạt mức sỉ | - Placeholder: VD: 10 |
| 7 | InputText | Hiển thị cứng “Giá nhập” và ô nhập như hình trên Sự kiện: nhập giá nhập | - Placeholder: VD: 230.000 |
| 8 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập như hình trên Sự kiện: nhập giá bán lẻ | - Placeholder: VD: 280.000 |
| 9 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập như hình trên Sự kiện: nhập giá bán sỉ | - Placeholder: VD: 260.000 |
| 10 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá lẻ kh thân thiết | - Placeholder: VD: 270.000 |
| 11 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá sỉ kh thân thiết | - Placeholder: VD: 250.000 |
| 12 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 13 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có sản phẩm đã được thêm | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo thêm sản phẩm thành công |
| 14 | Text | Hiển thị cảnh báo “Tên sản phẩm đã tồn tại” bên dưới ô Tên sản phẩm |  |
| 15 | Text | Hiển thị cảnh báo “Số lượng đạt mức sỉ phải lớn hơn 1” bên dưới ô Số lượng đạt mức sỉ |  |
| 16 | Text | Hiển thị cảnh báo “Giá trị phải là số lớn hơn 0” bên dưới ô Giá nhập |  |
| 17 | Text | Hiển thị cảnh báo “Giá trị phải là số lớn hơn 0” bên dưới ô Giá bán lẻ |  |

 

A2.4 · Lỗi kết nối khi lưu

Hình 10: Lỗi kết nối khi lưu

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Thêm sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã do hệ thống tự động tạo như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập như hình trên Sự kiện: nhập tên sản phẩm | - Placeholder: VD: Cá chỉ vàng |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập như hình trên Sự kiện: nhập đơn vị tính | - Mặc định: kg |
| 6 | InputText | Hiển thị cứng “Số lượng đạt mức sỉ” và ô nhập như hình trên Sự kiện: nhập số lượng đạt mức sỉ | - Placeholder: VD: 10 |
| 7 | InputText | Hiển thị cứng “Giá nhập” và ô nhập như hình trên Sự kiện: nhập giá nhập | - Placeholder: VD: 230.000 |
| 8 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập như hình trên Sự kiện: nhập giá bán lẻ | - Placeholder: VD: 280.000 |
| 9 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập như hình trên Sự kiện: nhập giá bán sỉ | - Placeholder: VD: 260.000 |
| 10 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá lẻ kh thân thiết | - Placeholder: VD: 270.000 |
| 11 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập như hình trên Sự kiện: nhập giá sỉ kh thân thiết | - Placeholder: VD: 250.000 |
| 12 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 13 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có sản phẩm đã được thêm | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo thêm sản phẩm thành công |
| 14 | Text | Hiển thị thông báo “Có lỗi xảy ra!” như hình trên |  |

 

A2.5 · Thêm thành công

Hình 11: Thêm thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Danh sách sản phẩm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Card | Hiển thị thẻ sản phẩm vừa thêm như hình trên Các thẻ còn lại hiển thị tương tự |  |
| 9 | Text | Hiển thị mã sản phẩm như hình trên |  |
| 10 | Text | Hiển thị tên sản phẩm như hình trên |  |
| 11 | Button | Hiển thị nút “Xem chi tiết” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Chi tiết sản phẩm |  |
| 12 | Button | Hiển thị nút “Sửa” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Sửa sản phẩm |  |
| 13 | Button | Hiển thị nút “Xóa” Sự kiện: Khi nhấn vào nút sẽ hiển thị hộp thoại xác nhận xóa sản phẩm |  |
| 14 | Icon | Hiển thị icon mũi tên “‹” Sự kiện: Khi nhấn vào icon sẽ chuyển về trang trước |  |
| 15 | Button | Hiển thị số trang như hình trên Sự kiện: Khi nhấn vào số trang sẽ hiển thị danh sách của trang đó |  |
| 16 | Icon | Hiển thị icon mũi tên “›” Sự kiện: Khi nhấn vào icon sẽ chuyển sang trang kế tiếp |  |
| 17 | Text | Hiển thị thông báo “Thêm sản phẩm thành công!” như hình trên |  |

A3 · Sửa sản phẩm (UC_01.3)

A3.1 · Form sửa (nút Lưu vô hiệu)

Hình 12: Form sửa (nút Lưu vô hiệu)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Sửa sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã sản phẩm như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa tên sản phẩm |  |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa đơn vị tính |  |
| 6 | InputText | Hiển thị cứng “Giá nhập” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá nhập |  |
| 7 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán lẻ |  |
| 8 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán sỉ |  |
| 9 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá lẻ kh thân thiết |  |
| 10 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá sỉ kh thân thiết |  |
| 11 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 12 | Button | Hiển thị cứng nút “Lưu” như hình trên | Chưa nhấn được khi chưa thay đổi dữ liệu |

 

A3.2 · Đã chỉnh sửa (nút Lưu bật)

Hình 13: Đã chỉnh sửa (nút Lưu bật)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Sửa sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã sản phẩm như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa tên sản phẩm |  |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa đơn vị tính |  |
| 6 | InputText | Hiển thị cứng “Giá nhập” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá nhập |  |
| 7 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán lẻ |  |
| 8 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán sỉ |  |
| 9 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá lẻ kh thân thiết |  |
| 10 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá sỉ kh thân thiết |  |
| 11 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 12 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có thông tin đã được cập nhật | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo cập nhật thông tin thành công |

 

A3.3 · Nhập sai thông tin

Hình 14: Nhập sai thông tin

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Sửa sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã sản phẩm như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa tên sản phẩm |  |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa đơn vị tính | - Placeholder: Đơn vị tính |
| 6 | InputText | Hiển thị cứng “Giá nhập” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá nhập |  |
| 7 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán lẻ |  |
| 8 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán sỉ |  |
| 9 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá lẻ kh thân thiết |  |
| 10 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá sỉ kh thân thiết |  |
| 11 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 12 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có thông tin đã được cập nhật | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo cập nhật thông tin thành công |
| 13 | Text | Hiển thị cảnh báo “Tên sản phẩm đã tồn tại” bên dưới ô Tên sản phẩm |  |
| 14 | Text | Hiển thị cảnh báo “Không được để trống” bên dưới ô Đơn vị tính |  |
| 15 | Text | Hiển thị cảnh báo “Giá trị phải là số lớn hơn 0” bên dưới ô Giá nhập |  |

 

A3.4 · Lỗi kết nối khi lưu

Hình 15: Lỗi kết nối khi lưu

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên Sự kiện: Khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó |  |
| 2 | Text | Hiển thị cứng tiêu đề “Sửa sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | InputText | Hiển thị cứng “Mã sản phẩm” và mã sản phẩm như hình trên | Chỉ đọc |
| 4 | InputText | Hiển thị cứng “Tên sản phẩm” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa tên sản phẩm |  |
| 5 | InputText | Hiển thị cứng “Đơn vị tính” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa đơn vị tính |  |
| 6 | InputText | Hiển thị cứng “Giá nhập” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá nhập |  |
| 7 | InputText | Hiển thị cứng “Giá bán lẻ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán lẻ |  |
| 8 | InputText | Hiển thị cứng “Giá bán sỉ” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá bán sỉ |  |
| 9 | InputText | Hiển thị cứng “Giá lẻ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá lẻ kh thân thiết |  |
| 10 | InputText | Hiển thị cứng “Giá sỉ KH thân thiết” và ô nhập có dữ liệu hiện tại như hình trên Sự kiện: chỉnh sửa giá sỉ kh thân thiết |  |
| 11 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ quay lại màn hình Quản lý sản phẩm |  |
| 12 | Button | Hiển thị cứng nút “Lưu” Sự kiện: Khi nhấn nút lưu sẽ hiển thị danh sách sản phẩm có thông tin đã được cập nhật | Nếu thông tin sai hoặc bỏ trống các trường bắt buộc thì hiển thị thông báo lỗi Nếu thông tin đúng thì hiển thị thông báo cập nhật thông tin thành công |
| 13 | Text | Hiển thị thông báo “Có lỗi xảy ra!” như hình trên |  |

 

A3.5 · Cập nhật thành công

Hình 16: Cập nhật thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Danh sách sản phẩm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Card | Hiển thị thẻ sản phẩm như hình trên Các thẻ còn lại hiển thị tương tự |  |
| 9 | Text | Hiển thị mã sản phẩm như hình trên |  |
| 10 | Text | Hiển thị tên sản phẩm như hình trên |  |
| 11 | Button | Hiển thị nút “Xem chi tiết” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Chi tiết sản phẩm |  |
| 12 | Button | Hiển thị nút “Sửa” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Sửa sản phẩm |  |
| 13 | Button | Hiển thị nút “Xóa” Sự kiện: Khi nhấn vào nút sẽ hiển thị hộp thoại xác nhận xóa sản phẩm |  |
| 14 | Icon | Hiển thị icon mũi tên “‹” Sự kiện: Khi nhấn vào icon sẽ chuyển về trang trước |  |
| 15 | Button | Hiển thị số trang như hình trên Sự kiện: Khi nhấn vào số trang sẽ hiển thị danh sách của trang đó |  |
| 16 | Icon | Hiển thị icon mũi tên “›” Sự kiện: Khi nhấn vào icon sẽ chuyển sang trang kế tiếp |  |
| 17 | Text | Hiển thị thông báo “Cập nhật thông tin thành công!” như hình trên |  |

A4 · Xóa sản phẩm (UC_01.4)

A4.1 · Xác nhận xóa

Hình 17: Xác nhận xóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Bạn có chắc chắn muốn xóa sản phẩm này?” như hình trên |  |
| 2 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn nút hủy sẽ đóng hộp thoại và quay lại màn hình Quản lý sản phẩm |  |
| 3 | Button | Hiển thị cứng nút “Đồng ý” Sự kiện: Khi nhấn nút đồng ý sẽ xóa sản phẩm và hiển thị danh sách sản phẩm | Nếu sản phẩm đang nằm trong đơn hàng “Đang xử lý” thì hiển thị thông báo không thể xóa Nếu thành công thì hiển thị thông báo xóa sản phẩm thành công |

 

A4.2 · Xóa thành công

Hình 18: Xóa thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Danh sách sản phẩm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Card | Hiển thị thẻ sản phẩm như hình trên Sản phẩm vừa xóa không còn hiển thị trong danh sách |  |
| 9 | Text | Hiển thị mã sản phẩm như hình trên |  |
| 10 | Text | Hiển thị tên sản phẩm như hình trên |  |
| 11 | Button | Hiển thị nút “Xem chi tiết” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Chi tiết sản phẩm |  |
| 12 | Button | Hiển thị nút “Sửa” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Sửa sản phẩm |  |
| 13 | Button | Hiển thị nút “Xóa” Sự kiện: Khi nhấn vào nút sẽ hiển thị hộp thoại xác nhận xóa sản phẩm |  |
| 14 | Icon | Hiển thị icon mũi tên “‹” Sự kiện: Khi nhấn vào icon sẽ chuyển về trang trước |  |
| 15 | Button | Hiển thị số trang như hình trên Sự kiện: Khi nhấn vào số trang sẽ hiển thị danh sách của trang đó |  |
| 16 | Icon | Hiển thị icon mũi tên “›” Sự kiện: Khi nhấn vào icon sẽ chuyển sang trang kế tiếp |  |
| 17 | Text | Hiển thị thông báo “Xóa sản phẩm thành công!” như hình trên |  |

 

A4.3 · Sản phẩm trong đơn “Đang xử lý”

Hình 19: Sản phẩm trong đơn “Đang xử lý”

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon dấu chấm than như hình trên |  |
| 2 | Text | Hiển thị cứng “Không thể xóa sản phẩm đang nằm trong đơn hàng có trạng thái “Đang xử lý”!” như hình trên |  |
| 3 | Button | Hiển thị cứng nút “Đóng” Sự kiện: Khi nhấn nút đóng sẽ đóng hộp thoại và quay lại màn hình Quản lý sản phẩm |  |

 

A4.4 · Lỗi kết nối khi xóa

Hình 20: Lỗi kết nối khi xóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu như hình trên Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý sản phẩm” như hình trên | Tiêu đề màn hình |
| 3 | Text | Hiển thị cứng “Tìm kiếm sản phẩm” như hình trên |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên Sự kiện: nhập tên sản phẩm cần tìm | - Placeholder: Nhập tên sản phẩm |
| 5 | Button | Hiển thị cứng nút “Tìm kiếm” Sự kiện: Khi nhấn nút sẽ hiển thị danh sách sản phẩm có tên khớp với từ khóa |  |
| 6 | Text | Hiển thị cứng “Danh sách sản phẩm” như hình trên |  |
| 7 | Button | Hiển thị nút “+ Thêm sản phẩm” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Thêm sản phẩm |  |
| 8 | Card | Hiển thị thẻ sản phẩm như hình trên Danh sách giữ nguyên |  |
| 9 | Text | Hiển thị mã sản phẩm như hình trên |  |
| 10 | Text | Hiển thị tên sản phẩm như hình trên |  |
| 11 | Button | Hiển thị nút “Xem chi tiết” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Chi tiết sản phẩm |  |
| 12 | Button | Hiển thị nút “Sửa” Sự kiện: Khi nhấn vào nút sẽ hiển thị màn hình Sửa sản phẩm |  |
| 13 | Button | Hiển thị nút “Xóa” Sự kiện: Khi nhấn vào nút sẽ hiển thị hộp thoại xác nhận xóa sản phẩm |  |
| 14 | Icon | Hiển thị icon mũi tên “‹” Sự kiện: Khi nhấn vào icon sẽ chuyển về trang trước |  |
| 15 | Button | Hiển thị số trang như hình trên Sự kiện: Khi nhấn vào số trang sẽ hiển thị danh sách của trang đó |  |
| 16 | Icon | Hiển thị icon mũi tên “›” Sự kiện: Khi nhấn vào icon sẽ chuyển sang trang kế tiếp |  |
| 17 | Text | Hiển thị thông báo “Có lỗi xảy ra!” như hình trên |  |

 

B · Quản lý tài khoản và phân quyền

B1 · Danh sách, thêm và xóa tài khoản

B1.1 · Danh sách tài khoản

Hình 21: Danh sách tài khoản

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Hiển thị cứng icon menu (ba gạch ngang) Sự kiện: khi nhấn vào icon, hệ thống hiển thị danh sách chức năng của hệ thống. |  |
| 2 | Text | Hiển thị cứng “Quản lý tài khoản và phân quyền” |  |
| 3 | Button | Hiển thị cứng nút nền nâu “Thêm tài khoản” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Thêm tài khoản |  |
| 4 | Button | Hiển thị cứng nút nền đỏ “Xóa tài khoản” |  |
| 5 | Text | Hiển thị cứng “Tài khoản nhân viên” |  |
| 6 | Text | Hiển thị số lượng tài khoản đang có trong danh sách |  |
| 7 | List | Hiển thị mỗi tài khoản nhân viên là một thẻ Sự kiện: Khi nhấn vào thẻ sẽ chọn tài khoản đó |  |
| 8 | Icon | Hiển thị cứng ô tròn ở bên trái thẻ; khi thẻ được chọn, ô tròn có chấm nâu ở giữa |  |
| 9 | Text | Hiển thị tên nhân viên (ví dụ: Nguyễn Thị Lan) |  |
| 10 | Text | Hiển thị số điện thoại, cũng là tên đăng nhập (ví dụ: 0912345678) |  |
| 11 | Text | Hiển thị vai trò của tài khoản trong nhãn nền vàng (Nhân viên bán hàng hoặc Nhân viên kho) |  |

 

B1.2 · Thêm tài khoản

Hình 22: Thêm tài khoản

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Thêm tài khoản” |  |
| 2 | Text | Hiển thị cứng “* Thông tin bắt buộc” | Các trường có dấu * là bắt buộc nhập |
| 3 | Text | Hiển thị cứng “Tên đăng nhập *” |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên (có icon điện thoại) Sự kiện: nhập số điện thoại làm tên đăng nhập | Placeholder: Nhập số điện thoại |
| 5 | Text | Hiển thị cứng “Tên đăng nhập là số điện thoại.” | Dòng gợi ý dưới ô nhập |
| 6 | Text | Hiển thị cứng “Mật khẩu *” |  |
| 7 | InputText | Hiển thị cứng ô trống như hình trên (có icon ổ khóa và icon con mắt) Sự kiện: nhập mật khẩu; khi nhấn icon con mắt sẽ ẩn/hiện mật khẩu | Placeholder: Nhập mật khẩu |
| 8 | Text | Hiển thị cứng “Tên nhân viên *” |  |
| 9 | InputText | Hiển thị cứng ô trống như hình trên (có icon người dùng) Sự kiện: nhập tên nhân viên | Placeholder: Nhập tên nhân viên |
| 10 | Text | Hiển thị cứng “Vai trò *” |  |
| 11 | Radio | Hiển thị cứng lựa chọn “ Nhân viên bán hàng” | Chỉ chọn được một vai trò |
| 12 | Radio | Hiển thị cứng lựa chọn “Nhân viên kho” |  |
| 13 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn sẽ hủy việc thêm và quay về màn hình (H1) |  |
| 14 | Button | Hiển thị cứng nút nền nâu “Lưu” Sự kiện: Khi nhấn sẽ kiểm tra thông tin |  |

 

B1.3 · Lỗi bỏ trống

Hình 23: Lỗi bỏ trống

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập có viền đỏ khi để trống |  |
| 2 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 3 | InputText | Ô mật khẩu có viền đỏ khi để trống |  |
| 4 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 5 | InputText | Ô tên nhân viên có viền đỏ khi để trống |  |
| 6 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 7 | Radio | Hai lựa chọn vai trò có viền đỏ khi chưa chọn vai trò |  |
| 8 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |

 

B1.4 · Trùng tên đăng nhập

Hình 24: Trùng tên đăng nhập

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập hiển thị giá trị đã nhập (ví dụ: 0912345678), viền đỏ | Viền đỏ khi tên đăng nhập trùng |
| 2 | Text | Hiển thị cứng “Tên đăng nhập đã tồn tại” (kèm icon cảnh báo, chữ đỏ) |  |
| 3 | InputText | Ô mật khẩu hiển thị nội dung đã nhập dưới dạng dấu chấm |  |
| 4 | InputText | Ô tên nhân viên hiển thị tên đã nhập (ví dụ: Phạm Hoàng An) |  |
| 5 | Radio | Lựa chọn vai trò đã chọn (ví dụ: “Nhân viên kho”): ô tròn có chấm nâu, thẻ nền vàng, viền nâu |  |

 

B1.5 · Lỗi lưu tài khoản

Hình 25: Lỗi lưu tài khoản

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng thông báo nền đỏ “Có lỗi xảy ra!” (kèm icon cảnh báo) ở cuối màn hình | Hiển thị khi lưu tài khoản không thành công; các trường vẫn giữ nội dung đã nhập |

 

B1.6 · Thêm thành công

Hình 26: Thêm thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Số lượng tài khoản tăng lên sau khi thêm (ví dụ: “4 tài khoản”) |  |
| 2 | List | Tài khoản vừa thêm xuất hiện ở cuối danh sách (ví dụ: Phạm Hoàng An – 0934567890 – Nhân viên kho) |  |
| 3 | Text | Hiển thị thông báo nền vàng nhạt “Cập nhật thành công!” (kèm icon dấu tích) ở cuối màn hình |  |

 

B1.7 · Chọn xóa tài khoản (tiếp tục từ B1.1)

Hình 27: Chọn xóa tài khoản (tiếp tục từ B1.1)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Nút “Thêm tài khoản” chuyển sang màu xám và không nhấn được khi đã chọn một tài khoản |  |
| 2 | List | Thẻ tài khoản được chọn có nền vàng |  |
| 3 | Icon | Ô tròn của tài khoản được chọn có chấm nâu ở giữa Sau đó bấm nút xóa tài khoản |  |

 

B1.8 · Hộp thoại xác nhận xóa

Hình 28: Hộp thoại xác nhận xóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Dialog | Hộp thoại xác nhận hiển thị giữa màn hình, nền phía sau bị làm mờ |  |
| 2 | Text | Hiển thị cứng “Bạn có chắc muốn xóa tài khoản này ?” |  |
| 3 | Text | Khung nền vàng nhạt hiển thị tên và số điện thoại của tài khoản đã chọn (ví dụ: Trần Văn Minh – 0987654321) |  |
| 4 | Text | Hiển thị cứng “Tài khoản bị xóa không đăng nhập được. Dữ liệu đơn hàng và lịch sử vẫn được giữ nguyên.” |  |
| 5 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn sẽ đóng hộp thoại và không xóa tài khoản |  |
| 6 | Button | Hiển thị cứng nút  “Xác nhận” Sự kiện: Khi nhấn sẽ xóa tài khoản, đóng hộp thoại và quay về danh sách có thông báo “Cập nhật thành công!” |  |

 

B1.9 · Xóa thành công

Hình 29: Xóa thành công

 

B1.10 · Nhấn nút “Hủy” trên hộp thoại xác nhận xóa

Hình 30: Nhấn nút “Hủy” trên hộp thoại xác nhận xóa

C · Xem báo cáo doanh thu / lợi nhuận

C1 · Báo cáo doanh thu / lợi nhuận (UC_03)

C1.1 · Màn hình bộ lọc báo cáo

Hình 31: Màn hình bộ lọc báo cáo

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu (ba gạch ngang) như hình bên.  - Sự kiện: khi nhấn icon, hệ thống mở menu chức năng. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Báo cáo doanh thu”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung “Bộ lọc báo cáo”. |  |
| 4 | Text | Hiển thị cứng nhãn “Khoảng thời gian”. |  |
| 5 | Button | Hiển thị ba nút chọn “Tuần”, “Tháng”, “Quý”.  - Sự kiện: khi nhấn một nút, hệ thống chọn kỳ báo cáo tương ứng và làm nổi bật nút đang chọn bằng nền nâu. |  |
| 6 | Text | Hiển thị cứng dòng “Hoặc chọn khoảng ngày cụ thể”.  - Sự kiện: khi nhấn vào dòng này, hệ thống chuyển sang lựa chọn “Từ ngày” và “Đến ngày”. |  |
| 7 | Text | Hiển thị cứng nhãn “Sản phẩm”. |  |
| 8 | Select | Hiển thị ô chọn sản phẩm với giá trị mặc định “Tất cả”.  - Sự kiện: khi nhấn ô chọn, hệ thống mở danh sách sản phẩm để người dùng lựa chọn. | Mặc định: Tất cả |
| 9 | Text | Hiển thị cứng nhãn “Nhóm khách hàng”. |  |
| 10 | Select | Hiển thị ô chọn nhóm khách hàng với giá trị mặc định “Tất cả”.  - Sự kiện: khi nhấn ô chọn, hệ thống mở danh sách nhóm khách hàng để người dùng lựa chọn. | Mặc định: Tất cả |
| 11 | Text | Hiển thị cứng dòng hướng dẫn “Chọn điều kiện lọc rồi nhấn ‘Xem báo cáo’”. |  |
| 12 | Button | Hiển thị cứng nút “Hủy”.  - Sự kiện: khi nhấn nút, hệ thống xóa điều kiện lọc đã chọn, khôi phục bộ lọc mặc định và hiển thị thông báo “Hủy thành công”. |  |
| 13 | Button | Hiển thị cứng nút “Xem báo cáo”.  - Sự kiện: khi nhấn nút, hệ thống lọc dữ liệu theo điều kiện đã chọn, tính doanh thu, chi phí nhập và lợi nhuận rồi hiển thị kết quả. |  |

 

C1.2 · Chọn kỳ báo cáo theo tuần

Hình 32: Chọn kỳ báo cáo theo tuần

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Hiển thị nút “Tuần” ở trạng thái đang được chọn (nền nâu) như hình bên.  - Sự kiện: khi nhấn, hệ thống đặt khoảng thời gian báo cáo theo tuần; các điều kiện lọc khác giữ nguyên. | Nền nâu |

 

C1.3 · Chọn kỳ báo cáo theo quý

Hình 33: Chọn kỳ báo cáo theo quý

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Hiển thị nút “Quý” ở trạng thái đang được chọn (nền nâu) như hình bên.  - Sự kiện: khi nhấn, hệ thống đặt khoảng thời gian báo cáo theo quý; các điều kiện lọc khác giữ nguyên. | Nền nâu |

 

C1.4 · Chọn khoảng ngày cụ thể

Hình 34: Chọn khoảng ngày cụ thể

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputDate | Hiển thị ô chọn “Từ ngày” để xác định ngày bắt đầu báo cáo.  - Sự kiện: khi nhấn ô, người dùng có thể chọn hoặc thay đổi ngày bắt đầu. |  |
| 2 | InputDate | Hiển thị ô chọn “Đến ngày” để xác định ngày kết thúc báo cáo.  - Sự kiện: khi nhấn ô, người dùng có thể chọn hoặc thay đổi ngày kết thúc. |  |
| 3 | Text | Hiển thị dòng “← Quay lại chọn theo tuần / tháng / quý”.  - Sự kiện: khi nhấn, hệ thống trở về bộ lọc theo tuần, tháng hoặc quý. |  |

 

C1.5 · Mở danh sách sản phẩm

Hình 35: Mở danh sách sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Dropdown | Hiển thị danh sách sản phẩm gồm “Tất cả”, “Cá đét”, “Cá bò”, “Mực khô” như hình bên.  - Sự kiện: khi nhấn một mục, hệ thống chọn sản phẩm đó làm điều kiện lọc báo cáo. | Mục đang chọn tô vàng |

 

C1.6 · Mở danh sách nhóm khách hàng

Hình 36: Mở danh sách nhóm khách hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Dropdown | Hiển thị danh sách nhóm khách hàng gồm “Tất cả”, “Khách lẻ”, “Khách lẻ thân thiết”, “Khách sỉ”, “Khách sỉ thân thiết” như hình bên.  - Sự kiện: khi nhấn một mục, hệ thống chọn nhóm khách hàng đó làm điều kiện lọc báo cáo. | “Khách sỉ” được tô vàng |

 

C1.7 · Đã chọn đủ điều kiện lọc

Hình 37: Đã chọn đủ điều kiện lọc

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Select | Hiển thị ô chọn sản phẩm với giá trị đã chọn “Cá đét”.  - Sự kiện: khi nhấn ô chọn, hệ thống mở danh sách sản phẩm để thay đổi lựa chọn. |  |
| 2 | Select | Hiển thị ô chọn nhóm khách hàng với giá trị đã chọn “Khách sỉ”.  - Sự kiện: khi nhấn ô chọn, hệ thống mở danh sách nhóm khách hàng để thay đổi lựa chọn. |  |

 

C1.8 · Kết quả báo cáo

Hình 38: Kết quả báo cáo

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị điều kiện áp dụng cho báo cáo: “Tháng 10/2026 · Tất cả sản phẩm · Tất cả nhóm”. |  |
| 2 | Card | Hiển thị thẻ “Doanh thu” với tổng doanh thu 84.500.000 VNĐ như hình bên. | Đơn vị: VNĐ |
| 3 | Card | Hiển thị thẻ “Chi phí nhập” với tổng chi phí nhập 61.200.000 VNĐ như hình bên. | Đơn vị: VNĐ |
| 4 | Card | Hiển thị thẻ “Lợi nhuận” với tổng lợi nhuận 23.300.000 VNĐ như hình bên. | Đơn vị: VNĐ |
| 5 | Text | Hiển thị cứng tiêu đề “Chi tiết lợi nhuận theo nhóm khách hàng / mặt hàng”. |  |
| 6 | Text | Hiển thị cứng dòng “Đơn vị: triệu VNĐ”. |  |
| 7 | Table | Hiển thị hàng tiêu đề bảng gồm các cột “Nhóm / Mặt hàng”, “Doanh thu”, “Chi phí”, “Lợi nhuận”. |  |
| 8 | Row | Hiển thị một khung chung bao toàn bộ 5 dòng dữ liệu chi tiết, từ “Khách lẻ – Cá đét” đến “Khách sỉ – Cá bò”. Mỗi dòng gồm nhóm khách hàng, mặt hàng, doanh thu, chi phí và lợi nhuận tương ứng. | Một khung chung |
| 9 | TableRow | Hiển thị dòng “Tổng cộng” với doanh thu 84,5; chi phí 61,2 và lợi nhuận 23,3 (đơn vị: triệu VNĐ). | Đơn vị: triệu VNĐ |
| 10 | Button | Hiển thị cứng nút “Xuất file Excel”.  - Sự kiện: khi nhấn nút, hệ thống đóng gói dữ liệu báo cáo và xuất thành file Excel. |  |

 

C1.9 · Xuất file Excel thành công

Hình 39: Xuất file Excel thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Toast | Hiển thị thông báo “Xuất file thành công” sau khi hệ thống xuất dữ liệu báo cáo ra file Excel. |  |

 

C1.10 · Không có dữ liệu giao dịch

Hình 40: Không có dữ liệu giao dịch

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị ba thẻ “Doanh thu”, “Chi phí nhập”, “Lợi nhuận” với giá trị đều bằng 0 VNĐ khi không có dữ liệu trong kỳ báo cáo. |  |
| 2 | TableRow | Hiển thị dòng “Tổng cộng” với ba giá trị doanh thu, chi phí và lợi nhuận đều bằng 0. |  |
| 3 | Toast | Hiển thị thông báo “Không có dữ liệu giao dịch trong khoảng thời gian này” khi không tìm thấy dữ liệu theo điều kiện lọc. | Nền đỏ |

 

C1.11 · Hủy bộ lọc thành công

Hình 41: Hủy bộ lọc thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Toast | Hiển thị thông báo “Hủy thành công” sau khi hệ thống xóa các điều kiện lọc đã chọn và trở về trạng thái bộ lọc mặc định. |  |

 

D · Quản lý khách hàng

D1 · Tra cứu khách hàng (UC_04.1)

D1.1 · Danh sách khách hàng (Chủ cửa hàng)

Hình 42: Danh sách khách hàng (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên hoặc số điện thoại |
| 5 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 6 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 7 | Text | Text “Danh sách khách hàng” |  |
| 8 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |
| 9 | Card | Thẻ khách hàng (các thẻ khác tương tự) | Sắp xếp theo tên |
| 10 | Text | Tên khách hàng |  |
| 11 | Text | Nhóm khách hàng |  |
| 12 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 13 | Button | Nút “Xem chi tiết” | Nhấn: mở Chi tiết khách hàng |
| 14 | Icon | Icon “‹” | Nhấn: trang trước |
| 15 | Button | Số trang | Nhấn: chuyển trang |
| 16 | Icon | Icon “›” | Nhấn: trang kế |

D1.2 · Nhập từ khóa tìm theo tên (Chủ cửa hàng)

Hình 43: Nhập từ khóa tìm theo tên (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Từ khóa “Nguyễn” | Placeholder: Nhập tên hoặc số điện thoại |

D1.3 · Nhập từ khóa tìm theo số điện thoại (Chủ cửa hàng)

Hình 44: Nhập từ khóa tìm theo số điện thoại (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Từ khóa “0987654321” | Placeholder: Nhập tên hoặc số điện thoại |

D1.4 · Chọn bộ lọc nhóm khách hàng (Chủ cửa hàng)

Hình 45: Chọn bộ lọc nhóm khách hàng (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Dropdown | Danh sách nhóm | Nhấn: chọn nhóm |

D1.5 · Kết quả tìm theo tên (Chủ cửa hàng)

Hình 46: Kết quả tìm theo tên (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Text “Kết quả tìm kiếm” |  |

D1.6 · Kết quả tìm theo số điện thoại (Chủ cửa hàng)

Hình 47: Kết quả tìm theo số điện thoại (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Tên khách hàng |  |

D1.7 · Kết quả lọc theo nhóm khách hàng (Chủ cửa hàng)

Hình 48: Kết quả lọc theo nhóm khách hàng (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Tên khách hàng |  |
| 2 | Text | Nhóm khách hàng |  |

D1.8 · Không tìm thấy khách hàng (Chủ cửa hàng)

Hình 49: Không tìm thấy khách hàng (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Từ khóa “xyz” | Placeholder: Nhập tên hoặc số điện thoại |
| 5 | Text | Cảnh báo “Không tìm thấy khách hàng phù hợp!” |  |
| 6 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 7 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 8 | Text | Text “Kết quả tìm kiếm” |  |
| 9 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |

D1.9 · Không tải được dữ liệu khách hàng (Chủ cửa hàng)

Hình 50: Không tải được dữ liệu khách hàng (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên hoặc số điện thoại |
| 5 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 6 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 7 | Text | Text “Danh sách khách hàng” |  |
| 8 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |
| 9 | Thông báo | Thông báo “Có lỗi xảy ra!” |  |

D1.10 · Lỗi khi tìm kiếm (Chủ cửa hàng)

Hình 51: Lỗi khi tìm kiếm (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Từ khóa “Nguyễn” | Placeholder: Nhập tên hoặc số điện thoại |
| 2 | Text | Text “Kết quả tìm kiếm” |  |
| 3 | Thông báo | Thông báo “Có lỗi xảy ra!” |  |

D1.11 · Chi tiết khách hàng (Chủ cửa hàng)

Hình 52: Chi tiết khách hàng (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 6 | Text | Địa chỉ |  |
| 7 | Text | Ghi chú |  |
| 8 | Text | Nhóm khách hàng |  |
| 9 | Text | Tổng số đơn |  |
| 10 | Text | Tổng doanh thu |  |
| 11 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |
| 12 | Button | Nút “Thay đổi phân loại” | Nhấn: mở hộp thoại. Chỉ Chủ cửa hàng thấy |

D1.12 · Danh sách khách hàng (Nhân viên bán hàng)

Hình 53: Danh sách khách hàng (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên khách hàng |
| 5 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 6 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 7 | Text | Text “Danh sách khách hàng” |  |
| 8 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |
| 9 | Card | Thẻ khách hàng (các thẻ khác tương tự) | Sắp xếp theo tên |
| 10 | Text | Tên khách hàng |  |
| 11 | Text | Nhóm khách hàng |  |
| 12 | Button | Nút “Xem chi tiết” | Nhấn: mở Chi tiết khách hàng |
| 13 | Icon | Icon “‹” | Nhấn: trang trước |
| 14 | Button | Số trang | Nhấn: chuyển trang |
| 15 | Icon | Icon “›” | Nhấn: trang kế |

D1.13 · Nhập từ khóa tìm theo tên (Nhân viên bán hàng)

Hình 54: Nhập từ khóa tìm theo tên (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Từ khóa “Bình” | Placeholder: Nhập tên khách hàng |

D1.14 · Kết quả tìm theo tên (Nhân viên bán hàng)

Hình 55: Kết quả tìm theo tên (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Text “Kết quả tìm kiếm” |  |
| 2 | Text | Tên khách hàng |  |

D1.15 · Không tìm thấy khách hàng (Nhân viên bán hàng)

Hình 56: Không tìm thấy khách hàng (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Từ khóa “xyz” | Placeholder: Nhập tên khách hàng |
| 5 | Text | Cảnh báo “Không tìm thấy khách hàng phù hợp!” |  |
| 6 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 7 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 8 | Text | Text “Kết quả tìm kiếm” |  |
| 9 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |

D1.16 · Không tải được dữ liệu khách hàng (Nhân viên bán hàng)

Hình 57: Không tải được dữ liệu khách hàng (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên khách hàng |
| 5 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 6 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 7 | Text | Text “Danh sách khách hàng” |  |
| 8 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |
| 9 | Thông báo | Thông báo “Có lỗi xảy ra!” |  |

D1.17 · Lỗi khi tìm kiếm (Nhân viên bán hàng)

Hình 58: Lỗi khi tìm kiếm (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Từ khóa “Bình” | Placeholder: Nhập tên khách hàng |
| 2 | Text | Text “Kết quả tìm kiếm” |  |
| 3 | Thông báo | Thông báo “Có lỗi xảy ra!” |  |

D1.18 · Chi tiết khách hàng (Nhân viên bán hàng)

Hình 59: Chi tiết khách hàng (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” | Nhân viên không thấy SĐT, tổng đơn, doanh thu |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Địa chỉ |  |
| 6 | Text | Ghi chú |  |
| 7 | Text | Nhóm khách hàng |  |
| 8 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |

D2 · Thêm mới khách hàng (UC_04.2)

D2.1 · Form thêm khách hàng

Hình 60: Form thêm khách hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Thêm khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Ô “Tên khách hàng” (bắt buộc) | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Ô “Số điện thoại” (bắt buộc) | Placeholder: Nhập số điện thoại |
| 6 | InputText | Ô “Địa chỉ” | Placeholder: Nhập địa chỉ |
| 7 | InputText | Ô “Ghi chú” | Placeholder: Nhập ghi chú (nếu cần) |
| 8 | InputText | Nhóm “Khách lẻ” (chỉ đọc) | Mặc định “Khách lẻ” |
| 9 | Button | Nút “Hủy” | Nhấn: đóng form, không lưu |
| 10 | Button | Nút “Lưu” | Nhấn: lưu khách hàng mới |

D2.2 · Nhập đầy đủ thông tin

Hình 61: Nhập đầy đủ thông tin

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Tên khách hàng: “Nguyễn Thị Lan” | Placeholder: Nhập tên khách hàng |
| 2 | InputText | Số điện thoại: “0901234567” | Placeholder: Nhập số điện thoại |
| 3 | InputText | Địa chỉ: “45 Lý Thường Kiệt, Hà Nội” | Placeholder: Nhập địa chỉ |
| 4 | InputText | Ghi chú: “Khách quen của chợ” | Placeholder: Nhập ghi chú (nếu cần) |

D2.3 · Bỏ trống tên khách hàng

Hình 62: Bỏ trống tên khách hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Thêm khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Ô “Tên khách hàng” (bắt buộc) | Placeholder: Nhập tên khách hàng |
| 5 | Text | Cảnh báo “Không được để trống” |  |
| 6 | InputText | Số điện thoại: “0901234567” | Placeholder: Nhập số điện thoại |
| 7 | InputText | Địa chỉ: “45 Lý Thường Kiệt, Hà Nội” | Placeholder: Nhập địa chỉ |
| 8 | InputText | Ghi chú: “Khách quen của chợ” | Placeholder: Nhập ghi chú (nếu cần) |
| 9 | InputText | Nhóm “Khách lẻ” (chỉ đọc) | Mặc định “Khách lẻ” |
| 10 | Button | Nút “Hủy” | Nhấn: đóng form, không lưu |
| 11 | Button | Nút “Lưu” | Nhấn: lưu khách hàng mới |

D2.4 · Bỏ trống số điện thoại

Hình 63: Bỏ trống số điện thoại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Tên khách hàng: “Nguyễn Thị Lan” | Placeholder: Nhập tên khách hàng |
| 2 | InputText | Ô “Số điện thoại” (bắt buộc) | Placeholder: Nhập số điện thoại |
| 3 | Text | Cảnh báo “Không được để trống” |  |

D2.5 · Bỏ trống tên và số điện thoại

Hình 64: Bỏ trống tên và số điện thoại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Thêm khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Ô “Tên khách hàng” (bắt buộc) | Placeholder: Nhập tên khách hàng |
| 5 | Text | Cảnh báo “Không được để trống” |  |
| 6 | InputText | Ô “Số điện thoại” (bắt buộc) | Placeholder: Nhập số điện thoại |
| 7 | Text | Cảnh báo “Không được để trống” |  |
| 8 | InputText | Địa chỉ: “45 Lý Thường Kiệt, Hà Nội” | Placeholder: Nhập địa chỉ |
| 9 | InputText | Ghi chú: “Khách quen của chợ” | Placeholder: Nhập ghi chú (nếu cần) |
| 10 | InputText | Nhóm “Khách lẻ” (chỉ đọc) | Mặc định “Khách lẻ” |
| 11 | Button | Nút “Hủy” | Nhấn: đóng form, không lưu |
| 12 | Button | Nút “Lưu” | Nhấn: lưu khách hàng mới |

D2.6 · Số điện thoại không đủ 10 chữ số

Hình 65: Số điện thoại không đủ 10 chữ số

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Thêm khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Tên khách hàng: “Nguyễn Thị Lan” | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Số điện thoại: “09012345” | Placeholder: Nhập số điện thoại |
| 6 | Text | Cảnh báo “Số điện thoại phải đủ 10 chữ số và chưa từng tồn tại trên hệ thống” |  |
| 7 | InputText | Địa chỉ: “45 Lý Thường Kiệt, Hà Nội” | Placeholder: Nhập địa chỉ |
| 8 | InputText | Ghi chú: “Khách quen của chợ” | Placeholder: Nhập ghi chú (nếu cần) |
| 9 | InputText | Nhóm “Khách lẻ” (chỉ đọc) | Mặc định “Khách lẻ” |
| 10 | Button | Nút “Hủy” | Nhấn: đóng form, không lưu |
| 11 | Button | Nút “Lưu” | Nhấn: lưu khách hàng mới |

D2.7 · Số điện thoại đã tồn tại

Hình 66: Số điện thoại đã tồn tại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Số điện thoại: “0987654321” | Placeholder: Nhập số điện thoại |

D2.8 · Thêm thành công (Chủ cửa hàng)

Hình 67: Thêm thành công (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên hoặc số điện thoại |
| 5 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 6 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 7 | Text | Text “Danh sách khách hàng” |  |
| 8 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |
| 9 | Card | Thẻ khách hàng (các thẻ khác tương tự) | Sắp xếp theo tên |
| 10 | Text | Tên khách hàng |  |
| 11 | Text | Nhóm khách hàng |  |
| 12 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 13 | Button | Nút “Xem chi tiết” | Nhấn: mở Chi tiết khách hàng |
| 14 | Icon | Icon “‹” | Nhấn: trang trước |
| 15 | Button | Số trang | Nhấn: chuyển trang |
| 16 | Icon | Icon “›” | Nhấn: trang kế |
| 17 | Thông báo | Thông báo “Thêm khách hàng thành công” |  |

D2.9 · Thêm thành công (Nhân viên bán hàng)

Hình 68: Thêm thành công (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên khách hàng |
| 2 | Card | Thẻ khách hàng (các thẻ khác tương tự) | Sắp xếp theo tên |
| 3 | Button | Nút “Xem chi tiết” | Nhấn: mở Chi tiết khách hàng |
| 4 | Icon | Icon “‹” | Nhấn: trang trước |
| 5 | Button | Số trang | Nhấn: chuyển trang |
| 6 | Icon | Icon “›” | Nhấn: trang kế |

D2.10 · Nhấn nút “Hủy” trên form thêm

Hình 69: Nhấn nút “Hủy” trên form thêm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Thêm khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Tên khách hàng: “Nguyễn Thị Lan” | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Số điện thoại: “0901234567” | Placeholder: Nhập số điện thoại |
| 6 | InputText | Địa chỉ: “45 Lý Thường Kiệt, Hà Nội” | Placeholder: Nhập địa chỉ |
| 7 | InputText | Ghi chú: “Khách quen của chợ” | Placeholder: Nhập ghi chú (nếu cần) |
| 8 | InputText | Nhóm “Khách lẻ” (chỉ đọc) | Mặc định “Khách lẻ” |
| 9 | Button | Nút “Hủy” (đang nhấn) | Nhấn: đóng form, không lưu |
| 10 | Button | Nút “Lưu” | Nhấn: lưu khách hàng mới |

D2.11 · Quay lại danh sách sau khi hủy

Hình 70: Quay lại danh sách sau khi hủy

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon menu | Nhấn: mở menu |
| 2 | Text | Tiêu đề “Quản lý khách hàng” |  |
| 3 | Text | Text “Tìm kiếm khách hàng” |  |
| 4 | InputText | Ô nhập từ khóa | Placeholder: Nhập tên hoặc số điện thoại |
| 5 | Dropdown | Ô lọc nhóm, mặc định “Tất cả nhóm” | Nhấn: chọn nhóm |
| 6 | Button | Nút “Tìm kiếm” | Nhấn: tìm kiếm |
| 7 | Text | Text “Danh sách khách hàng” |  |
| 8 | Button | Nút “+ Thêm khách hàng” | Nhấn: mở màn hình Thêm khách hàng |
| 9 | Card | Thẻ khách hàng (các thẻ khác tương tự) | Sắp xếp theo tên |
| 10 | Text | Tên khách hàng |  |
| 11 | Text | Nhóm khách hàng |  |
| 12 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 13 | Button | Nút “Xem chi tiết” | Nhấn: mở Chi tiết khách hàng |
| 14 | Icon | Icon “‹” | Nhấn: trang trước |
| 15 | Button | Số trang | Nhấn: chuyển trang |
| 16 | Icon | Icon “›” | Nhấn: trang kế |

D3 · Sửa thông tin khách hàng (UC_04.3)

D3.1 · Form sửa thông tin (Chủ cửa hàng)

Hình 71: Form sửa thông tin (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Tên khách hàng: “Trần Thị Bình” | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Số điện thoại: “0987654321” | Placeholder: Nhập số điện thoại |
| 6 | InputText | Địa chỉ: “25 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 7 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 8 | Button | Nút “Hủy” | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 9 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.2 · Form sửa thông tin (Nhân viên bán hàng)

Hình 72: Form sửa thông tin (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Số điện thoại ẩn toàn bộ, bị khóa | Chỉ Chủ cửa hàng xem và sửa |
| 2 | InputText | Địa chỉ: “25 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 3 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |

D3.3 · Chủ cửa hàng bỏ trống tên

Hình 73: Chủ cửa hàng bỏ trống tên

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Ô “Tên khách hàng” (bắt buộc) | Placeholder: Nhập tên khách hàng |
| 5 | Text | Cảnh báo “Không được để trống” |  |
| 6 | InputText | Số điện thoại: “0987654321” | Placeholder: Nhập số điện thoại |
| 7 | InputText | Địa chỉ: “25 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 8 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 9 | Button | Nút “Hủy” | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 10 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.4 · Chủ cửa hàng bỏ trống số điện thoại

Hình 74: Chủ cửa hàng bỏ trống số điện thoại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Tên khách hàng: “Trần Thị Bình” | Placeholder: Nhập tên khách hàng |
| 2 | InputText | Ô “Số điện thoại” (bắt buộc) | Placeholder: Nhập số điện thoại |
| 3 | Text | Cảnh báo “Không được để trống” |  |

D3.5 · Chủ cửa hàng bỏ trống tên và số điện thoại

Hình 75: Chủ cửa hàng bỏ trống tên và số điện thoại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Ô “Tên khách hàng” (bắt buộc) | Placeholder: Nhập tên khách hàng |
| 5 | Text | Cảnh báo “Không được để trống” |  |
| 6 | InputText | Ô “Số điện thoại” (bắt buộc) | Placeholder: Nhập số điện thoại |
| 7 | Text | Cảnh báo “Không được để trống” |  |
| 8 | InputText | Địa chỉ: “25 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 9 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 10 | Button | Nút “Hủy” | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 11 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.6 · Chủ cửa hàng nhập số điện thoại không hợp lệ

Hình 76: Chủ cửa hàng nhập số điện thoại không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Tên khách hàng: “Trần Thị Bình” | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Số điện thoại: “098765” | Placeholder: Nhập số điện thoại |
| 6 | Text | Cảnh báo “Số điện thoại phải đủ 10 chữ số” |  |
| 7 | InputText | Địa chỉ: “25 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 8 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 9 | Button | Nút “Hủy” | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 10 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.7 · Chủ cửa hàng nhập số điện thoại bị trùng

Hình 77: Chủ cửa hàng nhập số điện thoại bị trùng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Số điện thoại: “0912345678” | Placeholder: Nhập số điện thoại |
| 2 | Text | Cảnh báo “Số điện thoại này đã tồn tại” |  |

D3.8 · Nhân viên bỏ trống tên

Hình 78: Nhân viên bỏ trống tên

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Ô “Tên khách hàng” (bắt buộc) | Placeholder: Nhập tên khách hàng |
| 5 | Text | Cảnh báo “Không được để trống” |  |
| 6 | InputText | Số điện thoại ẩn toàn bộ, bị khóa | Chỉ Chủ cửa hàng xem và sửa |
| 7 | InputText | Địa chỉ: “25 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 8 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 9 | Button | Nút “Hủy” | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 10 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.9 · Cập nhật thành công (Chủ cửa hàng)

Hình 79: Cập nhật thành công (Chủ cửa hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 6 | Text | Địa chỉ |  |
| 7 | Text | Ghi chú |  |
| 8 | Text | Nhóm khách hàng |  |
| 9 | Text | Tổng số đơn |  |
| 10 | Text | Tổng doanh thu |  |
| 11 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |
| 12 | Button | Nút “Thay đổi phân loại” | Nhấn: mở hộp thoại. Chỉ Chủ cửa hàng thấy |
| 13 | Thông báo | Thông báo “Cập nhật thông tin khách hàng thành công” |  |

D3.10 · Cập nhật thành công (Nhân viên bán hàng)

Hình 80: Cập nhật thành công (Nhân viên bán hàng)

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” | Nhân viên không thấy SĐT, tổng đơn, doanh thu |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Địa chỉ |  |
| 6 | Text | Ghi chú |  |
| 7 | Text | Nhóm khách hàng |  |
| 8 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |
| 9 | Thông báo | Thông báo “Cập nhật thông tin khách hàng thành công” |  |

D3.11 · Chủ cửa hàng nhấn nút “Hủy” trên form sửa

Hình 81: Chủ cửa hàng nhấn nút “Hủy” trên form sửa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Tên khách hàng: “Trần Thị Bình Lan” | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Số điện thoại: “0987654321” | Placeholder: Nhập số điện thoại |
| 6 | InputText | Địa chỉ: “30 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 7 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 8 | Button | Nút “Hủy” (đang nhấn) | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 9 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.12 · Chủ cửa hàng quay lại chi tiết sau khi hủy

Hình 82: Chủ cửa hàng quay lại chi tiết sau khi hủy

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 6 | Text | Địa chỉ |  |
| 7 | Text | Ghi chú |  |
| 8 | Text | Nhóm khách hàng |  |
| 9 | Text | Tổng số đơn |  |
| 10 | Text | Tổng doanh thu |  |
| 11 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |
| 12 | Button | Nút “Thay đổi phân loại” | Nhấn: mở hộp thoại. Chỉ Chủ cửa hàng thấy |

D3.13 · Nhân viên nhấn nút “Hủy” trên form sửa

Hình 83: Nhân viên nhấn nút “Hủy” trên form sửa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Sửa thông tin khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | InputText | Tên khách hàng: “Trần Thị Bình Lan” | Placeholder: Nhập tên khách hàng |
| 5 | InputText | Số điện thoại ẩn toàn bộ, bị khóa | Chỉ Chủ cửa hàng xem và sửa |
| 6 | InputText | Địa chỉ: “30 Hàng Bạc, Hoàn Kiếm, Hà Nội” | Placeholder: Nhập địa chỉ |
| 7 | InputText | Ghi chú: “Hay lấy hàng sáng thứ 7” | Placeholder: Nhập ghi chú (nếu cần) |
| 8 | Button | Nút “Hủy” (đang nhấn) | Nhấn: đóng form, giữ nguyên thông tin cũ |
| 9 | Button | Nút “Lưu” | Nhấn: lưu thay đổi |

D3.14 · Nhân viên quay lại chi tiết sau khi hủy

Hình 84: Nhân viên quay lại chi tiết sau khi hủy

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” | Nhân viên không thấy SĐT, tổng đơn, doanh thu |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Địa chỉ |  |
| 6 | Text | Ghi chú |  |
| 7 | Text | Nhóm khách hàng |  |
| 8 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |

D4 · Thay đổi phân loại khách hàng (UC_04.4)

D4.1 · Hộp thoại thay đổi phân loại

Hình 85: Hộp thoại thay đổi phân loại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Tiêu đề hộp thoại “Thay đổi phân loại” |  |
| 2 | Text | Tên khách hàng |  |
| 3 | Text | Phân loại cũ, Tổng số đơn, Tổng doanh số |  |
| 4 | Text | Text “Chọn phân loại mới” |  |
| 5 | Radio | Danh sách 4 phân loại, đang chọn “Khách lẻ” | Nhấn: chọn phân loại mới |
| 6 | Button | Nút “Hủy” | Nhấn: đóng hộp thoại, giữ nguyên nhóm cũ |
| 7 | Button | Nút “Xác nhận” (vô hiệu) | Nhấn: lưu nhóm mới |

D4.2 · Chọn phân loại “Khách lẻ thân thiết”

Hình 86: Chọn phân loại “Khách lẻ thân thiết”

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Radio | Danh sách 4 phân loại, đang chọn “Khách lẻ thân thiết” | Nhấn: chọn phân loại mới |
| 2 | Button | Nút “Xác nhận” (kích hoạt) | Nhấn: lưu nhóm mới |

D4.3 · Chọn phân loại “Khách sỉ”

Hình 87: Chọn phân loại “Khách sỉ”

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Radio | Danh sách 4 phân loại, đang chọn “Khách sỉ” | Nhấn: chọn phân loại mới |

D4.4 · Thay đổi phân loại thành công

Hình 88: Thay đổi phân loại thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 6 | Text | Địa chỉ |  |
| 7 | Text | Ghi chú |  |
| 8 | Text | Nhóm khách hàng |  |
| 9 | Text | Tổng số đơn |  |
| 10 | Text | Tổng doanh thu |  |
| 11 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |
| 12 | Button | Nút “Thay đổi phân loại” | Nhấn: mở hộp thoại. Chỉ Chủ cửa hàng thấy |
| 13 | Thông báo | Thông báo “Thay đổi phân loại khách hàng thành công” |  |

D4.5 · Thay đổi phân loại thất bại

Hình 89: Thay đổi phân loại thất bại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Thông báo | Thông báo “Thay đổi phân loại thất bại!” |  |

D4.6 · Nhấn nút “Hủy” trong hộp thoại

Hình 90: Nhấn nút “Hủy” trong hộp thoại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Tiêu đề hộp thoại “Thay đổi phân loại” |  |
| 2 | Text | Tên khách hàng |  |
| 3 | Text | Phân loại cũ, Tổng số đơn, Tổng doanh số |  |
| 4 | Text | Text “Chọn phân loại mới” |  |
| 5 | Radio | Danh sách 4 phân loại, đang chọn “Khách sỉ” | Nhấn: chọn phân loại mới |
| 6 | Button | Nút “Hủy” (đang nhấn) | Nhấn: đóng hộp thoại, giữ nguyên nhóm cũ |
| 7 | Button | Nút “Xác nhận” (kích hoạt) | Nhấn: lưu nhóm mới |

D4.7 · Đóng hộp thoại, giữ nguyên nhóm cũ

Hình 91: Đóng hộp thoại, giữ nguyên nhóm cũ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Icon quay lại | Nhấn: quay lại |
| 2 | Text | Tiêu đề “Chi tiết khách hàng” |  |
| 3 | Text | Text “Thông tin khách hàng” |  |
| 4 | Text | Tên khách hàng |  |
| 5 | Text | Số điện thoại | Chỉ Chủ cửa hàng thấy |
| 6 | Text | Địa chỉ |  |
| 7 | Text | Ghi chú |  |
| 8 | Text | Nhóm khách hàng |  |
| 9 | Text | Tổng số đơn |  |
| 10 | Text | Tổng doanh thu |  |
| 11 | Button | Nút “Sửa” | Nhấn: mở màn hình Sửa |
| 12 | Button | Nút “Thay đổi phân loại” | Nhấn: mở hộp thoại. Chỉ Chủ cửa hàng thấy |

E · Xem số lượng tồn kho

E1 · Tra cứu số lượng và trạng thái tồn kho

E1.1 · Xem số lượng tồn kho

Hình 92: Màn hình Xem số lượng tồn kho

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm cần tìm kiếm. | Placeholder: Nhập tên sản phẩm |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 7 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |
| 8 | Text | Hiển thị cứng “Nhập tên sản phẩm hoặc nhấn “Xem tất cả”. |  |

E1.2 · Kết quả tìm kiếm — Nhấn xem tất cả

Hình 93: Kết quả tìm kiếm khi nhấn xem tất cả

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm cần tìm kiếm. | Placeholder: Nhập tên sản phẩm |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 7 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |
| 8 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 9 | Card | Hiển thị toàn bộ sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm, trạng thái tồn kho, số lượng và thời gian cập nhật gần nhất. | Mỗi thẻ có cùng cấu trúc; chỉ đánh số thẻ đầu tiên |
| 10 | Text | Hiển thị tên sản phẩm. |  |
| 11 | Tag | Hiển thị trạng thái tồn kho của sản phẩm: “Còn đủ”, “Sắp hết” hoặc “Hết hàng”. | Mỗi trạng thái hiển thị một màu khác nhau |
| 12 | Text | Hiển thị “Số lượng:” kèm số lượng tồn kho và đơn vị tính của sản phẩm (Kg). | Số lượng hiển thị màu đỏ khi trạng thái là “Hết hàng” |
| 13 | Text | Hiển thị “Cập nhật gần nhất:” kèm thời gian cập nhật tồn kho. | Định dạng dd/mm/yyyy hh:mm |

E1.3 · Kết quả tìm kiếm — Nhập từ khóa

Hình 94: Kết quả tìm kiếm khi nhập từ khóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 7 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |
| 8 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 9 | Card | Hiển thị sản phẩm có tên chứa từ khóa đã nhập, gồm tên sản phẩm, trạng thái tồn kho, số lượng và thời gian cập nhật gần nhất. |  |
| 10 | Text | Hiển thị tên sản phẩm. |  |
| 11 | Tag | Hiển thị trạng thái tồn kho của sản phẩm: “Còn đủ”, “Sắp hết” hoặc “Hết hàng”. | Mỗi trạng thái hiển thị một màu khác nhau |
| 12 | Text | Hiển thị “Số lượng:” kèm số lượng tồn kho và đơn vị tính của sản phẩm (Kg). |  |
| 13 | Text | Hiển thị “Cập nhật gần nhất:” kèm thời gian cập nhật tồn kho. | Định dạng dd/mm/yyyy hh:mm |

E1.4 · Lỗi truy vấn mất kết nối

Hình 95: Lỗi truy vấn mất kết nối

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 7 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |
| 8 | Toast | Hiển thị thanh thông báo lỗi màu đỏ ở cuối màn hình. |  |
| 9 | Icon | Hiển thị icon dấu chấm than trong vòng tròn. |  |
| 10 | Text | Hiển thị thông báo “Có lỗi xảy ra!”. |  |

E1.5 · Lỗi để trống từ khóa

Hình 96: Lỗi để trống từ khóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 6 | Text | Hiển thị cảnh báo “Vui lòng nhập từ khóa hoặc nhấn Xem tất cả” bên dưới ô nhập. |  |
| 7 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 8 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |

E1.6 · Lỗi từ khóa không hợp lệ

Hình 97: Lỗi từ khóa không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Text | Hiển thị cảnh báo “Từ khóa không hợp lệ” bên dưới ô nhập. |  |
| 7 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 8 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |

E1.7 · Không tìm thấy sản phẩm

Hình 98: Không tìm thấy sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Xem số lượng tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Xem số lượng tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập. |  |
| 7 | Button | Hiển thị cứng nút “Xem tất cả”. Sự kiện: khi nhấn nút “Xem tất cả”, hệ thống hiển thị toàn bộ danh sách sản phẩm kèm số lượng tồn kho. |  |
| 8 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 9 | Card | Hiển thị khung kết quả trống khi không có sản phẩm nào khớp với từ khóa. |  |
| 10 | Icon | Hiển thị icon kính lúp. |  |
| 11 | Text | Hiển thị cứng “Không tìm thấy sản phẩm phù hợp!”. |  |

F · Quản lý đơn hàng

F0 · Tổng quan đơn hàng

F0.1 · Quản lý đơn hàng

Hình 99: Quản lý đơn hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu 3 gạch. Sự kiện: khi nhấn vào icon, hệ thống hiển thị danh sách chức năng của hệ thống. |  |
| 2 | Text | Hiển thị cứng tiêu đề  “Quản lý đơn hàng”. |  |
| 3 | Button | Hiển thị cứng nút “Tạo đơn hàng”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang màn hình F1.1 - Tạo đơn hàng ban đầu. |  |
| 4 | Button | Hiển thị cứng nút “Tra cứu đơn hàng”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang màn hình F4.1 - Tra cứu đơn hàng. |  |
| 5 | Text | Hiển thị tổng số đơn hàng. | Bằng số đơn “Đang xử lý” cộng số đơn “Đã hoàn tất” (không tính đơn “Đã xóa”) |
| 6 | Text | Hiển thị cứng “Tổng đơn hàng”. |  |
| 7 | Text | Hiển thị số lượng đơn hàng có trạng thái “Đang xử lý”. |  |
| 8 | Text | Hiển thị cứng “Đang xử lý”. |  |
| 9 | Text | Hiển thị số lượng đơn hàng có trạng thái “Đã hoàn tất”. |  |
| 10 | Text | Hiển thị cứng “Đã hoàn tất”. |  |
| 11 | Text | Hiển thị cứng “Đơn hàng gần đây”. |  |
| 12 | Card | Hiển thị một thẻ thông tin đơn hàng gần đây, gồm mã đơn, ngày lập, khách hàng và trạng thái. |  |
| 13 | Text | Hiển thị mã đơn hàng. | Dữ liệu do hệ thống cung cấp. Ví dụ: DH00130 |
| 14 | Text | Hiển thị ngày lập đơn hàng. | Định dạng dd/mm/yyyy |
| 15 | Text | Hiển thị tên khách hàng của đơn hàng. |  |
| 16 | Tag | Hiển thị trạng thái hiện tại của đơn hàng. |  |
| 17 | Icon | Hiển thị icon mũi tên điều hướng. Sự kiện: khi nhấn vào icon, hệ thống chuyển sang màn hình F4.4 – Chi tiết đơn hàng của đơn hàng tương ứng. |  |

** **

F1 · Tạo đơn hàng

F1.1 · Tạo đơn hàng ban đầu

Hình 100: Tạo đơn hàng ban đầu

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên quay lại. Sự kiện: khi nhấn vào icon, hệ thống quay về màn hình F0.1 - Quản lý đơn hàng. |  |
| 2 | Text | Hiển thị cứng “Tạo đơn hàng”. |  |
| 3 | Text | Hiển thị cứng “Khách hàng”. |  |
| 4 | InputText | Hiển thị ô nhập tìm kiếm khách hàng. Sự kiện: nhập tên khách hàng vào ô nhập, hệ thống tìm khách hàng theo tên. - Tìm thấy: hiển thị khung gợi ý khách hàng (màn hình F1.2). - Không tìm thấy: hiển thị thông báo và nút “+ Thêm khách hàng” (màn hình F1.4). | Placeholder: “Tìm khách hàng theo tên” |
| 5 | Text | Hiển thị cứng “Sản phẩm”. |  |
| 6 | Card | Hiển thị khung danh sách sản phẩm của đơn hàng, ban đầu hiển thị “Chưa có sản phẩm nào”. | Mặc định chưa có sản phẩm nào được chọn |
| 7 | Button | Hiển thị cứng nút “+ Chọn sản phẩm”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang màn hình F1.5 - Tìm kiếm, chọn và nhập số lượng sản phẩm. |  |
| 8 | Card | Hiển thị khung tổng tiền của đơn hàng. |  |
| 9 | Text | Hiển thị cứng “Tổng tiền”. |  |
| 10 | Text | Hiển thị tổng giá trị đơn hàng hiện tại. | Dữ liệu do hệ thống tính toán. Ban đầu là 0 đ |
| 11 | Button | Hiển thị cứng nút “Hủy”. Sự kiện: khi nhấn vào nút, hệ thống hủy thao tác tạo đơn hàng, không lưu dữ liệu và quay về màn hình F0.1 - Quản lý đơn hàng. |  |
| 12 | Button | Hiển thị cứng nút “Xác nhận đơn” ở trạng thái vô hiệu hóa | Nút được kích hoạt khi đã chọn khách hàng và ít nhất một sản phẩm |

** **

F1.2 · Tìm và chọn khách hàng

Hình 101: Tìm và chọn khách hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khung gợi ý khách hàng phù hợp với từ khóa đã nhập. |  |
| 2 | Text | Hiển thị tên khách hàng tìm được. |  |
| 3 | Text | Hiển thị nhóm khách hàng của khách hàng tìm được. | Một trong 4 nhóm: Khách sỉ, Khách lẻ, Khách lẻ thân thiết, Khách sỉ thân thiết |
| 4 | Button | Hiển thị cứng nút “Chọn”. Sự kiện: khi nhấn vào nút, hệ thống gán khách hàng vào đơn hàng và chuyển sang màn hình F1.3 – Đã chọn khách hàng. |  |

** **

F1.3 · Đã chọn khách hàng

Hình 102: Đã chọn khách hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khung thông tin khách hàng đã chọn cho đơn hàng. |  |
| 2 | Text | Hiển thị tên khách hàng đã chọn. |  |
| 3 | Tag | Hiển thị nhóm khách hàng của khách hàng đã chọn. |  |

** **

F1.4 · Không tìm thấy khách hàng

Hình 103: Không tìm thấy khách hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị thông báo không tìm thấy khách hàng phù hợp với từ khóa đã nhập. | Hiển thị “Không tìm thấy khách hàng!” bên dưới ô tìm kiếm |
| 2 | Button | Hiển thị cứng nút “+ Thêm khách hàng”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang UC_04.2 – Thêm khách hàng và kết thúc UC tạo đơn hàng. | Sau khi thêm khách hàng thành công, nhân viên thực hiện lại UC tạo đơn hàng từ đầu |
| 3 | InputText | Hiển thị ô tìm kiếm khách hàng với từ khóa tên khách hàng đã nhập Sự kiện: nhập lại từ khóa để tiếp tục tìm kiếm. | - Ví dụ từ khóa: Trần Thị Bé |

** **

F1.5 · Tìm kiếm, chọn và nhập số lượng sản phẩm

Hình 104: Tìm kiếm, chọn và nhập số lượng sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên quay lại. Sự kiện: khi nhấn vào icon, hệ thống quay về màn hình tạo đơn hàng trước đó. |  |
| 2 | Text | Hiển thị cứng “Chọn sản phẩm”. |  |
| 3 | InputText | Hiển thị ô tìm kiếm sản phẩm. Sự kiện: nhập tên sản phẩm, hệ thống lọc danh sách sản phẩm theo từ khóa. | Ví dụ từ khóa: Mực khô |
| 4 | Item | Hiển thị một dòng thông tin sản phẩm trong danh sách, gồm ô chọn, tên sản phẩm, đơn vị tính và ô nhập số lượng. |  |
| 5 | Checkbox | Hiển thị ô chọn sản phẩm. Sự kiện: khi nhấn vào ô, hệ thống chọn hoặc bỏ chọn sản phẩm tương ứng. |  |
| 6 | Text | Hiển thị tên sản phẩm. |  |
| 7 | Text | Hiển thị đơn vị tính của sản phẩm. |  |
| 8 | Text | Hiển thị cứng “Số lượng”. |  |
| 9 | InputText | Hiển thị ô nhập số lượng khách hàng yêu cầu Sự kiện: nhập số lượng khách hàng yêu cầu cho sản phẩm đã chọn, hệ thống kiểm tra số lượng hợp lệ. | - Placeholder: “Nhập số lượng” - Không được để trống, phải lớn hơn 0 - Không hợp lệ: hiển thị cảnh báo như màn hình F1.6 |
| 10 | Button | Hiển thị cứng nút “Xong”. Sự kiện: khi nhấn vào nút, hệ thống xác nhận các sản phẩm đã chọn, xác định giá bán, tính thành tiền và quay về màn hình tạo đơn hàng (màn hình F1.7). |  |

** **

F1.6 · Số lượng không hợp lệ

Hình 105: Số lượng không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Checkbox | Hiển thị ô chọn của sản phẩm ở trạng thái đã chọn. | Ô được tích khi sản phẩm đã được chọn |
| 2 | InputText | Hiển thị ô nhập số lượng ở trạng thái lỗi (nền và viền màu đỏ). Sự kiện: nhập lại số lượng hợp lệ. | Số lượng không được để trống, phải lớn hơn 0 |
| 3 | Text | Hiển thị cảnh báo lỗi bên dưới ô nhập số lượng. | Hiển thị “Số lượng không hợp lệ!” khi số lượng để trống hoặc nhỏ hơn hoặc bằng 0 |

** **

F1.7 · Đã chọn đầy đủ các trường bắt buộc

Hình 106: Đã chọn đầy đủ các trường bắt buộc

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khung thông tin khách hàng đã chọn. |  |
| 2 | Text | Hiển thị tên khách hàng đã chọn. |  |
| 3 | Tag | Hiển thị nhóm khách hàng của khách hàng đã chọn. |  |
| 4 | Card | Hiển thị khung “Sản phẩm trong đơn” chứa danh sách các sản phẩm đã chọn. |  |
| 5 | Card | Hiển thị khung thông tin của một sản phẩm đã chọn trong đơn. |  |
| 6 | Text | Hiển thị tên sản phẩm đã chọn. |  |
| 7 | Text | Hiển thị số lượng, đơn vị tính và giá bán của sản phẩm. |  |
| 8 | Text | Hiển thị thành tiền của sản phẩm. | Dữ liệu do hệ thống tính toán |
| 9 | Button | Hiển thị cứng nút “+ Chọn sản phẩm”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang màn hình F1.5 để chọn thêm sản phẩm hoặc điều chỉnh số lượng. |  |
| 10 | Card | Hiển thị khung tổng tiền và trạng thái của đơn hàng. |  |
| 11 | Text | Hiển thị cứng “Tổng tiền”. |  |
| 12 | Text | Hiển thị tổng giá trị của đơn hàng. | Dữ liệu do hệ thống tính toán |
| 13 | Text | Hiển thị trạng thái hiện tại của đơn hàng. |  |
| 14 | Button | Hiển thị cứng nút “Hủy”. Sự kiện: khi nhấn vào nút, hệ thống hủy thao tác tạo đơn hàng, không lưu dữ liệu và quay về màn hình F0.1 - Quản lý đơn hàng. |  |
| 15 | Button | Hiển thị cứng nút “Xác nhận đơn”. Sự kiện: khi nhấn vào nút, hệ thống kiểm tra thông tin bắt buộc rồi lưu đơn hàng. - Thiếu thông tin bắt buộc: hiển thị cảnh báo như màn hình F1.8. - Lưu thành công: hiển thị màn hình F1.10. - Lưu không thành công: hiển thị thông báo như màn hình F1.9. |  |

** **

F1.8 · Thiếu trường bắt buộc

Hình 107: Thiếu trường bắt buộc

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Hiển thị ô tìm kiếm khách hàng ở trạng thái lỗi (nền và viền màu đỏ). | Placeholder: Tìm khách hàng theo tên |
| 2 | Text | Hiển thị cảnh báo lỗi bên dưới ô khách hàng khi chưa chọn khách hàng. | Hiển thị “Không được để trống!” |
| 3 | Text | Hiển thị cảnh báo lỗi trong vùng sản phẩm khi chưa chọn sản phẩm. | Hiển thị “Không được để trống!” |

** **

F1.9 · Lưu đơn thất bại

Hình 108: Lưu đơn thất bại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị thông báo (toast) khi lưu đơn hàng không thành công. | Hiển thị “Có lỗi xảy ra!” Giữ lại dữ liệu đã nhập |

** **

F1.10 · Tạo đơn thành công

Hình 109: Tạo đơn thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên quay lại. |  |
| 2 | Text | Hiển thị cứng “Tạo đơn hàng”. |  |
| 3 | Card | Hiển thị khung tổng hợp thông tin của đơn hàng vừa được tạo. |  |
| 4 | Text | Hiển thị cứng “Thông tin đơn hàng”. |  |
| 5 | Text | Hiển thị mã đơn, ngày lập, khách hàng, nhóm khách hàng, trạng thái và tổng tiền của đơn hàng. | Dữ liệu do hệ thống cung cấp Trạng thái của đơn hàng vừa tạo là “Đang xử lý” |
| 6 | Text | Hiển thị cứng “Sản phẩm trong đơn”. |  |
| 7 | Card | Hiển thị thông tin một sản phẩm trong đơn hàng, gồm tên, số lượng, giá bán và thành tiền. |  |
| 8 | Text | Hiển thị thông báo (toast) tạo đơn hàng thành công. | Hiển thị “Tạo đơn hàng thành công!” Sau đó hệ thống cập nhật tồn kho theo số lượng sản phẩm của đơn hàng |
| 9 | Button | Hiển thị cứng nút “Đóng”. Sự kiện: khi nhấn vào nút, hệ thống đóng màn hình và kết thúc UC tạo đơn hàng. | Dùng khi khách hàng chưa thanh toán: đơn hàng vẫn ở trạng thái “Đang xử lý” |
| 10 | Button | Hiển thị cứng nút “Xác nhận thanh toán”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang UC_06.5 - Xác nhận thanh toán (màn hình F5.1). | Dùng khi khách hàng thanh toán ngay |

** **

F2 · Sửa đơn hàng

F2.1 · Đơn hàng trước khi sửa

Hình 110: Đơn hàng trước khi sửa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên quay lại. Sự kiện: khi nhấn vào icon, hệ thống quay về màn hình F4.1 – Tra cứu đơn hàng. |  |
| 2 | Text | Hiển thị cứng “Sửa đơn hàng”. |  |
| 3 | Card | Hiển thị khung thông tin đơn hàng được chọn để sửa. | Chỉ đơn hàng có trạng thái “Đang xử lý” mới được sửa |
| 4 | Text | Hiển thị mã đơn hàng. | Ví dụ: DH00130 |
| 5 | Text | Hiển thị ngày lập đơn hàng. | Định dạng dd/mm/yyyy |
| 6 | Text | Hiển thị tên khách hàng của đơn hàng. |  |
| 7 | Text | Hiển thị nhóm khách hàng của đơn hàng. |  |
| 8 | Text | Hiển thị cứng “Sản phẩm trong đơn”. |  |
| 9 | Card | Hiển thị khung thông tin một sản phẩm trong đơn. |  |
| 10 | Text | Hiển thị tên sản phẩm trong đơn. |  |
| 11 | Text | Hiển thị số lượng, đơn vị tính và giá bán của sản phẩm. |  |
| 12 | Text | Hiển thị thành tiền của sản phẩm. | Dữ liệu do hệ thống tính toán |
| 13 | Icon | Hiển thị icon cây bút. Sự kiện: khi nhấn vào icon, hệ thống hiển thị các trường chỉnh sửa của sản phẩm tương ứng (màn hình F2.2). |  |
| 14 | Icon | Hiển thị icon dấu X. Sự kiện: khi nhấn vào icon, hệ thống loại bỏ sản phẩm khỏi đơn hàng đang sửa và tính lại tổng tiền. |  |
| 15 | Card | Hiển thị khung tổng tiền và trạng thái của đơn hàng. |  |
| 16 | Text | Hiển thị “Tổng tiền” kèm giá trị tổng của đơn hàng. | Dữ liệu do hệ thống tính toán Hệ thống tính lại khi nhân viên thay đổi sản phẩm hoặc số lượng |
| 17 | Text | Hiển thị trạng thái hiện tại của đơn hàng. |  |
| 18 | Button | Hiển thị cứng nút “Hủy”. Sự kiện: khi nhấn vào nút, hệ thống không lưu thay đổi, giữ nguyên đơn hàng ban đầu và quay về màn hình F4.1 - Tra cứu đơn hàng. |  |
| 19 | Button | Hiển thị cứng nút “Lưu”. Sự kiện: khi nhấn vào nút, hệ thống lưu thay đổi của đơn hàng. - Lưu thành công: hiển thị màn hình F2.7. - Lưu không thành công: hiển thị thông báo như màn hình F2.6. |  |

** **

F2.2 · Chọn mục cần sửa

Hình 111: Chọn mục cần sửa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khung thông tin sản phẩm ở trạng thái chỉnh sửa sau khi nhấn icon cây bút. |  |
| 2 | Text | Hiển thị tên sản phẩm đang được chỉnh sửa. |  |
| 3 | Text | Hiển thị cứng “Sản phẩm”. |  |
| 4 | InputText | Hiển thị tên sản phẩm hiện tại. Sự kiện: Khi nhân viên nhấn vào ô, hệ thống cho phép nhập lại tên sản phẩm |  |
| 5 | Text | Hiển thị cứng “Đơn vị tính”. |  |
| 6 | InputText | Hiển thị đơn vị tính của sản phẩm. |  |
| 7 | Text | Hiển thị cứng “Số lượng”. |  |
| 8 | InputText | Hiển thị số lượng hiện tại của sản phẩm trong đơn. Sự kiện: nhập số lượng mới, hệ thống kiểm tra số lượng hợp lệ. | - Phải lớn hơn 0 - Không hợp lệ: hiển thị cảnh báo như màn hình F2.4 |
| 9 | Text | Hiển thị cứng “Đơn giá”. |  |
| 10 | InputText | Hiển thị đơn giá áp dụng của sản phẩm. Chỉ hiển thị, không cho chỉnh sửa. | Hệ thống xác định theo nhóm khách hàng và số lượng mua. |
| 11 | Text | Hiển thị cứng “Thành tiền”. |  |
| 12 | InputText | Hiển thị thành tiền của sản phẩm. Chỉ hiển thị, không cho chỉnh sửa. | Dữ liệu do hệ thống tính toán |
| 13 | Button | Hiển thị nút “Lưu” ở trạng thái vô hiệu hóa trong khi chưa hoàn tất chỉnh sửa. | Nút được kích hoạt khi nhân viên đã thay đổi thông tin (màn hình F2.3) |

** **

F2.3 · Sửa thông tin

Hình 112: Sửa thông tin

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Số lượng *”. | Dấu * biểu thị trường bắt buộc |
| 2 | InputText | Hiển thị số lượng mới nhân viên đang nhập, con trỏ văn bản ở cuối giá trị. Sự kiện: sửa số lượng của sản phẩm. - Hợp lệ: hệ thống xác định lại giá bán, tính lại thành tiền và tổng tiền. - Không hợp lệ: hiển thị cảnh báo như màn hình F2.4. |  |
| 3 | Button | Hiển thị cứng nút “Lưu” ở trạng thái cho nhấn. Sự kiện: khi nhấn vào nút, hệ thống lưu thay đổi của đơn hàng. | Lưu thành công: hiển thị màn hình F2.7 Lưu không thành công: hiển thị thông báo như màn hình F2.6 |

** **

F2.4 · Thông tin mới không hợp lệ

Hình 113: Thông tin mới không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Hiển thị ô nhập số lượng ở trạng thái lỗi (nền và viền màu đỏ). Sự kiện: nhập lại số lượng hợp lệ. | Ví dụ giá trị không hợp lệ: 0 |
| 2 | Text | Hiển thị cảnh báo lỗi bên dưới ô nhập số lượng. | Hiển thị “Số lượng không hợp lệ!” khi số lượng để trống hoặc nhỏ hơn hoặc bằng 0 |

** **

F2.5 · Đơn đã hoàn tất không thể sửa

Hình 114: Đơn đã hoàn tất không thể sửa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Hiển thị cứng nút “Sửa” ở trạng thái vô hiệu hóa đối với đơn hàng “Đã hoàn tất”. Sự kiện: khi nhấn vào nút, hệ thống không chuyển sang màn hình Sửa đơn hàng mà hiển thị thông báo như mục 2. | Đơn hàng “Đã hoàn tất” không được sửa |
| 2 | Text | Hiển thị thông báo (toast) tại màn hình Tra cứu đơn hàng. | Hiển thị “Đơn hàng đã hoàn tất, không thể sửa!” |

** **

F2.6 · Lưu thay đổi thất bại

Hình 115: Lưu thay đổi thất bại

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị thông báo (toast) khi lưu thay đổi không thành công. | Hiển thị “Có lỗi xảy ra!” Giữ nguyên thông tin đơn hàng ban đầu |

** **

F2.7 · Sửa đơn hàng thành công

Hình 116: Sửa đơn hàng thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khung thông tin đơn hàng sau khi cập nhật thành công. |  |
| 2 | Text | Hiển thị cứng “Thông tin đơn hàng”. |  |
| 3 | Text | Hiển thị mã đơn, ngày lập, khách hàng, nhóm khách hàng, trạng thái và tổng tiền sau cập nhật. | Dữ liệu do hệ thống cung cấp |
| 4 | Text | Hiển thị cứng “Sản phẩm trong đơn”. |  |
| 5 | Card | Hiển thị thông tin sản phẩm đã được cập nhật trong đơn hàng, gồm tên, số lượng, giá bán và thành tiền. |  |
| 6 | Text | Hiển thị thông báo (toast) cập nhật đơn hàng thành công. | Hiển thị “Cập nhật đơn hàng thành công!” Chỉ hiển thị sau khi lưu thành công. Sau đó hệ thống cập nhật tồn kho |

** **

F3 · Xóa đơn hàng

F5 · Đơn đã hoàn tất không thể xóa

Hình 117: Đơn đã hoàn tất không thể xóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị trạng thái “Đã hoàn tất” của đơn hàng. | Đơn hàng “Đã hoàn tất” không được xóa |
| 2 | Button | Hiển thị cứng nút “Xóa” ở trạng thái vô hiệu hóa đối với đơn hàng “Đã hoàn tất”. Sự kiện: khi nhấn vào nút, hệ thống không hiển thị hộp thoại xác nhận mà hiển thị thông báo như mục 3. |  |
| 3 | Text | Hiển thị thông báo (toast) tại màn hình Tra cứu đơn hàng. | Hiển thị “Đơn hàng đã hoàn tất, không thể xóa!” |

** **

F5.5 · Hộp thoại xác nhận xóa

Hình 118: Hộp thoại xác nhận xóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị hộp thoại xác nhận xóa đơn hàng, nền màn hình phía sau được làm mờ. |  |
| 2 | Text | Hiển thị cứng nội dung xác nhận “Bạn có chắc chắn muốn xóa đơn hàng này?”. | Chỉ xuất hiện với đơn hàng được phép xóa (trạng thái “Đang xử lý”) |
| 3 | Button | Hiển thị cứng nút “Hủy”. Sự kiện: khi nhấn vào nút, hệ thống đóng hộp thoại, giữ nguyên đơn hàng và kết thúc UC xóa đơn hàng. |  |
| 4 | Button | Hiển thị cứng nút “Đồng ý”. Sự kiện: khi nhấn vào nút, hệ thống chuyển đơn hàng sang trạng thái “Đã xóa” và lưu thay đổi. - Thành công: hiển thị như màn hình F3.4. - Không thành công: hiển thị thông báo như màn hình F3.3. | Xóa mềm: chỉ đổi trạng thái, không xóa bản ghi |

** **

F5.2 · Lỗi không xóa được

Hình 119: Lỗi không xóa được

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị trạng thái hiện tại của đơn hàng là “Đang xử lý”. | Giữ nguyên trạng thái “Đang xử lý” khi xóa không thành công |
| 2 | Button | Hiển thị cứng nút “Xóa”. Sự kiện: khi nhấn vào nút, hệ thống hiển thị hộp thoại xác nhận xóa như màn hình F3.2. | Chỉ đơn hàng “Đang xử lý” mới được xóa |
| 3 | Text | Hiển thị thông báo (toast) khi xóa đơn hàng không thành công. | Hiển thị “Có lỗi xảy ra!” Giữ nguyên thông tin và trạng thái của đơn hàng |

** **

F5.3 · Xóa thành công – Đổi trạng thái

Hình 120: Xóa thành công – Đổi trạng thái

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị trạng thái của đơn hàng sau khi xóa là “Đã xóa”. | Xóa mềm: chỉ cập nhật trạng thái, không xóa bản ghi |
| 2 | Button | Hiển thị cứng nút “Sửa” ở trạng thái vô hiệu hóa. | Không cho sửa đơn hàng đã xóa |
| 3 | Button | Hiển thị cứng nút “Xóa” ở trạng thái vô hiệu hóa. | Không cho xóa lại đơn hàng đã xóa |
| 4 | Text | Hiển thị thông báo (toast) xóa đơn hàng thành công. | Hiển thị “Xóa đơn hàng thành công!” Xuất hiện sau khi cập nhật trạng thái thành công. Sau đó hệ thống cập nhật tồn kho |

** **

F4 · Tra cứu đơn hàng

F4.1 · Tra cứu đơn hàng – Danh sách kết quả và phân trang

Hình 121: Tra cứu đơn hàng – Danh sách kết quả và phân trang

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khung tìm kiếm đơn hàng gồm các trường từ khóa, từ ngày, đến ngày và trạng thái. |  |
| 2 | InputText | Hiển thị ô nhập từ khóa. Sự kiện: nhập mã đơn hoặc tên khách hàng cần tra cứu. | - Placeholder: “Mã đơn / Tên khách hàng” |
| 3 | InputDate | Hiển thị ô chọn “Từ ngày”. Sự kiện: chọn ngày lập bắt đầu cần tra cứu. | - Placeholder: “Chọn ngày” - Định dạng dd/mm/yyyy |
| 4 | InputDate | Hiển thị ô chọn “Đến ngày”. Sự kiện: chọn ngày lập kết thúc cần tra cứu. | - Placeholder: “Chọn ngày” - Định dạng dd/mm/yyyy |
| 5 | Dropdown | Hiển thị ô chọn “Trạng thái”. Sự kiện: khi nhấn vào ô, hệ thống hiển thị danh sách trạng thái (màn hình F4.2). | Mặc định: Tất cả |
| 6 | Button | Hiển thị cứng nút “Tìm kiếm”. Sự kiện: khi nhấn vào nút, hệ thống kiểm tra điều kiện tìm kiếm. - Hợp lệ và có đơn hàng phù hợp: hiển thị danh sách kết quả (màn hình F4.3). - Điều kiện không hợp lệ: hiển thị cảnh báo như màn hình F4.5. - Không có đơn hàng phù hợp: hiển thị thông báo như màn hình F4.6. - Không tải được dữ liệu: hiển thị thông báo như màn hình F4.7. |  |
| 7 | Card | Hiển thị một thẻ đơn hàng trong danh sách, gồm mã đơn, ngày lập, khách hàng và trạng thái. | Danh sách sắp xếp theo đơn hàng mới nhất trước |
| 8 | Button | Hiển thị cứng nút “Xem chi tiết”. Sự kiện: khi nhấn vào nút, hệ thống hiển thị thông tin chi tiết của đơn hàng (màn hình F4.4). | Dùng để xem thông tin đơn hàng hoặc xác nhận thanh toán đơn hàng “Đang xử lý” |
| 9 | Button | Hiển thị cứng nút “Sửa”. Sự kiện: khi nhấn vào nút, hệ thống kiểm tra trạng thái đơn hàng. - Đơn “Đang xử lý”: chuyển sang UC_06.2 - Sửa đơn hàng (màn hình F2.1). - Đơn “Đã hoàn tất”: hiển thị thông báo như màn hình F2.5. | Nút vô hiệu hóa với đơn “Đã hoàn tất” và “Đã xóa” |
| 10 | Button | Hiển thị cứng nút “Xóa”. Sự kiện: khi nhấn vào nút, hệ thống kiểm tra trạng thái đơn hàng. - Đơn “Đang xử lý”: hiển thị hộp thoại xác nhận xóa (màn hình F3.2). - Đơn “Đã hoàn tất”: hiển thị thông báo như màn hình F3.1. | Nút vô hiệu hóa với đơn “Đã hoàn tất” và “Đã xóa” |
| 11 | Pagination | Hiển thị phân trang danh sách đơn hàng. Sự kiện: khi nhấn vào số trang hoặc mũi tên, hệ thống hiển thị danh sách đơn hàng của trang tương ứng. | Hiển thị khi có nhiều đơn hàng |

F4.2 · Tra cứu đơn hàng – Mở danh sách trạng thái

Hình 122: Tra cứu đơn hàng – Mở danh sách trạng thái

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Dropdown | Hiển thị danh sách trạng thái khi nhấn vào ô “Trạng thái”. | Khi chưa chọn, hiển thị “Tất cả” |
| 2 | Item | Hiển thị lựa chọn “Đã xóa”. Sự kiện: khi nhấn vào lựa chọn, ô “Trạng thái” nhận giá trị “Đã xóa”. | Khi nhấn Tìm kiếm, hệ thống lọc các đơn hàng có trạng thái “Đã xóa” |
| 3 | Item | Hiển thị lựa chọn “Đang xử lý”. Sự kiện: khi nhấn vào lựa chọn, ô “Trạng thái” nhận giá trị “Đang xử lý”. | Khi nhấn Tìm kiếm, hệ thống lọc các đơn hàng có trạng thái “Đang xử lý” |
| 4 | Item | Hiển thị lựa chọn “Đã hoàn tất”. Sự kiện: khi nhấn vào lựa chọn, ô “Trạng thái” nhận giá trị “Đã hoàn tất”. | Khi nhấn Tìm kiếm, hệ thống lọc các đơn hàng có trạng thái “Đã hoàn tất” |

F4.3 · Tra cứu đơn hàng – Kết quả tìm kiếm theo từ khóa

Hình 123: Tra cứu đơn hàng – Kết quả tìm kiếm theo từ khóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Hiển thị từ khóa đã nhập là tên khách hàng. | Ví dụ: Nguyễn Văn Hải |
| 2 | Card | Hiển thị thẻ đơn hàng phù hợp với điều kiện tra cứu. |  |
| 3 | Tag | Hiển thị trạng thái của đơn hàng là “Đang xử lý”. | Đơn “Đang xử lý” cho phép xem chi tiết, sửa, xóa và xác nhận thanh toán (ở màn hình chi tiết) |
| 4 | Button | Hiển thị cứng nút “Xem chi tiết”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang màn hình F4.4 - Chi tiết đơn hàng. |  |
| 5 | Button | Hiển thị cứng nút “Sửa”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang UC_06.2 - Sửa đơn hàng (màn hình F2.1). |  |
| 6 | Button | Hiển thị cứng nút “Xóa”. Sự kiện: khi nhấn vào nút, hệ thống hiển thị hộp thoại xác nhận xóa (màn hình F3.2) của UC_06.3 - Xóa đơn hàng. |  |

F4.4 · Tra cứu đơn hàng – Chi tiết đơn hàng

Hình 124: Tra cứu đơn hàng – Chi tiết đơn hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị khối thông tin đơn hàng gồm mã đơn, ngày lập, khách hàng, nhóm khách hàng, trạng thái và tổng tiền. |  |
| 2 | Card | Hiển thị danh sách sản phẩm trong đơn, mỗi sản phẩm gồm tên, số lượng, giá bán và thành tiền. |  |
| 3 | Button | Hiển thị cứng nút “Đóng”. Sự kiện: khi nhấn vào nút, hệ thống đóng màn hình chi tiết và quay về màn hình F4.1 – Tra cứu đơn hàng. | Không làm thay đổi dữ liệu đơn hàng |
| 4 | Button | Hiển thị cứng nút “Xác nhận thanh toán”. Sự kiện: khi nhấn vào nút, hệ thống chuyển sang UC_06.5 - Xác nhận thanh toán (màn hình F5.1). | Chỉ hiển thị khi đơn hàng ở trạng thái “Đang xử lý” |

F4.5 · Tra cứu đơn hàng – Điều kiện tìm kiếm không hợp lệ

Hình 125: Tra cứu đơn hàng – Điều kiện tìm kiếm không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputDate | Hiển thị ô “Từ ngày” đã nhập, ở trạng thái lỗi (nền màu đỏ). |  |
| 2 | InputDate | Hiển thị ô “Đến ngày” đã nhập, ở trạng thái lỗi (nền màu đỏ). |  |
| 3 | Text | Hiển thị cảnh báo lỗi bên dưới ô ngày. | Hiển thị “Điều kiện tìm kiếm không hợp lệ!” khi “Từ ngày” lớn hơn “Đến ngày” Nhân viên nhập lại điều kiện để tiếp tục tìm kiếm |

F4.6 · Tra cứu đơn hàng – Không tìm thấy kết quả

Hình 126: Tra cứu đơn hàng – Không tìm thấy kết quả

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Hiển thị từ khóa đã nhập để tìm kiếm. | Ví dụ: DH00999 |
| 2 | Card | Hiển thị vùng “Kết quả tìm kiếm” rỗng. | Không có đơn hàng nào phù hợp với điều kiện tra cứu |
| 3 | Text | Hiển thị thông báo không có kết quả trong khung kết quả. | Hiển thị “Không tìm thấy đơn hàng phù hợp!” Nhân viên có thể nhập lại điều kiện để tiếp tục tìm kiếm |

F4.7 · Tra cứu đơn hàng – Lỗi hệ thống

Hình 127: Tra cứu đơn hàng – Lỗi hệ thống

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị thông báo (toast) khi hệ thống không tải được danh sách đơn hàng. | Hiển thị “Có lỗi xảy ra!” Danh sách đơn hàng không được hiển thị |

F5 · Xác nhận thanh toán đơn hàng

F5.1 · Hộp thoại xác nhận thanh toán

Hình 128: Hộp thoại xác nhận thanh toán

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Card | Hiển thị hộp thoại xác nhận thanh toán, nền màn hình Chi tiết đơn hàng phía sau được làm mờ. | Xuất hiện khi nhân viên nhấn “Xác nhận thanh toán” ở đơn hàng “Đang xử lý” |
| 2 | Text | Hiển thị cứng câu hỏi xác nhận “Xác nhận khách hàng đã thanh toán?”. |  |
| 3 | Button | Hiển thị cứng nút “Hủy”. Sự kiện: khi nhấn vào nút, hệ thống đóng hộp thoại, giữ nguyên trạng thái đơn hàng và kết thúc UC. |  |
| 4 | Button | Hiển thị cứng nút “Đồng ý”. Sự kiện: khi nhấn vào nút, hệ thống kiểm tra lại trạng thái đơn hàng. - Đơn hàng còn “Đang xử lý”: cập nhật trạng thái “Đã hoàn tất” và lưu thay đổi; thành công hiển thị màn hình F5.2. - Lưu không thành công: hiển thị thông báo như màn hình F5.3. |  |

F5.2 · Xác nhận thanh toán thành công

Hình 129: Xác nhận thanh toán thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị trạng thái mới của đơn hàng là “Đã hoàn tất”. | Hệ thống cập nhật trạng thái sau khi nhân viên xác nhận thanh toán thành công Không còn hiển thị nút “Xác nhận thanh toán” |
| 2 | Text | Hiển thị thông báo (toast) xác nhận thanh toán thành công. | Hiển thị “Xác nhận thanh toán thành công!” |

F5.3 · Lỗi không thể xác nhận thanh toán

Hình 130: Lỗi không thể xác nhận thanh toán

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị trạng thái của đơn hàng vẫn là “Đang xử lý”. | Giữ nguyên trạng thái ban đầu khi hệ thống không lưu được |
| 2 | Text | Hiển thị thông báo (toast) khi xác nhận thanh toán không thành công. | Hiển thị “Có lỗi xảy ra!” Đơn hàng không chuyển sang “Đã hoàn tất” |

G · Quản lý tồn kho

G0 · Tổng quan tồn kho

G0.1 · Quản lý tồn kho

Hình 131: Màn hình Quản lý tồn kho

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon menu. Sự kiện: Khi nhấn vào icon sẽ hiển thị thanh menu của hệ thống |  |
| 2 | Text | Hiển thị cứng tiêu đề “Quản lý tồn kho”. |  |
| 3 | Button | Hiển thị cứng nút “Tra cứu”. |  |
| 4 | Button | Hiển thị cứng nút “Cập nhật”. |  |
| 5 | Card | Hiển thị khung cảnh báo tồn kho. |  |
| 6 | Icon | Hiển thị icon dấu chấm than trong vòng tròn. |  |
| 7 | Text | Hiển thị cứng tiêu đề “Cảnh báo tồn kho”. |  |
| 8 | Text | Hiển thị nội dung cảnh báo gồm số sản phẩm hết hàng và số sản phẩm sắp hết. |  |
| 9 | Text | Hiển thị tổng số sản phẩm. |  |
| 10 | Text | Hiển thị cứng “Tổng sản phẩm”. |  |
| 11 | Text | Hiển thị số sản phẩm hết hàng. |  |
| 12 | Text | Hiển thị cứng “Hết hàng”. |  |
| 13 | Text | Hiển thị số sản phẩm sắp hết. |  |
| 14 | Text | Hiển thị cứng “Sắp hết”. |  |
| 15 | Text | Hiển thị cứng tiêu đề “Sản phẩm cần chú ý”. |  |
| 16 | Card | Hiển thị danh sách sản phẩm cần chú ý, mỗi sản phẩm là một thẻ gồm tên sản phẩm, trạng thái, số lượng tồn và định mức tối thiểu. |  |
| 17 | Text | Hiển thị tên sản phẩm. |  |
| 18 | Tag | Hiển thị trạng thái tồn kho của sản phẩm: “Hết hàng” hoặc “Sắp hết”. | Mỗi trạng thái hiển thị một màu khác nhau |
| 19 | Text | Hiển thị “Tồn:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. |  |
| 20 | Text | Hiển thị “Định mức tối thiểu:” kèm số lượng và đơn vị tính của sản phẩm. |  |

G1 · Tra cứu tồn kho

G1.1 – G1.2 · Tra cứu tồn kho

     			 

Hình 132: Màn hình Tra cứu tồn kho 			Hình 123: Màn hình Tra cứu tồn kho

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị ô chọn trạng thái. | Placeholder: Chọn trạng thái |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. | Khi mở danh sách, icon chuyển thành mũi tên lên |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 11 | Card | Hiển thị danh sách sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm và icon mũi tên. |  |
| 12 | Text | Hiển thị tên sản phẩm. |  |
| 13 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: khi nhấn vào , hệ thống hiển thị thông tin tồn kho của sản phẩm đó. |  |
| 14 | Card | Hiển thị danh sách trạng thái tồn kho ngay bên dưới ô chọn khi nhấn vào icon mũi tên xuống.. |  |
| 15 | Text | Hiển thị lựa chọn “Hết hàng” |  |
| 16 | Text | Hiển thị lựa chọn “Sắp hết” |  |
| 17 | Text | Hiển thị lựa chọn “Còn đủ” |  |

G1.3 · Chọn 1 sản phẩm từ danh sách

Hình 133: Chọn 1 sản phẩm từ trong danh sách

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị ô chọn trạng thái. | Placeholder: Chọn trạng thái |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. | Thay cho tiêu đề “Danh sách sản phẩm” |
| 11 | Card | Hiển thị thông tin của sản phẩm đã chọn, gồm tên sản phẩm, trạng thái tồn kho, số lượng, định mức tối thiểu và thời gian cập nhật gần nhất. |  |
| 12 | Text | Hiển thị tên sản phẩm. |  |
| 13 | Tag | Hiển thị trạng thái tồn kho của sản phẩm: “Còn đủ”, “Sắp hết” hoặc “Hết hàng”. | Mỗi trạng thái hiển thị một màu khác nhau |
| 14 | Text | Hiển thị “Số lượng:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. | Số lượng hiển thị màu đỏ khi trạng thái là “Hết hàng” |
| 15 | Text | Hiển thị “Định mức tối thiểu:” kèm số lượng và đơn vị tính của sản phẩm (Kg). |  |
| 16 | Text | Hiển thị “Cập nhật gần nhất:” kèm thời gian cập nhật tồn kho. | Định dạng dd/mm/yyyy hh:mm |

G1.4 · Kết quả tìm kiếm — Chọn trạng thái tồn

Hình 134: Kết quả tìm kiếm khi chọn trạng thái tồn

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm.. | Placeholder: Nhập tên sản phẩm |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị trạng thái tồn kho đã chọn. |  |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 11 | Card | Hiển thị danh sách sản phẩm theo trạng thái tồn kho đã chọn, mỗi sản phẩm là một thẻ gồm tên sản phẩm, trạng thái tồn kho, số lượng, định mức tối thiểu và thời gian cập nhật gần nhất. |  |
| 12 | Text | Hiển thị tên sản phẩm. |  |
| 13 | Tag | Hiển thị trạng thái tồn kho của sản phẩm: “Còn đủ”, “Sắp hết” hoặc “Hết hàng”. | Mỗi trạng thái hiển thị một màu khác nhau |
| 14 | Text | Hiển thị cứng “Số lượng:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. | Số lượng hiển thị màu đỏ khi trạng thái là “Hết hàng” |
| 15 | Text | Hiển thị cứng “Định mức tối thiểu:” kèm số lượng và đơn vị tính của sản phẩm (Kg). |  |
| 16 | Text | Hiển thị cứng “Cập nhật gần nhất:” kèm thời gian cập nhật tồn kho. | Định dạng dd/mm/yyyy hh:mm |

G1.5 · Kết quả tìm kiếm — Nhập từ khóa

Hình 135: Kết quả tìm kiếm khi nhập từ khóa

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị ô chọn trạng thái tồn. | Placeholder: Chọn trạng thái |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 11 | Card | Hiển thị danh sách sản phẩm có tên chứa từ khóa đã nhập, mỗi sản phẩm là một thẻ gồm tên sản phẩm, trạng thái tồn kho, số lượng, định mức tối thiểu và thời gian cập nhật gần nhất. |  |
| 12 | Text | Hiển thị tên sản phẩm. |  |
| 13 | Tag | Hiển thị trạng thái tồn kho của sản phẩm: “Còn đủ”, “Sắp hết” hoặc “Hết hàng”. | Mỗi trạng thái hiển thị một màu khác nhau |
| 14 | Text | Hiển thị cứng “Số lượng:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. | Số lượng hiển thị màu đỏ khi trạng thái là “Hết hàng” |
| 15 | Text | Hiển thị cứng “Định mức tối thiểu:” kèm số lượng và đơn vị tính của sản phẩm. |  |
| 16 | Text | Hiển thị cứng “Cập nhật gần nhất:” kèm thời gian cập nhật tồn kho. | Định dạng dd/mm/yyyy hh:mm |

G1.6 · Lỗi truy vấn mất kết nối

Hình 136: Lỗi truy vấn mất kết nối

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị ô chọn trạng thái tồn. | Placeholder: Chọn trạng thái |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 11 | Toast | Hiển thị thanh thông báo lỗi ở cuối màn hình. |  |
| 12 | Icon | Hiển thị icon dấu chấm than trong vòng tròn. |  |
| 13 | Text | Hiển thị thông báo “Có lỗi xảy ra!”. |  |

G1.7 · Không tìm thấy sản phẩm

Hình 137: Không tìm thấy sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị ô chọn trạng thái tồn. | Placeholder: Chọn trạng thái |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 11 | Card | Hiển thị khung kết quả trống khi không có sản phẩm nào khớp với từ khóa. |  |
| 12 | Icon | Hiển thị icon kính lúp. |  |
| 13 | Text | Hiển thị cứng “Không tìm thấy sản phẩm phù hợp!”. |  |

G1.8 · Không tải được danh sách sản phẩm

Hình 138: Lỗi không tải được danh sách sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 6 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 7 | Dropdown | Hiển thị ô chọn trạng thái tồn. | Placeholder: Chọn trạng thái |
| 8 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào để mở danh sách trạng thái tồn kho. |  |
| 9 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 10 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 11 | Toast | Hiển thị thanh thông báo lỗi ở cuối màn hình. |  |
| 12 | Icon | Hiển thị icon dấu chấm than trong vòng tròn. |  |
| 13 | Text | Hiển thị thông báo “Có lỗi xảy ra!”. |  |

G1.9 · Lỗi để trống

Hình 139: Lỗi để trống

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị ô trống để nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 6 | Text | Hiển thị cảnh báo “Vui lòng nhập từ khóa hoặc chọn trạng thái tồn” bên dưới ô nhập. |  |
| 7 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 8 | Dropdown | Hiển thị ô chọn để chọn trạng thái tồn. | Placeholder: Chọn trạng thái |
| 9 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 10 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 11 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 12 | Card | Hiển thị danh sách sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm và icon mũi tên. |  |
| 13 | Text | Hiển thị tên sản phẩm. |  |
| 14 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: khi nhấn vào , hệ thống hiển thị thông tin tồn kho của sản phẩm đó. |  |

G1.10 · Lỗi từ khóa không hợp lệ

Hình 140: Lỗi từ khóa không hợp lệ** **

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Tra cứu tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Tìm kiếm tồn kho”. |  |
| 4 | Text | Hiển thị cứng “Từ khóa”. |  |
| 5 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 6 | Text | Hiển thị cảnh báo “Từ khóa không hợp lệ” bên dưới ô nhập. |  |
| 7 | Text | Hiển thị cứng “Trạng thái tồn”. |  |
| 8 | Dropdown | Hiển thị ô chọn trạng thái tồn. | Placeholder: Chọn trạng thái |
| 9 | Icon | Hiển thị icon mũi tên xuống ở cuối ô chọn. Sự kiện: nhấn vào  để mở danh sách trạng thái tồn kho. |  |
| 10 | Button | Hiển thị cứng nút “Tìm kiếm” kèm icon kính lúp. Sự kiện: khi nhấn nút “Tìm kiếm”, hệ thống hiển thị kết quả. |  |
| 11 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 12 | Card | Hiển thị danh sách sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm và icon mũi tên. |  |
| 13 | Text | Hiển thị tên sản phẩm. |  |
| 14 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: khi nhấn vào , hệ thống hiển thị thông tin tồn kho của sản phẩm đó. |  |

G2 · Cập nhật tồn kho

G2.1 · Cập nhật tồn kho

Hình 141: Màn hình Cập nhật tồn kho

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Sản phẩm”. |  |
| 4 | InputText | Hiển thị ô để nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 5 | Icon | Hiển thị icon kính lúp ở đầu ô nhập. |  |
| 6 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 7 | Card | Hiển thị danh sách sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm, số lượng tồn hiện có và icon mũi tên. |  |
| 8 | Text | Hiển thị tên sản phẩm. |  |
| 9 | Text | Hiển thị “Tồn hiện có:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. |  |
| 10 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: Khi nhấn vào, hệ thống hiển thị form cập nhật |  |

G2.2 · Tìm sản phẩm cần cập nhật

Hình 142: Nhập từ khóa để tìm sản phẩm cần cập nhật

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Sản phẩm”. |  |
| 4 | InputText | Hiển thị tên sản phẩm người dùng đã nhập. |  |
| 5 | Icon | Hiển thị icon kính lúp ở đầu ô nhập. |  |
| 6 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 7 | Card | Hiển thị sản phẩm có tên chứa từ khóa đã nhập, gồm tên sản phẩm, số lượng tồn hiện có và icon mũi tên. |  |
| 8 | Text | Hiển thị tên sản phẩm. |  |
| 9 | Text | Hiển thị cứng “Tồn hiện có:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. |  |
| 10 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: Khi nhấn vào, hệ thống hiển thị form cập nhật |  |

G2.3 – G2.5 · Form cập nhật, form đã nhập và xác nhận tồn trước/sau

     

Hình 143: Form cập nhật		  Hình 135: Form đã cập nhật	    Hình 136: Xác nhận cập nhật

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung nhập liệu “Thông tin cập nhật”. |  |
| 4 | Text | Hiển thị cứng “Tên sản phẩm”. |  |
| 5 | InputText | Hiển thị tên sản phẩm đã chọn để cập nhật. | Mặc định |
| 6 | Text | Hiển thị cứng “Số lượng nhập thêm”. | Trường bắt buộc (dấu *) |
| 7 | InputText | Hiển thị ô trống nhập số lượng, cuối ô có đơn vị tính của sản phẩm cố định (Kg). | Placeholder: Nhập số lượng |
| 8 | Text | Hiển thị cứng “Ghi chú”. |  |
| 9 | InputText | Hiển thị ô nhập nhiều dòng để nhập ghi chú. Sự kiện: nhập ghi chú. | Placeholder: Nhập ghi chú (nếu cần) |
| 10 | Button | Hiển thị cứng nút “Hủy”. |  |
| 11 | Button | Hiển thị cứng nút “Lưu”. |  |
| 12 | Popup | Hiển thị hộp thoại xác nhận cập nhật ở giữa màn hình. | Nền phía sau bị làm mờ |
| 13 | Text | Hiển thị cứng tiêu đề “Xác nhận cập nhật”. |  |
| 14 | Text | Hiển thị tên sản phẩm đang cập nhật. |  |
| 15 | Card | Hiển thị khung thông tin tồn kho trước và sau khi cập nhật. |  |
| 16 | Text | Hiển thị cứng “Tồn trước cập nhật”. |  |
| 17 | Text | Hiển thị số lượng tồn kho trước khi cập nhật kèm đơn vị tính (Kg). |  |
| 18 | Text | Hiển thị cứng “Số lượng nhập thêm”. |  |
| 19 | Text | Hiển thị số lượng nhập thêm kèm dấu “+” phía trước và đơn vị tính (Kg). |  |
| 20 | Text | Hiển thị cứng “Tồn sau cập nhật”. |  |
| 21 | Text | Hiển thị số lượng tồn kho sau khi cập nhật kèm đơn vị tính (Kg). |  |
| 22 | Button | Hiển thị cứng nút “Hủy”. |  |
| 23 | Button | Hiển thị cứng nút “Xác nhận”. |  |

G2.6 · Cập nhật thành công

Hình 144: Cập nhật thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Sản phẩm”. |  |
| 4 | InputText | Hiển thị ô trống để nhập tên sản phẩm. | Placeholder: Nhập tên sản phẩm |
| 5 | Icon | Hiển thị icon kính lúp ở đầu ô nhập. |  |
| 6 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 7 | Card | Hiển thị danh sách sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm, số lượng tồn hiện có và icon mũi tên. |  |
| 8 | Text | Hiển thị tên sản phẩm. |  |
| 9 | Text | Hiển thị “Tồn hiện có:” kèm số lượng tồn kho và đơn vị tính của sản phẩm (Kg). |  |
| 10 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: Khi nhấn vào, hệ thống hiển thị form cập nhật |  |
| 11 | Toast | Hiển thị thanh thông báo thành công ở cuối màn hình. |  |
| 12 | Icon | Hiển thị icon dấu tích trong vòng tròn. |  |
| 13 | Text | Hiển thị thông báo “Cập nhật tồn kho thành công!”. |  |

G2.7 · Lỗi không tải được danh sách

Hình 145: Lỗi không tải được danh sách

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Sản phẩm”. |  |
| 4 | InputText | Hiển thị ô trống để nhập tên sản phẩm.. | Placeholder: Nhập tên sản phẩm |
| 5 | Icon | Hiển thị icon kính lúp ở đầu ô nhập. |  |
| 6 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 7 | Toast | Hiển thị thanh thông báo lỗi ở cuối màn hình. |  |
| 8 | Icon | Hiển thị icon dấu chấm than trong vòng tròn. |  |
| 9 | Text | Hiển thị thông báo “Có lỗi xảy ra!”. |  |

G2.8 · Từ khóa không hợp lệ

Hình 146: Lỗi từ khóa không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Sản phẩm”. |  |
| 4 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 5 | Icon | Hiển thị icon kính lúp ở đầu ô nhập. |  |
| 6 | Icon | Hiển thị icon dấu X ở cuối ô nhập. Sự kiện: khi nhấn vào icon dấu X, hệ thống xóa từ khóa đang nhập. |  |
| 7 | Text | Hiển thị cảnh báo “Từ khóa không hợp lệ” bên dưới khung tìm kiếm. |  |
| 8 | Text | Hiển thị cứng tiêu đề “Danh sách sản phẩm”. |  |
| 9 | Card | Hiển thị danh sách sản phẩm, mỗi sản phẩm là một thẻ gồm tên sản phẩm, số lượng tồn hiện có và icon mũi tên. |  |
| 10 | Text | Hiển thị tên sản phẩm. |  |
| 11 | Text | Hiển thị “Tồn hiện có:” kèm số lượng tồn kho và đơn vị tính của sản phẩm. |  |
| 12 | Icon | Hiển thị icon mũi tên sang phải ở cuối thẻ. Sự kiện: Khi nhấn vào, hệ thống hiển thị form cập nhật |  |

G2.9 · Không tìm thấy sản phẩm

Hình 147: Không tìm thấy sản phẩm

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung tìm kiếm “Sản phẩm”. |  |
| 4 | InputText | Hiển thị từ khóa người dùng đã nhập. |  |
| 5 | Icon | Hiển thị icon kính lúp ở đầu ô nhập. |  |
| 6 | Icon | Hiển thị icon dấu X ở cuối ô nhập. Sự kiện: khi nhấn vào icon dấu X, hệ thống xóa từ khóa đang nhập. |  |
| 7 | Text | Hiển thị cứng tiêu đề “Kết quả tìm kiếm”. |  |
| 8 | Card | Hiển thị khung kết quả trống khi không có sản phẩm nào khớp với từ khóa. |  |
| 9 | Icon | Hiển thị icon kính lúp. |  |
| 10 | Text | Hiển thị cứng “Không tìm thấy sản phẩm phù hợp!”. |  |

G2.10 · Lỗi số lượng không hợp lệ

Hình 148: Lỗi số lượng nhập không hợp lệ

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung nhập liệu “Thông tin cập nhật”. |  |
| 4 | Text | Hiển thị cứng “Tên sản phẩm”. |  |
| 5 | InputText | Hiển thị tên sản phẩm đã chọn để cập nhật. | Mặc định |
| 6 | Text | Hiển thị cứng “Số lượng nhập thêm”. | Trường bắt buộc (dấu *) |
| 7 | InputText | Hiển thị số lượng nhập thêm người dùng đã nhập, cuối ô có đơn vị tính của sản phẩm cố định (Kg). | Ví dụ đơn vị tính: Kg |
| 8 | Text | Hiển thị cảnh báo “Số lượng không hợp lệ” bên dưới ô nhập. |  |
| 9 | Text | Hiển thị cứng “Ghi chú”. |  |
| 10 | InputText | Hiển thị ô nhập nhiều dòng trống như hình trên. | Placeholder: Nhập ghi chú (nếu cần) |
| 11 | Button | Hiển thị cứng nút “Hủy”. |  |
| 12 | Button | Hiển thị cứng nút “Lưu”. |  |

G2.11 · Lỗi mất kết nối

Hình 149: Lỗi mất kết nối khi đang nhập

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Icon | Hiển thị icon mũi tên. Sự kiện: khi nhấn vào icon mũi tên sẽ đưa đến trang trước đó. |  |
| 2 | Text | Hiển thị cứng tiêu đề “Cập nhật tồn kho”. |  |
| 3 | Text | Hiển thị cứng tiêu đề khung nhập liệu “Thông tin cập nhật”. |  |
| 4 | Text | Hiển thị cứng “Tên sản phẩm”. |  |
| 5 | InputText | Hiển thị tên sản phẩm đã chọn để cập nhật. | Mặc định |
| 6 | Text | Hiển thị cứng “Số lượng nhập thêm”. | Trường bắt buộc (dấu *) |
| 7 | InputText | Hiển thị số lượng nhập thêm người dùng đã nhập, cuối ô có đơn vị tính của sản phẩm cố định (Kg). |  |
| 8 | Text | Hiển thị cứng “Ghi chú”. |  |
| 9 | InputText | Hiển thị ghi chú người dùng đã nhập như hình trên. |  |
| 10 | Toast | Hiển thị thanh thông báo lỗi ở cuối màn hình. |  |
| 11 | Icon | Hiển thị icon dấu chấm than trong vòng tròn. |  |
| 12 | Text | Hiển thị thông báo “Có lỗi xảy ra!”. |  |

H · Đăng nhập

H1 · Đăng nhập và trang chủ theo vai trò

H1.1 · Đăng nhập — Mặc định

Hình 150: Đăng nhập — Mặc định

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “CỬA HÀNG HẢI SẢN KHÔ” |  |
| 2 | Text | Hiển thị cứng “NT DRIED SEAFOOD” |  |
| 3 | Text | Hiển thị cứng “Đăng nhập” |  |
| 4 | Text | Hiển thị cứng “Nhập thông tin tài khoản để tiếp tục.” |  |
| 5 | Text | Hiển thị cứng “Tên đăng nhập” |  |
| 6 | InputText | Sự kiện: nhập số điện thoại của tài khoản |  |
| 7 | Icon | Hiển thị cứng icon điện thoại ở đầu bên trái ô nhập |  |
| 8 | Text | Hiển thị cứng chữ gợi ý “Nhập số điện thoại” | Placeholder, mất đi khi người dùng bắt đầu nhập |
| 9 | Text | Hiển thị cứng “Tên đăng nhập là số điện thoại.” | Dòng gợi ý dưới ô nhập |
| 10 | Text | Hiển thị cứng “Mật khẩu” |  |
| 11 | InputText | Sự kiện: nhập mật khẩu của tài khoản |  |
| 12 | Icon | Hiển thị cứng icon ổ khóa (màu xám) ở đầu bên trái ô nhập |  |
| 13 | Text | Hiển thị cứng chữ gợi ý “Nhập mật khẩu” | Placeholder, mất đi khi người dùng bắt đầu nhập |
| 14 | Button | Hiển thị cứng icon con mắt gạch chéo ở cuối bên phải ô nhập mật khẩu Sự kiện: Khi nhấn sẽ ẩn/hiện mật khẩu đã nhập |  |
| 15 | Button | Sự kiện: Khi nhấn sẽ kiểm tra thông tin vừa nhập: - Bỏ trống một hoặc hai ô: viền đỏ và hiển thị “Không được để trống” dưới ô tương ứng - Sai tên đăng nhập hoặc mật khẩu: hiển thị khung báo lỗi “Tên đăng nhập hoặc mật khẩu không đúng” - Đúng: chuyển đến trang chủ theo quyền của tài khoản (Chủ cửa hàng, Nhân viên bán hàng hoặc Nhân viên kho) |  |
| 16 | Text | Hiển thị cứng “Sử dụng tài khoản do Chủ cửa hàng cấp. Liên hệ Chủ cửa hàng khi cần hỗ trợ.” | Có icon thông tin (i) phía trước |

 

H1.2 · Đăng nhập — Bỏ trống hai trường

Hình 151: Đăng nhập — Bỏ trống hai trường

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập có viền đỏ khi để trống |  |
| 2 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 3 | InputText | Ô mật khẩu có viền đỏ khi để trống |  |
| 4 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |

 

H1.3 · Đăng nhập — Sai thông tin

Hình 152: Đăng nhập — Sai thông tin

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập hiển thị số điện thoại đã nhập |  |
| 2 | InputText | Ô mật khẩu hiển thị nội dung đã nhập dưới dạng dấu chấm | Viền đỏ khi đăng nhập sai thông tin |
| 3 | Text | Hiển thị cứng “Tên đăng nhập hoặc mật khẩu không đúng” trong khung nền hồng (kèm icon cảnh báo, chữ đậm đỏ) | Chỉ hiển thị khi đăng nhập sai thông tin |

 

H1.4 · Trang chủ — Chủ cửa hàng

Hình 153: Trang chủ — Chủ cửa hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Xin chào!” |  |
| 2 | Text | Hiển thị cứng “Chủ cửa hàng” (kèm icon cửa hàng) | Nhãn vai trò của tài khoản đang đăng nhập |
| 3 | Text | Hiển thị cứng “Chúc bạn một ngày làm việc hiệu quả.” |  |
| 4 | Text | Hiển thị cứng “Công việc của bạn” |  |
| 5 | Icon | Hiển thị cứng icon hộp trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 6 | Button | Hiển thị cứng chữ “Quản lý sản phẩm” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý sản phẩm |  |
| 7 | Icon | Hiển thị cứng mũi tên “>” ở bên phải nút, báo hiệu nút dẫn đến màn hình khác |  |
| 8 | Icon | Hiển thị cứng icon người dùng trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 9 | Button | Hiển thị cứng chữ “Quản lý tài khoản và phân quyền” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý tài khoản và phân quyền |  |
| 10 | Icon | Hiển thị cứng icon biểu đồ trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 11 | Button | Hiển thị cứng chữ “Báo cáo doanh thu / lợi nhuận” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Báo cáo doanh thu / lợi nhuận |  |
| 12 | Icon | Hiển thị cứng icon khách hàng trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 13 | Button | Hiển thị cứng chữ “Quản lý khách hàng” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý khách hàng |  |
| 14 | Icon | Hiển thị cứng icon lớp xếp chồng trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 15 | Button | Hiển thị cứng chữ “Xem số lượng tồn kho” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Xem số lượng tồn kho |  |
| 16 | Icon | Hiển thị cứng icon bảng ghi chép trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 17 | Button | Hiển thị cứng chữ “Quản lý đơn hàng” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý đơn hàng |  |
| 18 | Icon | Hiển thị cứng icon nhà kho trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 19 | Button | Hiển thị cứng chữ “Quản lý tồn kho” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý tồn kho |  |
| 20 | Text | Hiển thị cứng “Các chức năng được hiển thị theo quyền của tài khoản.” | Có icon thông tin (i) phía trước |
| 21 | Icon | Hiển thị cứng icon đăng xuất, nằm bên trái chữ “Đăng xuất” |  |
| 22 | Button | Hiển thị cứng nút “Đăng xuất” Sự kiện: Khi nhấn sẽ đăng xuất và quay về màn hình Đăng nhập |  |

 

H1.5 · Trang chủ — Nhân viên kho

Hình 154: Trang chủ — Nhân viên kho

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Nhân viên kho” (kèm icon người dùng) |  |

 

H1.6 · Trang chủ — Nhân viên bán hàng

Hình 155: Trang chủ — Nhân viên bán hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Nhãn hiển thị vai trò của tài khoản đang đăng nhập: “Nhân viên bán hàng”, kèm biểu tượng người dùng, |  |
| 2 | Icon | Biểu tượng “Thêm khách hàng” |  |
| 3 | Button | Mục chức năng “Thêm khách hàng” |  |
| 4 | Icon | Biểu tượng “Tra cứu khách hàng” |  |
| 5 | Button | Mục chức năng “Tra cứu khách hàng” |  |
| 6 | Icon | Biểu tượng “Sửa thông tin khách hàng” |  |
| 7 | Button | Mục chức năng “Sửa thông tin khách hàng” |  |

I · Đăng xuất

I1 · Xác nhận đăng xuất theo vai trò (UC_09)

I1.1 · Xác nhận đăng xuất – Chủ cửa hàng

Hình 156: Xác nhận đăng xuất – Chủ cửa hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị vai trò “Chủ cửa hàng” của tài khoản đang sử dụng. |  |
| 2 | Dialog | Hiển thị hộp thoại xác nhận khi người dùng chọn “Đăng xuất” ở Trang chủ. |  |
| 3 | Icon | Hiển thị biểu tượng dấu chấm than trong hộp thoại. |  |
| 4 | Text | Hiển thị tiêu đề “Đăng xuất”. |  |
| 5 | Text | Hiển thị câu hỏi “Bạn có chắc muốn đăng xuất?”. |  |
| 6 | Button | Nút “Hủy”. Khi nhấn, hệ thống đóng hộp thoại và giữ nguyên phiên làm việc. | Luồng 4a |
| 7 | Button | Nút “Đăng xuất”. Khi nhấn, hệ thống hủy phiên, xóa thông tin đăng nhập, ghi nhật ký và chuyển về màn hình Đăng nhập nếu thành công. | Main flow |
| 8 | Button | Nút “Đăng xuất” trên Trang chủ. Khi nhấn, hệ thống kiểm tra dữ liệu chưa lưu rồi mở hộp thoại xác nhận. | Trigger |

 

I1.2 · Xác nhận đăng xuất – Nhân viên bán hàng

Hình 157: Xác nhận đăng xuất – Nhân viên bán hàng

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị vai trò “Nhân viên bán hàng”. |  |
| 2 | Dialog | Hiển thị hộp thoại xác nhận khi người dùng chọn “Đăng xuất” ở Trang chủ. |  |
| 3 | Icon | Hiển thị biểu tượng dấu chấm than trong hộp thoại. |  |
| 4 | Text | Hiển thị tiêu đề “Đăng xuất”. |  |
| 5 | Text | Hiển thị câu hỏi “Bạn có chắc muốn đăng xuất?”. |  |
| 6 | Button | Nút “Hủy”. Khi nhấn, hệ thống đóng hộp thoại và giữ nguyên phiên làm việc. |  |
| 7 | Button | Nút “Đăng xuất”. Khi nhấn, hệ thống hủy phiên, xóa thông tin đăng nhập, ghi nhật ký và chuyển về màn hình Đăng nhập nếu thành công. |  |

 

I1.3 · Xác nhận đăng xuất – Nhân viên kho

Hình 158: Xác nhận đăng xuất – Nhân viên kho

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị vai trò “Nhân viên kho”. |  |
| 2 | Dialog | Hiển thị hộp thoại xác nhận khi người dùng chọn “Đăng xuất” ở Trang chủ. |  |
| 3 | Icon | Hiển thị biểu tượng dấu chấm than trong hộp thoại. |  |
| 4 | Text | Hiển thị tiêu đề “Đăng xuất”. |  |
| 5 | Text | Hiển thị câu hỏi “Bạn có chắc muốn đăng xuất?”. |  |
| 6 | Button | Nút “Hủy”. Khi nhấn, hệ thống đóng hộp thoại và giữ nguyên phiên làm việc. |  |
| 7 | Button | Nút “Đăng xuất”. Khi nhấn, hệ thống hủy phiên, xóa thông tin đăng nhập, ghi nhật ký và chuyển về màn hình Đăng nhập nếu thành công. |  |
| 8 | Button | Nút “Đăng xuất” trên Trang chủ. Khi nhấn, hệ thống kiểm tra dữ liệu chưa lưu rồi mở hộp thoại xác nhận. |  |

 

I2 · Kết quả, lỗi và hủy đăng xuất

I2.1 · Đã lưu nháp và xác nhận đăng xuất

Hình 159: Đã lưu nháp và xác nhận đăng xuất

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị vai trò “Chủ cửa hàng” của tài khoản đang sử dụng. |  |
| 2 | Dialog | Hiển thị hộp thoại xác nhận khi người dùng chọn “Đăng xuất” ở Trang chủ. |  |
| 3 | Text | Hiển thị tiêu đề “Đăng xuất”. |  |
| 4 | Text | Hiển thị câu hỏi “Bạn có chắc muốn đăng xuất?”. |  |
| 5 | Toast | Hiển thị thông báo “Dữ liệu đang nhập đã được lưu nháp” sau khi hệ thống tự lưu dữ liệu chưa lưu. | Luồng 2a; tiếp tục xác nhận |
| 6 | Button | Nút “Hủy”. Khi nhấn, hệ thống đóng hộp thoại và giữ nguyên phiên làm việc. |  |
| 7 | Button | Nút “Đăng xuất”. Khi nhấn, hệ thống hủy phiên, xóa thông tin đăng nhập, ghi nhật ký và chuyển về màn hình Đăng nhập nếu thành công. |  |
| 8 | Button | Nút “Đăng xuất” trên Trang chủ. Khi nhấn, hệ thống kiểm tra dữ liệu chưa lưu rồi mở hộp thoại xác nhận. |  |

 

I2.2 · Thông báo lỗi khi đăng xuất

Hình 160: Thông báo lỗi khi đăng xuất

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Toast | Hiển thị thông báo “Có lỗi xảy ra” khi hủy phiên thất bại hoặc mất kết nối. | Luồng 5a |
| 2 | Button | Nút “Đăng xuất” trên Trang chủ; như hình 1.1, STT 8. |  |

 

I2.3 · Màn hình Đăng nhập sau khi đăng xuất thành công

Hình 161: Màn hình Đăng nhập sau khi đăng xuất thành công

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị tiêu đề “Đăng nhập” sau khi hệ thống kết thúc phiên làm việc. | Post-condition |
| 2 | InputText | Hiển thị nhãn “Tên đăng nhập” và ô nhập số điện thoại. | Placeholder: Nhập số điện thoại |
| 3 | InputPassword | Hiển thị nhãn “Mật khẩu”, ô nhập và biểu tượng ẩn/hiện mật khẩu. |  |
| 4 | Button | Hiển thị nút “Đăng nhập” để người dùng đăng nhập lại khi cần. | Thuộc UC Đăng nhập |

 

I2.4 · Trang chủ sau khi nhấn Hủy

Hình 162: Trang chủ sau khi nhấn Hủy

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Tag | Hiển thị vai trò “Chủ cửa hàng”; như hình 1.1, STT 1. |  |
| 2 | Card | Hiển thị nhóm chức năng được phân quyền trên Trang chủ; vẫn giữ nguyên sau khi người dùng nhấn “Hủy”. | Không đăng xuất |
| 3 | Button | Nút “Đăng xuất” vẫn hiển thị để người dùng có thể bắt đầu lại thao tác; như hình 1.1, STT 8. |  |

 **G1. Đăng nhập mặc định**

	

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “CỬA HÀNG HẢI SẢN KHÔ” |  |
| 2 | Text | Hiển thị cứng “NT DRIED SEAFOOD” |  |
| 3 | Text | Hiển thị cứng “Đăng nhập” |  |
| 4 | Text | Hiển thị cứng “Nhập thông tin tài khoản để tiếp tục.” |  |
| 5 | Text | Hiển thị cứng “Tên đăng nhập” |  |
| 6 | InputText | Sự kiện: nhập số điện thoại của tài khoản |  |
| 7 | Icon | Hiển thị cứng icon điện thoại ở đầu bên trái ô nhập |  |
| 8 | Text | Hiển thị cứng chữ gợi ý “Nhập số điện thoại” | Placeholder, mất đi khi người dùng bắt đầu nhập |
| 9 | Text | Hiển thị cứng “Tên đăng nhập là số điện thoại.” | Dòng gợi ý dưới ô nhập |
| 10 | Text | Hiển thị cứng “Mật khẩu” |  |
| 11 | InputText | Sự kiện: nhập mật khẩu của tài khoản |  |
| 12 | Icon | Hiển thị cứng icon ổ khóa (màu xám) ở đầu bên trái ô nhập |  |
| 13 | Text | Hiển thị cứng chữ gợi ý “Nhập mật khẩu” | Placeholder, mất đi khi người dùng bắt đầu nhập |
| 14 | Button | Hiển thị cứng icon con mắt gạch chéo ở cuối bên phải ô nhập mật khẩu Sự kiện: Khi nhấn sẽ ẩn/hiện mật khẩu đã nhập |  |
| 15 | Button | Sự kiện: Khi nhấn sẽ kiểm tra thông tin vừa nhập: - Bỏ trống một hoặc hai ô: viền đỏ và hiển thị “Không được để trống” dưới ô tương ứng - Sai tên đăng nhập hoặc mật khẩu: hiển thị khung báo lỗi “Tên đăng nhập hoặc mật khẩu không đúng” - Đúng: chuyển đến trang chủ theo quyền của tài khoản (Chủ cửa hàng, Nhân viên bán hàng hoặc Nhân viên kho) |  |
| 16 | Text | Hiển thị cứng “Sử dụng tài khoản do Chủ cửa hàng cấp. Liên hệ Chủ cửa hàng khi cần hỗ trợ.” | Có icon thông tin (i) phía trước |

**G2. Đăng nhập bị bỏ trống**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập có viền đỏ khi để trống |  |
| 2 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 3 | InputText | Ô mật khẩu có viền đỏ khi để trống |  |
| 4 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |

**G3. Đăng nhập sai thông tin**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập hiển thị số điện thoại đã nhập |  |
| 2 | InputText | Ô mật khẩu hiển thị nội dung đã nhập dưới dạng dấu chấm | Viền đỏ khi đăng nhập sai thông tin |
| 3 | Text | Hiển thị cứng “Tên đăng nhập hoặc mật khẩu không đúng” trong khung nền hồng (kèm icon cảnh báo, chữ đậm đỏ) | Chỉ hiển thị khi đăng nhập sai thông tin |

**G4. Trang chủ chủ cửa hàng**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Xin chào!” |  |
| 2 | Text | Hiển thị cứng “Chủ cửa hàng” (kèm icon cửa hàng) | Nhãn vai trò của tài khoản đang đăng nhập |
| 3 | Text | Hiển thị cứng “Chúc bạn một ngày làm việc hiệu quả.” |  |
| 4 | Text | Hiển thị cứng “Công việc của bạn” |  |
| 5 | Icon | Hiển thị cứng icon hộp trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 6 | Button | Hiển thị cứng chữ “Quản lý sản phẩm” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý sản phẩm |  |
| 7 | Icon | Hiển thị cứng mũi tên “>” ở bên phải nút, báo hiệu nút dẫn đến màn hình khác |  |
| 8 | Icon | Hiển thị cứng icon người dùng trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 9 | Button | Hiển thị cứng chữ “Quản lý tài khoản và phân quyền” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý tài khoản và phân quyền |  |
| 10 | Icon | Hiển thị cứng icon biểu đồ trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 11 | Button | Hiển thị cứng chữ “Báo cáo doanh thu / lợi nhuận” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Báo cáo doanh thu / lợi nhuận |  |
| 12 | Icon | Hiển thị cứng icon khách hàng trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 13 | Button | Hiển thị cứng chữ “Quản lý khách hàng” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý khách hàng |  |
| 14 | Icon | Hiển thị cứng icon lớp xếp chồng trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 15 | Button | Hiển thị cứng chữ “Xem số lượng tồn kho” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Xem số lượng tồn kho |  |
| 16 | Icon | Hiển thị cứng icon bảng ghi chép trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 17 | Button | Hiển thị cứng chữ “Quản lý đơn hàng” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý đơn hàng |  |
| 18 | Icon | Hiển thị cứng icon nhà kho trong ô vuông nền vàng nhạt ở bên trái nút |  |
| 19 | Button | Hiển thị cứng chữ “Quản lý tồn kho” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Quản lý tồn kho |  |
| 20 | Text | Hiển thị cứng “Các chức năng được hiển thị theo quyền của tài khoản.” | Có icon thông tin (i) phía trước |
| 21 | Icon | Hiển thị cứng icon đăng xuất, nằm bên trái chữ “Đăng xuất” |  |
| 22 | Button | Hiển thị cứng nút “Đăng xuất” Sự kiện: Khi nhấn sẽ đăng xuất và quay về màn hình Đăng nhập |  |

 

**G5. Trang chủ nhân viên kho**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Nhân viên kho” (kèm icon người dùng) |  |

 

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Nhãn hiển thị vai trò của tài khoản đang đăng nhập: “Nhân viên bán hàng”, kèm biểu tượng người dùng, |  |
| 2 | Icon | Biểu tượng “Thêm khách hàng” |  |
| 3 | Button | Mục chức năng “Thêm khách hàng” |  |
| 4 | Icon | Biểu tượng “Tra cứu khách hàng” |  |
| 5 | Button | Mục chức năng “Tra cứu khách hàng” |  |
| 6 | Icon | Biểu tượng “Sửa thông tin khách hàng” |  |
| 7 | Button | Mục chức năng “Sửa thông tin khách hàng” |  |

 

 

**H1. Danh sách tài khoản**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Hiển thị cứng icon menu (ba gạch ngang) Sự kiện: khi nhấn vào icon, hệ thống hiển thị danh sách chức năng của hệ thống. |  |
| 2 | Text | Hiển thị cứng “Quản lý tài khoản và phân quyền” |  |
| 3 | Button | Hiển thị cứng nút nền nâu “Thêm tài khoản” Sự kiện: Khi nhấn sẽ chuyển đến màn hình Thêm tài khoản |  |
| 4 | Button | Hiển thị cứng nút nền đỏ “Xóa tài khoản” |  |
| 5 | Text | Hiển thị cứng “Tài khoản nhân viên” |  |
| 6 | Text | Hiển thị số lượng tài khoản đang có trong danh sách |  |
| 7 | List | Hiển thị mỗi tài khoản nhân viên là một thẻ Sự kiện: Khi nhấn vào thẻ sẽ chọn tài khoản đó |  |
| 8 | Icon | Hiển thị cứng ô tròn ở bên trái thẻ; khi thẻ được chọn, ô tròn có chấm nâu ở giữa |  |
| 9 | Text | Hiển thị tên nhân viên (ví dụ: Nguyễn Thị Lan) |  |
| 10 | Text | Hiển thị số điện thoại, cũng là tên đăng nhập (ví dụ: 0912345678) |  |
| 11 | Text | Hiển thị vai trò của tài khoản trong nhãn nền vàng (Nhân viên bán hàng hoặc Nhân viên kho) |  |

**H2. Thêm tài khoản**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng “Thêm tài khoản” |  |
| 2 | Text | Hiển thị cứng “* Thông tin bắt buộc” | Các trường có dấu * là bắt buộc nhập |
| 3 | Text | Hiển thị cứng “Tên đăng nhập *” |  |
| 4 | InputText | Hiển thị cứng ô trống như hình trên (có icon điện thoại) Sự kiện: nhập số điện thoại làm tên đăng nhập | Placeholder: Nhập số điện thoại |
| 5 | Text | Hiển thị cứng “Tên đăng nhập là số điện thoại.” | Dòng gợi ý dưới ô nhập |
| 6 | Text | Hiển thị cứng “Mật khẩu *” |  |
| 7 | InputText | Hiển thị cứng ô trống như hình trên (có icon ổ khóa và icon con mắt) Sự kiện: nhập mật khẩu; khi nhấn icon con mắt sẽ ẩn/hiện mật khẩu | Placeholder: Nhập mật khẩu |
| 8 | Text | Hiển thị cứng “Tên nhân viên *” |  |
| 9 | InputText | Hiển thị cứng ô trống như hình trên (có icon người dùng) Sự kiện: nhập tên nhân viên | Placeholder: Nhập tên nhân viên |
| 10 | Text | Hiển thị cứng “Vai trò *” |  |
| 11 | Radio | Hiển thị cứng lựa chọn “ Nhân viên bán hàng” | Chỉ chọn được một vai trò |
| 12 | Radio | Hiển thị cứng lựa chọn “Nhân viên kho” |  |
| 13 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn sẽ hủy việc thêm và quay về màn hình (H1) |  |
| 14 | Button | Hiển thị cứng nút nền nâu “Lưu” Sự kiện: Khi nhấn sẽ kiểm tra thông tin |  |

**H3. Lỗi bỏ trống**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập có viền đỏ khi để trống |  |
| 2 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 3 | InputText | Ô mật khẩu có viền đỏ khi để trống |  |
| 4 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 5 | InputText | Ô tên nhân viên có viền đỏ khi để trống |  |
| 6 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |
| 7 | Radio | Hai lựa chọn vai trò có viền đỏ khi chưa chọn vai trò |  |
| 8 | Text | Hiển thị cứng “Không được để trống” (kèm icon cảnh báo, chữ đỏ) |  |

**H4. Trùng tên đăng nhập**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | InputText | Ô tên đăng nhập hiển thị giá trị đã nhập (ví dụ: 0912345678), viền đỏ | Viền đỏ khi tên đăng nhập trùng |
| 2 | Text | Hiển thị cứng “Tên đăng nhập đã tồn tại” (kèm icon cảnh báo, chữ đỏ) |  |
| 3 | InputText | Ô mật khẩu hiển thị nội dung đã nhập dưới dạng dấu chấm |  |
| 4 | InputText | Ô tên nhân viên hiển thị tên đã nhập (ví dụ: Phạm Hoàng An) |  |
| 5 | Radio | Lựa chọn vai trò đã chọn (ví dụ: “Nhân viên kho”): ô tròn có chấm nâu, thẻ nền vàng, viền nâu |  |

**H5. Lỗi lưu tài khoản**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Hiển thị cứng thông báo nền đỏ “Có lỗi xảy ra!” (kèm icon cảnh báo) ở cuối màn hình | Hiển thị khi lưu tài khoản không thành công; các trường vẫn giữ nội dung đã nhập |

**H6. Thêm thành công**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Text | Số lượng tài khoản tăng lên sau khi thêm (ví dụ: “4 tài khoản”) |  |
| 2 | List | Tài khoản vừa thêm xuất hiện ở cuối danh sách (ví dụ: Phạm Hoàng An – 0934567890 – Nhân viên kho) |  |
| 3 | Text | Hiển thị thông báo nền vàng nhạt “Cập nhật thành công!” (kèm icon dấu tích) ở cuối màn hình |  |

**H7. Tiếp tục từ H1**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Button | Nút “Thêm tài khoản” chuyển sang màu xám và không nhấn được khi đã chọn một tài khoản |  |
| 2 | List | Thẻ tài khoản được chọn có nền vàng |  |
| 3 | Icon | Ô tròn của tài khoản được chọn có chấm nâu ở giữa Sau đó bấm nút xóa tài khoản |  |

**H8. Hiển thị hộp thoại**

| **STT** | **Loại** | **Mô tả** | **Ghi chú** |
| --- | --- | --- | --- |
| 1 | Dialog | Hộp thoại xác nhận hiển thị giữa màn hình, nền phía sau bị làm mờ |  |
| 2 | Text | Hiển thị cứng “Bạn có chắc muốn xóa tài khoản này ?” |  |
| 3 | Text | Khung nền vàng nhạt hiển thị tên và số điện thoại của tài khoản đã chọn (ví dụ: Trần Văn Minh – 0987654321) |  |
| 4 | Text | Hiển thị cứng “Tài khoản bị xóa không đăng nhập được. Dữ liệu đơn hàng và lịch sử vẫn được giữ nguyên.” |  |
| 5 | Button | Hiển thị cứng nút “Hủy” Sự kiện: Khi nhấn sẽ đóng hộp thoại và không xóa tài khoản |  |
| 6 | Button | Hiển thị cứng nút  “Xác nhận” Sự kiện: Khi nhấn sẽ xóa tài khoản, đóng hộp thoại và quay về danh sách có thông báo “Cập nhật thành công!” |  |

**H9. Xóa tài khoản thành công**

**H10. Bấm nút hủy ở H8**