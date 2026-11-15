# Tóm tắt SRS: Hệ thống quản lý bán hàng NT Dried Seafood

Nguồn: `50K142_09_3007.docx` (bản đầy đủ, nhóm 50K142.09.3007). Bản này thay thế bản tóm tắt làm từ file FINAL trước đó.
Quy ước: **[SRS]** là nội dung có trong tài liệu. **[GIẢ ĐỊNH]** là chỗ tài liệu chưa nói rõ, tạm đề xuất để làm tiếp (nhóm cần xác nhận, xem mục 10).

---

## 1. Tổng quan

- Cửa hàng bán hải sản khô (sỉ và lẻ), hiện quản lý bằng Zalo, sổ tay, đếm kho thủ công.
- Mục tiêu: số hóa bán hàng, tự áp giá theo nhóm khách, tự tính lợi nhuận, cập nhật tồn kho tức thời, báo cáo doanh thu/lợi nhuận cho chủ cửa hàng.
- Là **web responsive**, ưu tiên điện thoại cho nhân viên; màn hình báo cáo thiết kế cho máy tính (NFR-09 bản mới không còn nhắc iPad).
- Quy mô: 3–5 tài khoản, khoảng 300 đơn/tháng, khoảng 100 khách mới/tháng, khoảng 50 sản phẩm ban đầu.
- **Ngoài phạm vi:** đẩy đơn cho hãng vận chuyển, native app, kế toán nâng cao, web cho khách tự đặt hàng.

## 2. Vai trò và quyền

| Vai trò | Được làm | Bị cấm |
|---|---|---|
| **Chủ cửa hàng** (Admin) | Tất cả: sản phẩm (thêm/sửa/xóa mềm), tài khoản, báo cáo, khách hàng (kể cả đổi phân loại), tồn kho, đơn hàng | không |
| **Nhân viên bán hàng** | Tra cứu sản phẩm (chỉ xem, **không có nút Sửa/Xóa**), khách hàng (thêm/sửa/tra cứu), xem tồn kho (UC_05), đơn hàng (tạo/sửa/xóa/tra cứu/xác nhận thanh toán) | Xem **giá nhập**, báo cáo, **số điện thoại khách**, tổng số đơn/tổng doanh thu của khách, đổi nhóm khách, quản lý tài khoản |
| **Nhân viên kho** | Tra cứu và cập nhật (nhập thêm) tồn kho | Mọi chức năng còn lại |

Tên đăng nhập là **số điện thoại 10 chữ số**. Chỉ Chủ cửa hàng tạo/xóa tài khoản. Phân quyền phải **chặn ở phía server**, không chỉ ẩn trên giao diện.

## 3. Danh sách use case

| ID | Tên | Actor | Ưu tiên |
|---|---|---|---|
| UC_01.1 | Tra cứu sản phẩm | Chủ, NVBH | Cao |
| UC_01.2 | Thêm sản phẩm | Chủ | Cao |
| UC_01.3 | Sửa sản phẩm | Chủ | Cao |
| UC_01.4 | Xóa sản phẩm (xóa mềm) | Chủ | TB |
| UC_02 | Quản lý tài khoản và phân quyền | Chủ | Cao |
| UC_03 | Xem báo cáo doanh thu/lợi nhuận | Chủ | Cao |
| UC_04.1 | Tra cứu khách hàng | Chủ, NVBH | Cao |
| UC_04.2 | Thêm mới khách hàng | Chủ, NVBH | Cao |
| UC_04.3 | Sửa thông tin khách hàng | Chủ, NVBH | TB |
| UC_04.4 | Thay đổi phân loại khách hàng | Chủ | Cao |
| UC_05 | Xem số lượng tồn kho | Chủ, NVBH | Cao |
| UC_06.1 | Tạo đơn hàng | NVBH, Chủ | Cao |
| UC_06.2 | Sửa đơn hàng | NVBH, Chủ | TB |
| UC_06.3 | Xóa đơn hàng (xóa mềm) | NVBH, Chủ | Thấp |
| UC_06.4 | Tra cứu đơn hàng | NVBH, Chủ | Cao |
| UC_06.5 | Xác nhận thanh toán | NVBH, Chủ | Cao |
| UC_07.1 | Tra cứu tồn kho | Chủ, Kho | Cao |
| UC_07.2 | Cập nhật tồn kho | Chủ, Kho | Cao |
| UC_08 | Đăng nhập | Tất cả | Cao |
| UC_09 | Đăng xuất | Tất cả | Cao |

