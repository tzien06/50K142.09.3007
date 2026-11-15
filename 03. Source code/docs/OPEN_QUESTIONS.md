# Điểm cần xác nhận — Prompt 1

## Bổ sung theo phản hồi sản phẩm và đơn hàng ngày 14/11/2026

- Mã được nhắc trong phản hồi là mã sản phẩm: lấy từ đầu tiên của tên, bỏ dấu, viết hoa, tối đa 3 chữ; thêm số để đủ 5 ký tự (`CA001`, `MUC01`). Giữ nguyên mã sản phẩm cũ và mã đơn `DH` + 5 số. Tiền tố 3 chữ có tối đa 99 số, không quay vòng ghi đè mã đã dùng.
- A2.1: đơn vị mặc định `kg`, khóa trên form và phía server; không sửa dữ liệu sản phẩm đã có.
- F2.2: dấu “−” thu gọn phần chỉnh sửa về F2.1, giữ sản phẩm và các thay đổi hợp lệ trong giỏ; không xóa sản phẩm. Giá trị chưa hợp lệ không thay thế dữ liệu hợp lệ trước đó.
- Đơn đã hoàn tất/đã xóa vẫn bị khóa Sửa/Xóa; thao tác vào nút khóa hiển thị lý do ở cuối màn hình. Server tiếp tục kiểm tra trạng thái.
- F1.10: nút quay lại dẫn đến Tra cứu đơn hàng.

Các mặc định dưới đây được ghi trước khi triển khai. Chưa triển khai nghiệp vụ của các nhóm UC sau.

1. Sinh mã sản phẩm theo nhóm nào? Dùng bộ cấp mã nhận tiền tố chữ hoa 1–3 ký tự + số để đủ 5 ký tự (CA001, MUC01); chưa tự suy luận tiền tố từ tên. Mã đơn DH + 5 số; khách KH + 8 số. Lịch sử giá/tồn dùng 6 chữ số; chi tiết đơn CT + 8 số. Quy tắc tiền tố và mã lịch sử cần nhóm xác nhận. Bộ đếm khóa trong transaction và bỏ qua mã đã nhập.
2. Giá theo nhóm và ngưỡng sỉ: giữ bốn mức giá và ngưỡng trong model; chưa áp dụng thuật toán bán hàng ở Prompt 1. Đề xuất theo mục 10 SRS_SUMMARY, cần chốt ở UC_06.
3. Địa chỉ khách không bắt buộc: dùng chuỗi rỗng, không NULL. Ghi chú cho phép NULL.
4. Quyền: mọi nhân viên bị ẩn giá nhập; NVBH bị ẩn SĐT và tổng đơn/doanh thu khách; NV kho chỉ truy cập tồn kho. NVBH có quyền tra cứu sản phẩm theo SRS dù trang chủ Figma không có lối tắt này.
5. SRS không chỉ định cấu trúc Draft: dùng JSON theo tài khoản + khóa form, mỗi form một bản nháp; không lưu mật khẩu. Prompt 1 cung cấp cơ chế lưu/đọc nháp, các form nghiệp vụ sẽ tích hợp sau. Không dùng tham số URL để giả lập lỗi hoặc lưu nháp.
6. Hộp đăng xuất trong ảnh I1.x có nền kem, khác mô tả hộp trắng: ưu tiên ảnh, dùng biến thể nền kem. Lỗi I2.2 dùng đúng chữ trong ảnh «Có lỗi xảy ra».
7. Chính sách mật khẩu/giới hạn đăng nhập chưa quy định: dùng băm và validator mặc định Django; chưa tự đặt khóa tài khoản. Tài khoản không hoạt động nhận lỗi đăng nhập chung.
8. bootstrap_prod: chỉ tạo ba vai trò/bốn nhóm; tạo Chủ khi có biến môi trường BOOTSTRAP_OWNER_PHONE và BOOTSTRAP_OWNER_PASSWORD. Không tự tạo mật khẩu mặc định trên production.
9. Doanh thu, bán vượt tồn và QR: giữ các đề xuất mục 10 SRS_SUMMARY để xác nhận khi làm nhóm tương ứng, chưa triển khai ở bước này.
10. Môi trường hiện tại chỉ có Python 3.13; dự án nhắm Python 3.12 theo yêu cầu. Kiểm thử tại máy này phải ghi rõ 3.13, chưa được coi là đã xác minh trên 3.12.

## Prompt 2 — Sản phẩm