Mọi UC (trừ UC_08) yêu cầu đã đăng nhập.

## 4. Quy tắc nghiệp vụ chính

### 4.1 Sản phẩm (BR-UC1)
- Tra cứu: tìm gần đúng theo tên, không phân biệt hoa thường; sắp xếp mới nhất trước; có phân trang. NVBH **không thấy giá nhập**.
- Thêm: **8 trường bắt buộc**: tên, đơn vị tính, giá nhập, giá bán lẻ, giá bán sỉ, giá bán lẻ KH thân thiết, giá bán sỉ KH thân thiết, số lượng đạt mức sỉ.
- Tên tối đa 100 ký tự, **duy nhất** (không phân biệt hoa thường). Các giá là số nguyên > 0. Số lượng đạt mức sỉ là số nguyên > 1.
- Mã sản phẩm do hệ thống tự sinh, chỉ đọc. Đơn vị tính mặc định "kg". Trạng thái mặc định "Đang kinh doanh".
- Sửa: chỉ Chủ; không đổi mã; sản phẩm phải đang "Đang kinh doanh". Mọi thay đổi giá/tên ghi vào lịch sử.
- Sửa sản phẩm: lịch sử thay đổi giá ghi thêm **tài khoản thực hiện** (`tenDangNhap`).
- Xóa = **xóa mềm** sang "Ngừng kinh doanh"; **không cho** nếu sản phẩm đang nằm trong đơn "Đang xử lý". Sản phẩm ngừng kinh doanh ẩn khỏi danh sách và danh sách chọn khi tạo đơn.

### 4.2 Tài khoản (BR-UC2, UC_08)
- Trường bắt buộc: tên đăng nhập (SĐT, duy nhất), mật khẩu, tên nhân viên, vai trò (chọn Nhân viên bán hàng hoặc Nhân viên kho).
- Tài khoản bị xóa không đăng nhập được nhưng giữ nguyên đơn hàng và lịch sử (xóa mềm).
- Sai tên đăng nhập hoặc mật khẩu: một thông báo chung. Mật khẩu không lưu dạng văn bản thô.

### 4.3 Khách hàng (BR-UC4)
- 4 nhóm cố định: **Khách lẻ, Khách lẻ thân thiết, Khách sỉ, Khách sỉ thân thiết**. Khách mới mặc định "Khách lẻ", trường nhóm chỉ đọc.
- Bắt buộc: tên (≤50 ký tự), SĐT (đúng 10 số, **duy nhất**). Địa chỉ ≤100, ghi chú ≤100.
- Chủ xem: tên, SĐT, địa chỉ, ghi chú, nhóm, tổng số đơn, tổng doanh thu; tìm theo tên hoặc SĐT; lọc theo nhóm.
- NVBH xem: tên, ghi chú, nhóm; chỉ tìm theo tên. Các trường bị ẩn **không được gửi về trình duyệt** của NVBH.
- Sắp xếp theo tên, có phân trang. Báo trùng SĐT **không được lộ** tên/nhóm của khách đang giữ số đó.
- Sửa: NVBH không sửa SĐT (hiển thị `**********`, khóa) và không đổi nhóm; kiểm tra quyền mỗi lần mở màn hình sửa; kiểm tra trùng SĐT phải loại trừ chính khách đang sửa.
- Đổi phân loại: chỉ Chủ; hộp thoại hiện phân loại cũ, tổng số đơn, tổng doanh số; nút xác nhận bị vô hiệu nếu chọn lại nhóm hiện tại; chỉ áp dụng cho đơn tạo **sau** thời điểm đổi.