1. **Đã chốt theo yêu cầu bổ sung:** mã được sinh sau khi nhập xong tên (rời ô tên), lấy hai chữ cái đầu của từ đầu tiên, bỏ dấu: Cá mập → CA001, Mực → MU001, Tôm → TO001. Mã cũ MUC/TOM giữ nguyên, không đổi khi sửa tên sản phẩm đã lưu. Tên không có hai chữ cái ASCII dùng tiền tố SP (mặc định cần xác nhận cho trường hợp này).
2. Mã được giữ chỗ sau khi nhập tên, ký theo tài khoản và kiểm tra lại ở server. Đổi tên sang tiền tố khác sẽ cấp mã tương ứng; gọi lại cùng tiền tố giữ mã cũ. Hủy có thể để trống số trong dãy; không tái sử dụng mã đã cấp. Chưa nhập tên thì mã trống; mở form không làm tăng bộ đếm.
3. A3.x không có Số lượng đạt mức sỉ trên form sửa: giữ giá trị hiện tại, không nhận thay đổi trường này từ POST. Form thêm có đủ 8 trường bắt buộc.
4. Phân trang 4 sản phẩm/trang. A1.2 vẽ ba trang dù chỉ có hai kết quả: chỉ hiển thị số trang thật; không tạo trang rỗng. Tìm tên theo Unicode NFC + casefold, vẫn phân biệt dấu tiếng Việt.
5. Form thêm bắt đầu trống, đơn vị mặc định hiển thị `Kg`; các ví dụ như «Cá chỉ vàng», «230.000» trong ảnh được dùng làm placeholder. Dữ liệu lỗi không được tự thay bằng ví dụ. Tiền chấp nhận số nguyên hoặc dấu chấm nhóm nghìn, không nhận phần thập phân.
6. Không có ảnh lỗi tải chi tiết/form sửa: dùng thanh lỗi và nút quay lại cùng bộ giao diện. Lỗi CSDL trả 503, lỗi dữ liệu giữ form; không thêm URL/tham số giả lập lỗi vào sản phẩm thật.
7. Nháp thêm/sửa sản phẩm chỉ Chủ được lưu/đọc, cách ly từng sản phẩm. Nháp cho phép lưu giá Chủ đang nhập; không cung cấp cho nhân viên. Sau khi lưu thành công, xóa nháp tương ứng. Hủy quay lại danh sách, không tự lưu thay đổi vào Product.

## Prompt 3 — Tài khoản

1. B1.1/B1.7 có hai nút cùng hàng trên danh sách; B1.2 chuyển sang form chỉ còn thanh tiêu đề. Làm theo ảnh: Thêm mở form trong cùng chức năng, Xóa dùng tài khoản radio đang chọn; chọn xong vô hiệu nút Thêm như B1.7. Hủy hộp xóa bỏ lựa chọn và trở về B1.1 như B1.10.
2. Chưa có ảnh khi nhấn Xóa mà chưa chọn hoặc khi xóa/tải danh sách lỗi. Dùng thông báo cùng hệ giao diện, yêu cầu «Vui lòng chọn tài khoản cần xóa»; lỗi hệ thống «Có lỗi xảy ra!». Không tự chọn nhân viên thay người dùng.
3. Danh sách chỉ gồm tài khoản nhân viên đang hoạt động, theo ngày tạo tăng dần để tài khoản mới được thêm cuối như B1.6. Không hiển thị tài khoản Chủ để chọn xóa. Không phân trang vì B1.x chưa có thiết kế phân trang.
4. Tên đăng nhập của tài khoản xóa mềm vẫn được giữ và không tái sử dụng. Chỉ tạo hai vai trò BH/KHO, không nhận is_staff/is_superuser/is_active từ client. Xóa ghi người/thời điểm vào các trường đã có; không xóa đơn hàng/lịch sử.
5. UC_02 chỉ quy định mật khẩu bắt buộc, không quy định độ mạnh/tối thiểu. Form này chưa áp quy tắc mới ngoài SRS; dùng cơ chế băm mặc định Django. AUTH_PASSWORD_VALIDATORS vẫn phục vụ bootstrap và các API chủ động gọi validator. Đây là làm rõ mặc định Prompt 1 mục 7.
6. Nháp tài khoản chỉ lưu SĐT, tên, vai trò theo Chủ đang đăng nhập; mật khẩu không lưu server/localStorage và không gửi lại trong HTML khi lỗi. JS có thể giữ giá trị trong bộ nhớ để hiện dấu chấm đúng B1.4/B1.5; tắt JS thì phải nhập lại mật khẩu sau lỗi. Hủy form xóa nháp tương ứng.

## Prompt 7 — Báo cáo

1. Chỉ tính đơn có trạng thái Đã hoàn tất tại lúc xem; không tính Đang xử lý/Đã xóa. SRS không chỉ rõ ngày ghi nhận: mặc định lọc theo ngày lập đơn (created_at), theo múi giờ Việt Nam, bao gồm cả ngày đầu/cuối. Không dùng paid_at để đổi kỳ báo cáo. Cần nhóm xác nhận mặc định ngày này.
2. Tuần hiện tại từ thứ Hai đến Chủ nhật; tháng/quý là tháng/quý lịch hiện tại. Chưa có chọn một tháng/quý quá khứ trong ảnh: dùng khoảng ngày cụ thể để xem kỳ trước. Mặc định Tháng, Tất cả sản phẩm, Tất cả nhóm. Hủy xóa lựa chọn và về mặc định, báo Hủy thành công, chưa truy vấn báo cáo.
3. Doanh thu cộng subtotal đã lưu của dòng đơn; chi phí nhập = quantity × cost_price_at_sale, làm tròn HALF_UP từng dòng đến đồng tương ứng tiền đơn; lợi nhuận = doanh thu − chi phí. Không đọc giá nhập hiện hành để tính. Nhóm lấy snapshot trên Order, không lấy nhóm hiện tại của Customer. Tổng chính xác bằng Decimal; bảng hiển thị triệu VNĐ một chữ số thập phân (0 hiển thị 0), thẻ/Excel dùng đồng chính xác.
4. Ảnh minh họa Cá đét/Cá bò/Mực khô nhưng CSDL không có phân loại sản phẩm: chọn từng mã/tên Product thật, không tự suy diễn nhóm sản phẩm từ tên. Dropdown gồm cả sản phẩm ngừng kinh doanh để xem lịch sử. Gom dòng theo mã nhóm snapshot + mã sản phẩm, thứ tự bốn nhóm LE/LETT/SI/SITT rồi mã sản phẩm. Tên sản phẩm hiện tại dùng làm nhãn vì OrderItem chưa có snapshot tên; giá và nhóm luôn dùng snapshot.
5. Kết quả và Excel dùng chung một hàm tính và bộ lọc; xuất thực hiện truy vấn lại dữ liệu đã hoàn tất ở thời điểm xuất, không nhận tổng tiền từ client. Nếu dữ liệu đổi giữa lúc xem/xuất, xuất phản ánh dữ liệu mới. Không có dữ liệu thì hiện ba thẻ/tổng bằng 0 và thông báo theo C.10, không xuất file rỗng. Thông báo xuất dùng đúng ảnh: Xuất file thành công, sau khi trình duyệt nhận nội dung file, không khẳng định file đã lưu trên thiết bị.
6. Có CSS in qua chức năng in của trình duyệt (Ctrl+P), không thêm nút ngoài ảnh. Khi in ẩn điều khiển/menu/thông báo, lặp tiêu đề bảng và không cắt hàng giữa trang. Đổi bộ lọc bằng mục Báo cáo trong menu. Không cần model/migration mới.

## Prompt 6 — Đơn hàng