### 4.4 Đơn hàng (BR-UC6)
- Trạng thái: **Đang xử lý → Đã hoàn tất**, hoặc **Đang xử lý → Đã xóa** (xóa mềm). Đơn "Đã hoàn tất" và "Đã xóa" không sửa/xóa được.
- Tạo đơn: chọn khách (không có thì chuyển qua thêm khách rồi tạo lại), chọn sản phẩm, nhập số lượng (> 0). **Giá do hệ thống tự áp** theo nhóm khách và mức số lượng; nhân viên không sửa giá.
- Đơn lưu kèm nhóm khách và **giá bán tại thời điểm tạo**. Tồn kho **trừ ngay khi lưu đơn**, kể cả khi chưa thanh toán.
- **Lưu đơn + trừ tồn là một giao dịch**; lỗi một bên thì hoàn tác cả hai.
- Sửa đơn (chỉ "Đang xử lý"): đổi sản phẩm/số lượng, tự áp lại giá, tồn kho điều chỉnh theo **chênh lệch**, ghi người sửa và thời điểm.
- Xóa đơn (chỉ "Đang xử lý"): có xác nhận, chuyển "Đã xóa", **hoàn lại tồn kho** trong cùng giao dịch, ghi người xóa và thời điểm.
- Tra cứu: lọc theo mã đơn, ngày lập, tên khách, trạng thái; mới nhất trước; phân trang. Nút Sửa/Xóa chỉ khả dụng với đơn "Đang xử lý".
- Xác nhận thanh toán (chỉ đơn "Đang xử lý"): hộp thoại xác nhận, chuyển "Đã hoàn tất", ghi người xác nhận và thời điểm, **không trừ tồn lần nữa**; hủy hoặc lỗi thì giữ nguyên trạng thái.
- Nút "Xác nhận thanh toán" xuất hiện ở màn hình tạo đơn thành công và ở chi tiết đơn "Đang xử lý".

### 4.5 Tồn kho (BR-UC5, BR-UC7)
- Hiển thị theo **kg** (1 thùng = 10 kg).
- Trạng thái tồn: **Hết hàng** khi tồn = 0; **Sắp hết** khi 0 < tồn ≤ định mức tối thiểu (mặc định **20% lượng nhập gần nhất**); còn lại **Còn đủ**.
- Tra cứu tồn kho (UC_07.1) phải nhập từ khóa **hoặc** chọn trạng thái trước khi tìm. Xem tồn (UC_05) có nút "Xem tất cả".
- Cập nhật tồn kho: chọn sản phẩm, nhập **số lượng nhập thêm (> 0)**; tồn mới = tồn hiện tại + số nhập; ghi lịch sử (nhân viên, thời gian, số lượng, tồn trước/sau, loại Nhập/Xuất).
- Màn hình tổng quan tồn kho có thẻ cảnh báo: tổng sản phẩm, số hết hàng, số sắp hết, danh sách sản phẩm cần chú ý.

### 4.6 Báo cáo (BR-UC3)
- Chỉ Chủ. Kỳ báo cáo: tuần / tháng / quý (giao diện còn có khoảng ngày cụ thể). Bộ lọc: sản phẩm (tất cả hoặc từng loại), nhóm khách (tất cả hoặc 1 trong 4).
- Kết quả: bảng doanh thu, chi phí (giá nhập), lợi nhuận theo từng nhóm khách và mặt hàng. Có nút **Xuất file Excel**.
- Bản mới bổ sung: giao diện đơn giản cho người không rành công nghệ; **bản tổng hợp theo tháng/quý có thể in ra** (làm CSS in hoặc nút In).
- **Lợi nhuận tính theo giá nhập tại thời điểm chốt đơn**, không dùng giá nhập hiện tại.