1. Giá theo mặc định mục 10 SRS: LE luôn giá lẻ; LETT luôn giá lẻ thân thiết; SI/SITT dùng giá sỉ/sỉ thân thiết khi lượng từng sản phẩm đạt ngưỡng, dưới ngưỡng dùng giá lẻ/lẻ thân thiết. Gộp theo mã sản phẩm, không cộng ngưỡng giữa các sản phẩm. Tiền dòng làm tròn HALF_UP đến đồng; tổng là tổng các dòng, không nhận giá/tổng từ client.
2. Không bán vượt tồn: báo `Số lượng vượt quá tồn kho!`. Khối chọn sản phẩm bổ sung tồn hiện tại theo yêu cầu dù ảnh F1.5 không vẽ. Nhóm khách chốt trong giao dịch tạo; sửa giữ nguyên khách/nhóm snapshot theo form F2. Giá bán tính lại theo giá hiện hành cho dòng đổi số lượng/sản phẩm; dòng giữ nguyên giữ giá cũ. Giá nhập của sản phẩm đã có trên đơn giữ snapshot tạo đơn; sản phẩm thêm mới lấy giá nhập tại lúc thêm. Cần nhóm xác nhận chi tiết chính sách sửa giá này.
3. Khách tìm theo tên, cả Chủ/NVBH thao tác mọi đơn; SRS chưa quy định hạn chế theo người tạo. Response chọn khách/đơn không chứa SĐT hoặc tổng đơn/doanh thu khách; không gửi giá nhập, kể cả dữ liệu nhúng JSON và lỗi.
4. Đã chỉnh theo phản hồi: màn sửa không có nút Chọn sản phẩm, đổi sản phẩm/số lượng qua biểu tượng sửa từng dòng. Đổi dòng mở ô chọn sản phẩm/số lượng; đơn vị và giá chỉ đọc. Tổng được tính lại ngay, thay vì giữ tổng cũ trong ảnh F2.3/F2.6. Nháp tạo/sửa tách theo tài khoản/đơn; hủy bỏ nháp. Tạo thành công giữ nút Đóng/thanh toán; riêng sửa thành công bỏ toàn bộ thanh nút theo ảnh F2.7 và phản hồi. Khi mở lại chi tiết đơn Đang xử lý từ tra cứu vẫn có thanh toán.
5. Tồn thay đổi ghi lịch sử Nhập/Xuất với mã đơn; không đổi định mức/lượng nhập gần nhất khi bán/hoàn đơn. Chặn sửa/xóa/thanh toán đơn không còn Đang xử lý tại thời điểm ghi. Phiên bản đơn chặn hai người ghi đè bản sửa cũ; khóa đơn/sản phẩm/khách/tồn trong giao dịch, khóa tồn theo thứ tự mã. SQLite tranh chấp khóa thử lại toàn bộ giao dịch có giới hạn; không trả thành công khi chưa commit.
6. Mã tạo khi lưu; khóa gửi đơn duy nhất ngăn bấm/gửi lại tạo hai đơn. Ngày lọc bao gồm cả hai đầu theo giờ Việt Nam, hỗ trợ dd/mm/yyyy và yyyy-mm-dd. Danh sách 3 đơn/trang, tổng quan 4 đơn gần nhất; tổng gồm cả đã xóa, hai số trạng thái đếm đúng trạng thái. Không có dữ liệu demo đơn tự bịa vào bản chạy thật; dữ liệu mẫu bổ sung qua seed_demo.

## Prompt 5 — Tồn kho

1. Chỉ liệt kê sản phẩm đang kinh doanh; không cho nhập thêm sản phẩm đã xóa mềm. Chủ có cả UC_05 và UC_07; bán hàng chỉ UC_05, kho chỉ UC_07, theo yêu cầu Prompt 5 và menu trang chủ.
2. Ảnh G tổng quan dùng đơn vị gói ở vài ví dụ, nhưng BR-UC5/7 quy định kg: tất cả lượng tồn và nhập thêm dùng kg, tối đa 2 chữ số thập phân theo CSDL. Định mức = 20% lần nhập thêm mới nhất, làm tròn HALF_UP đến 0,01 kg; không phải 20% tổng tồn sau nhập. Số liệu cảnh báo tính thật, không cố định 30/2/2 như ảnh minh họa.
3. Từ khóa tìm tên chuẩn hóa Unicode, không phân biệt hoa thường, không tự bỏ dấu. Cho chữ/số/khoảng trắng/dấu gạch, dấu chấm, phẩy, ngoặc; chặn ký tự như @#$ và độ dài trên 100. UC_05 Xem tất cả bỏ từ khóa cũ; UC_07 tra cứu kết hợp tên và trạng thái khi chọn cả hai. Chọn một sản phẩm từ danh sách chỉ xem đúng sản phẩm đó.
4. E/G không có phân trang: hiện tất cả sản phẩm phù hợp, cuộn dọc; thứ tự ngày tạo rồi mã. Tổng quan xếp hết hàng trước, sau đó sắp hết theo lượng tồn tăng dần. Tra cứu không thay đổi tồn/hay tạo lịch sử.
5. Nút Lưu chỉ tạo bước xác nhận, chưa ghi tồn. Xác nhận có chữ ký gắn tài khoản/sản phẩm/số lượng/ghi chú/tồn trước, hết hạn 15 phút. Nếu tồn đã đổi hoặc gửi lại lần xác nhận cũ, yêu cầu kiểm tra và xác nhận lại. Giao dịch khóa tồn và ghi cả lịch sử/AuditLog; lỗi bất kỳ bước nào rollback toàn bộ. SQLite không có khóa hàng thực như PostgreSQL; lỗi tranh chấp ghi trả thông báo lỗi, không báo thành công giả.
6. G2.6 minh họa vẫn ghi 32 Kg sau nhập 10: ứng dụng hiển thị tồn thật 42 Kg sau thành công. Nháp nhập thêm tách theo sản phẩm/tài khoản; hủy form hoặc nhập thành công xóa nháp đó. Không có đường dẫn giả lập lỗi trong ứng dụng; lỗi được dựng bằng mock trong test/render review.

## Prompt 4 — Khách hàng

1. D.1.18/D.3.02 hiển thị địa chỉ với NVBH dù bảng quyền SRS chỉ liệt kê tên/ghi chú/nhóm. Ưu tiên ảnh: NVBH xem/sửa địa chỉ; luôn loại SĐT, tổng đơn và tổng doanh thu khỏi dữ liệu trả về. SĐT trên form sửa là chuỗi cố định `**********`, không truy vấn giá trị thật.
2. D.1.12 vẽ bộ lọc nhóm cho NVBH và BR-UC4-06 quy định bốn nhóm: cho lọc nhóm cả hai vai trò; tìm từ khóa của NVBH chỉ xét tên, không tìm SĐT dù client tự thêm tham số.
3. Phân trang 3 dòng/trang với Chủ, 4 dòng/trang với NVBH; dùng số trang thật, tối đa ba số trang liền nhau. D.2.09 vẽ 3 dòng nhưng danh sách NVBH thông thường vẫn dùng 4. Tìm không phân biệt hoa/thường Unicode, sắp theo toàn bộ tên chuẩn hóa; không tự bỏ dấu tiếng Việt.
4. Tổng số đơn: đếm Đang xử lý + Đã hoàn tất, loại Đã xóa. Tổng doanh thu/doanh số: chỉ cộng đơn Đã hoàn tất. SRS chưa chỉ rõ cách tổng hợp, mặc định này cần nhóm xác nhận. Chỉ Chủ mới thực hiện truy vấn tổng hợp.
5. Nhập từ khóa/chọn nhóm chưa bấm Tìm kiếm chưa thay danh sách; GET q/group (khi tìm) áp dụng bộ lọc. Không tạo URL giả lập lỗi cho người dùng.
6. Nháp thêm khách không lưu SĐT cho cả hai vai trò; NVBH giữ SĐT vừa nhập ở bộ nhớ trình duyệt, không nhận lại từ server khi lỗi. Nháp sửa của Chủ có thể giữ SĐT; NVBH chỉ giữ tên/địa chỉ/ghi chú, luôn lọc lại khi đọc nháp để không lộ dữ liệu nếu vai trò thay đổi. Hủy xóa nháp và không thay Customer.
7. Khi đổi nhóm, chỉ cập nhật FK nhóm của Customer trong giao dịch có khóa; không cập nhật nhóm/giá snapshot trong Order/OrderItem. Các đơn mới ở UC_06 sẽ đọc nhóm hiện tại trong giao dịch tạo đơn; chưa triển khai nhóm đơn hàng ở Prompt 4.
8. Prompt 8 đã tách trạng thái sau Hủy của NVBH: D.3.14 dùng thẻ cao tối thiểu 205 px; D.1.18/D.3.10 giữ 320 px. Địa chỉ dài vẫn xuống dòng để không mất dữ liệu. Thông báo theo ảnh, không tự thêm dấu chấm than.
## Prompt 8 — Nháp và vận hành

1. SRS không chốt chu kỳ/retention/đích sao lưu. Đề xuất 02:00 mỗi ngày, giữ 30 bản qua script lịch; lệnh đơn lẻ mặc định giữ tất cả. Chưa cài lịch vào Windows; hướng dẫn trong BACKUP.md. Backup SQLite; DATABASE_URL dùng hệ khác cần công cụ native của hệ đó.
2. Mất mạng: ghi local ngay, đồng bộ server sau 350 ms và khi online. Nếu chưa đồng bộ, chỉ trình duyệt đó có bản mới nhất; server không thể nhận dữ liệu khi mạng vẫn ngắt. Không báo lưu thành công giả. Nếu cùng một form được sửa ở nhiều thiết bị, ưu tiên nháp local đang có ở thiết bị mở form; chưa có thiết kế hòa giải xung đột.
3. Hủy hoặc lưu nghiệp vụ thành công xóa nháp; rời form/quay về trang chủ giữ nháp. Nháp rỗng không hiển thị I2.1. Mật khẩu không lưu, SĐT thêm khách tiếp tục không lưu theo chính sách Prompt 4. Khóa nháp tách theo tài khoản và mã sản phẩm/khách/đơn khi sửa.
4. Rà soát ảnh ghi riêng sai khác hình thức và các thay đổi đã được người dùng yêu cầu; không cố định dữ liệu/giữ tổng tiền sai/cho số lượng sai để giống ví dụ Figma. Chưa có file vector gốc của biểu tượng bút; SVG dựng lại còn khác nhẹ ở các ảnh F2.1/F2.3/F2.6.