### 4.7 Đăng nhập / đăng xuất
- Đăng xuất: có hộp thoại xác nhận; nếu đang có dữ liệu nhập dở thì **tự lưu nháp** theo tài khoản và hiện lại khi đăng nhập lại; ghi nhật ký (tài khoản, thời điểm).
- Trang chủ sau đăng nhập hiển thị chức năng theo vai trò.

## 5. Cơ sở dữ liệu (thiết kế vật lý trong SRS)

| Bảng | Cột (kiểu) | Ghi chú |
|---|---|---|
| **SanPham** | maSanPham Char(5) PK; tenSanPham Nvarchar(100) UNIQUE; donViTinh Nvarchar(10); giaNhap, giaBanLe, giaBanSi, giaBanLeKHThanThiet, giaBanSiKHThanThiet Decimal(9,0) >0; soLuongDatMucSi Int >1; trangThai Nvarchar(50) default "Đang kinh doanh" | |
| **LichSuThayDoiGia** | maLichSu Char(6) PK; maSanPham FK; **tenDangNhap Char(10) FK NOT NULL (người thay đổi)**; noiDungThayDoi; giaTriCu; giaTriMoi; thoiDiemThayDoi | |
| **DonHang** | maDonHang Char(10) PK; ngayTao; trangThaiDon; tongTien Decimal(9,0) ≥0; maKH FK; tenDangNhap FK (người tạo) | |
| **ChiTietDonHang** | maChiTietDonHang Char(10) PK; maDonHang FK; maSanPham FK; soLuong Decimal(9,2) >0; donViTinh; donGia ≥0; thanhTien ≥0 | |
| **TonKho** | maTonKho Char(5) PK; maSanPham FK UNIQUE; soLuongTon Decimal(9,2) ≥0; dinhMucToiThieu ≥0; luongNhapGanNhat ≥0; ngayCapNhatGanNhat | 1 sản phẩm : 1 dòng tồn |
| **LichSuTonKho** | maLichSuTonKho Char(6) PK; maTonKho FK; soLuongThayDoi >0; tonTruoc; tonSau; loaiThayDoi ('Nhập'/'Xuất'); ghiChu; thoiGian; nhanVien | |
| **NhomKH** | maNhom Char(10) PK; tenNhom | 4 dòng cố định |
| **KhachHang** | maKH Char(10) PK; tenKH Nvarchar(50); SDT Char(10) UNIQUE; diaChi Nvarchar(100) NOT NULL; maNhom FK; ghiChu Nvarchar(100) **(cho phép NULL)** | |
| **VaiTro** | maVaiTro Char(4) PK; tenVaiTro; moTa | 3 dòng: Chủ cửa hàng, NV bán hàng, NV kho |
| **TaiKhoan** | tenDangNhap Char(10) PK (10 chữ số); matKhau; hoTen Nvarchar(100); maVaiTro FK | |

**Bổ sung bắt buộc so với SRS** (nếu không có thì không làm đúng các quy tắc ở mục 4), xem mục 10:
`ChiTietDonHang.giaNhapTaiThoiDiem`; `DonHang`: nhóm khách tại thời điểm tạo, người/thời điểm sửa, xóa, xác nhận thanh toán; `TaiKhoan.isActive` (xóa mềm); bảng nhật ký thao tác (`AuditLog`); bảng lưu nháp (`Draft`). Mật khẩu phải **băm**, không dùng `Varchar(20)` thô.

## 6. Giá bán

Mỗi sản phẩm có 4 giá (lẻ, sỉ, lẻ thân thiết, sỉ thân thiết) và 1 ngưỡng `soLuongDatMucSi`. Giá áp cho dòng đơn xác định theo **nhóm khách** và **số lượng mua**. Chi tiết cách ghép ngưỡng với nhóm khách chưa được viết rõ, xem mục 10, câu 2.

## 7. Yêu cầu phi chức năng (rút gọn)

- **Hiệu năng:** tra cứu gần như tức thì; khi nhập sản phẩm lúc tạo đơn phải hiện ngay tồn kho; nhiều tài khoản thao tác đồng thời không làm sai tồn kho; kiểm tra trùng SĐT trả kết quả ngay khi nhấn Lưu.
- **Hỗ trợ:** web, dùng tốt trên điện thoại và máy tính. Không bắt buộc máy in; bảng tổng hợp tuần/tháng/quý xem hoặc in từ máy tính.
- **Dễ dùng:** giao diện đơn giản, ít bước khi nhập đơn.
- **Bảo mật:** phân quyền theo vai trò; ẩn giá nhập (NFR-17 bản mới: nhân viên chỉ bị ẩn giá nhập, không còn giới hạn "giá của loại hình mình phụ trách"); ẩn SĐT/tổng đơn/tổng doanh thu **ở phía server** với NVBH; báo cáo chỉ Chủ; mật khẩu băm; **nhật ký** cho: đăng xuất, cập nhật tồn kho, sửa/xóa đơn, sửa sản phẩm, xác nhận thanh toán (người thực hiện + thời điểm).
- **Tin cậy:** sao lưu định kỳ; tự lưu nháp dữ liệu đang nhập (không mất khi mất mạng); giao dịch lưu đơn + trừ tồn; xóa mềm sản phẩm/đơn; lưu lịch sử đổi giá và tồn; thêm/sửa khách và đổi phân loại là thao tác trọn vẹn (lỗi thì giữ nguyên).

## 8. Thông báo chuẩn (dùng đúng nguyên văn)

- Chung: `Có lỗi xảy ra!` · `Không được để trống` · `Giá trị phải là số lớn hơn 0`
- Đăng nhập: `Tên đăng nhập hoặc mật khẩu không đúng` · `Tên đăng nhập đã tồn tại`
- Sản phẩm: `Không tìm thấy sản phẩm phù hợp!` · `Tên sản phẩm đã tồn tại` · `Số lượng đạt mức sỉ phải lớn hơn 1` · `Cập nhật thông tin thành công!` · `Bạn có chắc chắn muốn xóa sản phẩm này?` · `Xóa sản phẩm thành công!` · `Không thể xóa sản phẩm đang nằm trong đơn hàng có trạng thái “Đang xử lý”!`
- Tài khoản: `Bạn có chắc muốn xóa tài khoản này?`
- Khách hàng: `Không tìm thấy khách hàng phù hợp!` · `Số điện thoại phải đủ 10 chữ số và chưa từng tồn tại trên hệ thống` · `Thay đổi phân loại thất bại!`
- Tồn kho: `Vui lòng nhập từ khóa hoặc nhấn Xem tất cả` (UC_05) · `Vui lòng nhập từ khóa hoặc chọn trạng thái tồn` (UC_07.1) · `Từ khóa không hợp lệ`
- Đơn hàng: `Số lượng không hợp lệ!` · `Tạo đơn hàng thành công!` · `Đơn hàng đã hoàn tất, không thể sửa!` · `Đơn hàng đã hoàn tất, không thể xóa!` · `Bạn có chắc chắn muốn xóa đơn hàng này?` · `Không tìm thấy đơn hàng phù hợp!` · `Điều kiện tìm kiếm không hợp lệ!` · `Xác nhận khách hàng đã thanh toán?` · `Xác nhận thanh toán thành công!`
- Báo cáo: `Không có dữ liệu giao dịch trong khoảng thời gian này` · `Xuất file Excel thành công` (SRS ghi `Xuất file thành công`) · `Hủy thành công`
- Đăng xuất: `Bạn có chắc muốn đăng xuất?` · `Dữ liệu đang nhập đã được lưu nháp`

## 9. Màn hình (Chương 7 của SRS)

**Giao diện chính thức nằm trong thiết kế Figma** (165 ảnh trong `docs/screens/`, chỉ mục ở `docs/SCREENS_INDEX.md`, quy chuẩn ở `docs/DESIGN.md`). Danh sách 26 màn hình (UI1–UI26) và bảng ánh xạ UC–màn hình ở mục 7.2 của `SRS_FULL.md` chỉ để tham chiếu. Đặc tả chi tiết từng thành phần (nút, ô nhập, placeholder, thông báo) ở mục 7.3, nhóm A Sản phẩm, B Tài khoản, C Báo cáo, D Khách hàng, E Xem tồn kho, F Đơn hàng, G Quản lý tồn kho, H Đăng nhập + trang chủ theo vai trò, I Đăng xuất.

| Mã | Màn hình | Dùng cho UC | Mã | Màn hình | Dùng cho UC |
|---|---|---|---|---|---|
| UI1 | Đăng nhập | 08 | UI14 | Sửa thông tin khách hàng | 04.3 |
| UI2 | Trang chủ (theo vai trò) | 08 | UI15 | Phân loại khách hàng | 04.4 |
| UI3 | Đăng xuất | 09 | UI16 | Thêm khách hàng | 04.2 |
| UI4 | Quản lý sản phẩm (danh sách) | 01.1–01.4 | UI17 | Quản lý đơn hàng (tổng quan, đơn gần đây) | 06.1, 06.4 |
| UI5 | Thêm sản phẩm | 01.2 | UI18 | Tạo đơn hàng | 06.1 |
| UI6 | Sửa sản phẩm | 01.3 | UI19 | Chọn sản phẩm (vào đơn) | 06.1 |
| UI7 | Chi tiết sản phẩm | 01.1 | UI20 | Tra cứu đơn hàng | 06.2, 06.3, 06.4 |
| UI8 | Quản lý tài khoản và phân quyền | 02 | UI21 | Chi tiết đơn hàng | 06.4, 06.5 |
| UI9 | Xóa tài khoản (hộp thoại, hiện tên + SĐT) | 02 | UI22 | Sửa đơn hàng | 06.2 |
| UI10 | Thêm tài khoản | 02 | UI23 | Xem số lượng tồn kho | 05 |
| UI11 | Báo cáo doanh thu | 03 | UI24 | Quản lý tồn kho (tổng quan, cảnh báo) | 07.1, 07.2 |
| UI12 | Quản lý khách hàng (danh sách) | 04.1, 04.2 | UI25 | Tra cứu tồn kho | 07.1 |
| UI13 | Chi tiết khách hàng | 04.1, 04.3, 04.4 | UI26 | Cập nhật tồn kho | 07.2 |

Lưu ý khi làm giao diện:
- Trang chủ của **Nhân viên bán hàng** theo Figma có 5 lối tắt: Xem số lượng tồn kho, Quản lý đơn hàng, Thêm khách hàng, Tra cứu khách hàng, Sửa thông tin khách hàng. Nhân viên kho chỉ có Quản lý tồn kho. Chủ cửa hàng có 7 chức năng (xem `DESIGN.md` mục 6).
- Danh sách sản phẩm, khách hàng và báo cáo dùng biểu tượng ≡ ở thanh tiêu đề; các màn hình con dùng mũi tên quay lại.
- Danh sách sản phẩm của **Nhân viên bán hàng** (A1.6) chỉ có nút "Xem chi tiết", không có "Sửa"/"Xóa" (Chủ cửa hàng mới có đủ 3 nút).
- Bảng UI25, UI26 ghi nhầm actor là "Nhân viên bán hàng", trong khi mô tả và UC_07 là **Chủ cửa hàng/Nhân viên kho**. Làm theo UC_07.
- Sơ đồ nghiệp vụ, sơ đồ use case, sơ đồ lớp, sơ đồ quan hệ, sơ đồ luồng màn hình và các hình mockup màn hình đều là **ảnh** trong file docx (208 ảnh), nên không có trong `SRS_FULL.md`. Nếu muốn Codex xem mockup, trích ảnh từ docx (xem hướng dẫn trong chat) và đặt vào `docs/screens/`.

## 10. Điểm chưa rõ cần nhóm chốt (đề xuất mặc định)

1. **Quy tắc sinh mã:** SRS không nêu, nhưng Figma cho thấy mã sản phẩm dạng `CA001`, `MUC01` (5 ký tự: chữ cái viết tắt nhóm hàng + số) và mã đơn `DH00130` (`DH` + 5 số). Mã khách hàng và các mã còn lại chưa có ví dụ. *Đề xuất:* `KH` + 8 số cho khách hàng; đơn hàng và sản phẩm theo ví dụ Figma (`Char(10)` của đơn hàng vẫn chứa đủ).
2. **Cách chọn giá theo nhóm khách + ngưỡng sỉ:** SRS chỉ nói giá tự áp theo nhóm và mức số lượng. *Đề xuất:* nhóm Lẻ/Lẻ thân thiết dùng giá lẻ/lẻ thân thiết; nhóm Sỉ/Sỉ thân thiết dùng giá sỉ/sỉ thân thiết khi số lượng ≥ `soLuongDatMucSi`, nếu chưa đạt thì dùng giá lẻ/lẻ thân thiết tương ứng.
3. **NFR-17 (đã giải quyết ở bản mới):** nay chỉ ghi "Nhân viên kho chỉ không xem được giá nhập", khớp BR-UC1-01. Có vẻ chữ "kho" là nhầm với "bán hàng" (nhân viên kho vốn không vào màn hình sản phẩm). *Áp dụng:* mọi nhân viên không thấy giá nhập; NVBH thấy cả 4 giá bán.
4. **SĐT khách với NVBH:** BR-UC4-01 ẩn SĐT mọi khách; BR-UC6-03 chỉ nói khách sỉ. *Đề xuất:* ẩn SĐT của mọi khách (chặt hơn).
5. **Bán vượt tồn:** SRS không nói, nhưng `soLuongTon ≥ 0`. *Đề xuất:* chặn tạo/sửa đơn nếu không đủ tồn, thông báo `Số lượng vượt quá tồn kho!` (thông báo này là đề xuất, không có trong SRS).
6. **Doanh thu tính đơn nào:** *Đề xuất:* chỉ đơn "Đã hoàn tất"; đơn "Đang xử lý" chưa tính; đơn "Đã xóa" loại hẳn.
7. **Nhân viên kho:** có xem danh sách sản phẩm không? *Đề xuất:* chỉ thấy tên sản phẩm trong màn hình tồn kho, không thấy giá.
8. **Thanh toán QR/Webhook ngân hàng, in hóa đơn** (có ở phần phạm vi) nhưng UC_06.5 chỉ là xác nhận tay. *Đề xuất:* bản đầu chỉ làm xác nhận tay; VietQR làm sau nếu còn thời gian.
9. **Địa chỉ khách** là NOT NULL trong CSDL nhưng không bắt buộc trên form (ghi chú đã cho phép NULL ở bản mới). *Đề xuất:* cho phép chuỗi rỗng cho địa chỉ.
10. **Tên bảng lịch sử giá:** 6.1 ghi `LichSuCapNhatSanPham`, 6.2 ghi `LichSuThayDoiGia`. *Đề xuất:* dùng `LichSuThayDoiGia`.
11. **Định dạng tên đăng nhập:** CSDL ép `tenDangNhap` đúng 10 chữ số, còn quy tắc chỉ nói "số điện thoại". *Đề xuất:* bắt buộc đúng 10 chữ số, chỉ gồm số.
