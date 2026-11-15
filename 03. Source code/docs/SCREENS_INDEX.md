# Chỉ mục ảnh thiết kế Figma (docs/screens/)

Mỗi ảnh là một màn hình Figma xuất ra PNG, kích thước **393 × 873 px** (điện thoại, tỉ lệ 1x).
Đây là **nguồn sự thật về giao diện**: bố cục, màu, chữ, trạng thái lỗi/thành công của từng use case.
Khi làm một use case, hãy mở **tất cả ảnh của nhóm đó** (mỗi ảnh là một trạng thái khác nhau của cùng chức năng:
mặc định, nhập sai, lỗi kết nối, thành công, hộp thoại xác nhận...). Một trạng thái không có ảnh thì làm theo quy ước chung trong `DESIGN.md`.

Tên file chỉ dùng chữ không dấu để tránh lỗi; cột "Tên màn hình" là tên gốc trong Figma.


## UC_08 Đăng nhập

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `H1.1_dang-nhap-mac-dinh.png` | H1.1.Đăng nhập — Mặc định |
| `H1.2_dang-nhap-bo-trong-hai-truong.png` | H1.2.Đăng nhập — Bỏ trống hai trường |
| `H1.3_dang-nhap-sai-thong-tin.png` | H1.3.Đăng nhập — Sai thông tin |

## Trang chủ theo vai trò

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `H1.4_trang-chu-chu-cua-hang.png` | H1.4.Trang chủ — Chủ cửa hàng |
| `H1.5_trang-chu-nhan-vien-kho.png` | H1.5.Trang chủ — Nhân viên kho |
| `H1.6_trang-chu-nhan-vien-ban-hang.png` | H1.6.Trang chủ — Nhân viên bán hàng |

## UC_09 Đăng xuất

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `I1.1_xac-nhan-dang-xuat-chu-cua-hang.png` | I1.1 · Xác nhận đăng xuất — Chủ cửa hàng |
| `I1.2_xac-nhan-dang-xuat-nhan-vien-kho.png` | I1.2 · Xác nhận đăng xuất — Nhân viên kho |
| `I1.3_xac-nhan-dang-xuat-nhan-vien-ban-hang.png` | I1.3 · Xác nhận đăng xuất — Nhân viên bán hàng |
| `I2.1_da-luu-nhap-va-xac-nhan.png` | I2.1 · Đã lưu nháp và xác nhận |
| `I2.2_loi-dang-xuat.png` | I2.2 · Lỗi đăng xuất |
| `I2.3_dang-nhap-sau-dang-xuat.png` | I2.3 · Đăng nhập sau đăng xuất |
| `I2.4_sau-khi-huy.png` | I2.4 · Sau khi Hủy |

## UC_01.1 Tra cứu sản phẩm (A1.5 = chi tiết, góc nhìn Chủ cửa hàng; A1.6 = góc nhìn nhân viên)

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `A1.1_danh-sach-san-pham.png` | A1.1 Danh sách sản phẩm |
| `A1.2_ket-qua-tim-kiem.png` | A1.2 Kết quả tìm kiếm |
| `A1.3_khong-tim-thay.png` | A1.3 Không tìm thấy |
| `A1.4_khong-tai-duoc-danh-sach.png` | A1.4 Không tải được danh sách |
| `A1.5_chi-tiet-san-pham-chu-cua-hang.png` | A1.5 Chi tiết sản phẩm (Chủ cửa hàng) |
| `A1.6_chi-tiet-san-pham-nhan-vien.png` | A1.6 Chi tiết sản phẩm (Nhân viên) |

## UC_01.2 Thêm sản phẩm

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `A2.1_form-them-san-pham.png` | A2.1 Form thêm sản phẩm |
| `A2.2_bo-trong-truong-bat-buoc.png` | A2.2 Bỏ trống trường bắt buộc |
| `A2.3_nhap-sai-thong-tin.png` | A2.3. Nhập sai thông tin |
| `A2.4_loi-ket-noi-khi-luu.png` | A2.4 Lỗi kết nối khi lưu |
| `A2.5_them-thanh-cong.png` | A2.5 Thêm thành công |

## UC_01.3 Sửa sản phẩm

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `A3.1_form-sua-nut-luu-vo-hieu.png` | A3.1 Form sửa (nút Lưu vô hiệu) |
| `A3.2_da-chinh-sua-nut-luu-bat.png` | A3.2 Đã chỉnh sửa (nút Lưu bật) |
| `A3.3_nhap-sai-thong-tin.png` | A3.3 Nhập sai thông tin |
| `A3.4_loi-ket-noi-khi-luu.png` | A3.4 Lỗi kết nối khi lưu |
| `A3.5_cap-nhat-thanh-cong.png` | A3.5 Cập nhật thành công |

## UC_01.4 Xóa sản phẩm

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `A3.1_xac-nhan-xoa.png` | A3.1 Xác nhận xóa |
| `A3.2_xoa-thanh-cong.png` | A3.2 Xóa thành công |
| `A3.3_san-pham-trong-don-dang-xu-ly.png` | A3.3 Sản phẩm trong đơn “Đang xử lý” |
| `A3.4_loi-ket-noi-khi-xoa.png` | A3.4 Lỗi kết nối khi xóa |

## UC_02 Quản lý tài khoản và phân quyền

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `B1.10_bam-nut-huy-o-b1-8.png` | B1.10.Bấm nút _Hủy_ ở B1.8 |
| `B1.1_danh-sach-tai-khoan.png` | B1.1.Danh sách tài khoản |
| `B1.2_them-tai-khoan.png` | B1.2.Thêm tài khoản |
| `B1.3_loi-bo-trong.png` | B1.3.Lỗi bỏ trống |
| `B1.4_trung-ten-dang-nhap.png` | B1.4.Trùng tên đăng nhập |
| `B1.5_loi-luu-tai-khoan.png` | B1.5.Lỗi lưu tài khoản |
| `B1.6_them-thanh-cong.png` | B1.6.Thêm thành công |
| `B1.7_chon-xoa-tai-khoan-tiep-tuc-tu-b1-1.png` | B1.7.Chọn xóa tài khoản(Tiếp tục từ B1.1) |
| `B1.8_hien-thi-hop-thoai-xac-nhan-xoa.png` | B1.8. Hiển thị hộp thoại xác nhận xóa |
| `B1.9_xoa-thanh-cong.png` | B1.9.Xóa thành công |

## UC_03 Báo cáo doanh thu/lợi nhuận

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `C.01_bo-loc-bao-cao.png` | C.01 · Bộ lọc báo cáo |
| `C.02_chon-theo-tuan.png` | C.02 · Chọn theo tuần |
| `C.03_chon-theo-quy.png` | C.03 · Chọn theo quý |
| `C.04_chon-khoang-ngay-cu-the.png` | C.04 · Chọn khoảng ngày cụ thể |
| `C.05_chon-san-pham.png` | C.05 · Chọn sản phẩm |
| `C.06_chon-nhom-khach-hang.png` | C.06 · Chọn nhóm khách hàng |
| `C.07_da-chon-du-dieu-kien.png` | C.07 · Đã chọn đủ điều kiện |
| `C.08_ket-qua-bao-cao.png` | C.08 · Kết quả báo cáo |
| `C.09_xuat-excel-thanh-cong.png` | C.09 · Xuất Excel thành công |
| `C.10_khong-co-du-lieu-7a.png` | C.10 · Không có dữ liệu (7a) |
| `C.11_huy-bo-loc-thanh-cong-6a.png` | C.11 · Hủy bộ lọc thành công (6a) |

## UC_04.1 Tra cứu khách hàng (D.1.01–11 góc nhìn Chủ; D.1.12–18 góc nhìn nhân viên)

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `D.1.01_danh-sach-khach-hang.png` | D.1.01. Danh sách khách hàng |
| `D.1.02_nhap-tu-khoa-ten.png` | D.1.02. Nhập từ khóa tên |
| `D.1.03_nhap-sdt.png` | D.1.03. Nhập SDT |
| `D.1.04_chon-theo-nhom-kh.png` | D.1.04. Chọn theo nhóm KH |
| `D.1.05_ket-qua-tim-kiem-theo-ten.png` | D.1.05. Kết quả tìm kiếm theo tên |
| `D.1.06_ket-qua-tim-kiem-theo-sdt.png` | D.1.06. Kết quả tìm kiếm theo SDT |
| `D.1.07_ket-qua-loc-theo-nhom.png` | D.1.07. Kết quả lọc theo nhóm |
| `D.1.08_khong-tim-thay-kh-5b.png` | D.1.08. Không tìm thấy KH (5b) |
| `D.1.09_khong-tai-duoc-du-lieu-2a.png` | D.1.09. Không tải được dữ liệu (2a) |
| `D.1.10_loi-tim-kiem-5a.png` | D.1.10. Lỗi tìm kiếm (5a) |
| `D.1.11_chi-tiet-khachh-hang.png` | D.1.11. Chi tiết kháchh hàng |
| `D.1.12_danh-sach-khach-hang.png` | D.1.12.Danh sách khách hàng |
| `D.1.13_nhap-ten.png` | D.1.13. Nhập tên |
| `D.1.14_ket-qua-tim-theo-ten.png` | D.1.14.Kết quả tìm theo tên |
| `D.1.15_khong-tim-thay-khach-hang.png` | D.1.15. Không tìm thấy khách hàng |
| `D.1.16_khong-tim-thay-du-lieu.png` | D.1.16. Không tìm thấy dữ liệu |
| `D.1.17_loi-tim-kiem.png` | D.1.17. Lỗi tìm kiếm |
| `D.1.18_chi-tiet-khach-hang-cua-nhan-vien.png` | D.1.18. Chi tiết khách hàng của nhân viên |

## UC_04.2 Thêm khách hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `D.2.01_form-them-khach-hang.png` | D.2.01. Form thêm khách hàng |
| `D.2.02_nhap-thong-tin.png` | D.2.02. Nhập thông tin |
| `D.2.03_bo-trong-ten.png` | D.2.03. Bỏ trống tên |
| `D.2.04_bo-trong-sdt.png` | D.2.04. Bỏ trống SDT |
| `D.2.05_bo-trong-ten-va-sdt.png` | D.2.05. Bỏ trống tên và SDT |
| `D.2.06_sdt-khong-du-10-chu-so.png` | D.2.06. SDT không đủ 10 chữ số |
| `D.2.07_sdt-da-ton-tai.png` | D.2.07. SDT đã tồn tại |
| `D.2.08_them-thanh-cong-chu-cua-hang.png` | D.2.08. Thêm thành công chủ cửa hàng |
| `D.2.09_them-thanh-cong-nhan-vien.png` | D.2.09. Thêm thành công nhân viên |
| `D.2.10_nhan-huy.png` | D.2.10. Nhấn Hủy |
| `D.2.11_quay-lai-man-hinh-danh-sach-kh.png` | D.2.11. Quay lại màn hình danh sách KH |

## UC_04.3 Sửa thông tin khách hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `D.3.01_form-sua-chu-cua-hang.png` | D.3.01. Form sửa Chủ cửa hàng |
| `D.3.02_form-sua-nhan-vien.png` | D.3.02. Form sửa Nhân viên |
| `D.3.03_chu-bo-trong-ten.png` | D.3.03. Chủ bỏ trống tên |
| `D.3.04_chu-bo-trong-sdt.png` | D.3.04. Chủ bỏ trống SDT |
| `D.3.05_chu-bo-trong-ten-va-sdt.png` | D.3.05. Chủ bỏ trống tên và SDT |
| `D.3.06_chu-nhap-sai-yeu-cau-sdt.png` | D.3.06. Chủ nhập sai yêu cầu SDT |
| `D.3.07_bi-trung-sdt.png` | D.3.07. Bị trùng SDT |
| `D.3.08_bo-trong-ten.png` | D.3.08. Bỏ trống tên |
| `D.3.09_cap-nhat-thanh-cong.png` | D.3.09. Cập nhật thành công |
| `D.3.10_cap-nhat-thanh-cong.png` | D.3.10. Cập nhật thành công |
| `D.3.11_chu-nhan-huy.png` | D.3.11. Chủ nhấn hủy |
| `D.3.12_quay-lai-man-hinh-chi-tiet-kh.png` | D.3.12. Quay lại màn hình chi tiết KH |
| `D.3.13_nhan-vien-nhan-huy.png` | D.3.13. Nhân viên nhấn Hủy |
| `D.3.14_quay-lai-man-hinh-chi-tiet-kh-doi-voi-nhan-vien.png` | D.3.14. Quay lại màn hình chi tiết KH đối với nhân viên |

## UC_04.4 Thay đổi phân loại khách hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `D.4.01_hien-hop-thoai-thay-doi-phan-loai.png` | D.4.01. Hiện hộp thoại thay đổi phân loại |
| `D.4.02_chon-phan-loai-khac.png` | D.4.02. Chọn phân loại khác |
| `D.4.03_chon-phan-loai-khac.png` | D.4.03. Chọn phân loại khác |
| `D.4.04_thay-doi-phan-loai-thanh-cong.png` | D.4.04. Thay đổi phân loại thành công |
| `D.4.05_thay-doi-phan-loai-that-bai.png` | D.4.05. Thay đổi phân loại thất bại |
| `D.4.06_nhan-nut-huy.png` | D.4.06. Nhấn nút Hủy |
| `D.4.07_dong-hop-thoai-quay-ve-man-hinh-chi-tiet.png` | D.4.07. Đóng hộp thoại, quay về màn hình chi tiết |

## UC_05 Xem số lượng tồn kho

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `E1_xem-so-luong-ton-kho.png` | E1 - Xem số lượng tồn kho |
| `E2_ket-qua-tim-kiem-nhan-xem-tat-ca.png` | E2 - Kết quả tìm kiếm - Nhấn xem tất cả |
| `E3_ket-qua-tim-kiem-nhap-tu-khoa.png` | E3 - Kết quả tìm kiếm - Nhập từ khóa |
| `E4_loi-truy-van-mat-ket-noi.png` | E4 - Lỗi truy vấn mất kết nối |
| `E5_loi-de-trong-tu-khoa.png` | E5 - Lỗi để trống từ khóa |
| `E6_loi-tu-khoa-khong-hop-le.png` | E6 - Lỗi từ khóa không hợp lệ |
| `E7_khong-tim-thay-san-pham.png` | E7 - Không tìm thấy sản phẩm |

## UI17 Quản lý đơn hàng (màn tổng quan)

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `F_quan-ly-don-hang.png` | F - Quản lý đơn hàng |

## UC_06.1 Tạo đơn hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `F1.10_tao-don-thanh-cong.png` | F1.10 - Tạo đơn thành công |
| `F1.1_tao-don-hang-ban-dau.png` | F1.1 - Tạo đơn hàng ban đầu |
| `F1.2_tim-va-chon-khach-hang.png` | F1.2 - Tìm và chọn khách hàng |
| `F1.3_da-chon-khach-hang.png` | F1.3 - Đã chọn khách hàng |
| `F1.4_khong-tim-thay-khach-hang.png` | F1.4 - Không tìm thấy khách hàng |
| `F1.5_tim-kiem-chon-va-nhap-so-luong-san-pham.png` | F1.5 - Tìm kiếm, chọn và nhập số lượng sản phẩm |
| `F1.6_so-luong-khong-hop-le.png` | F1.6 - Số lượng không hợp lệ |
| `F1.7_da-chon-day-du-truong-bat-buoc.png` | F1.7 - Đã chọn đầy đủ trường bắt buộc |
| `F1.8_thieu-truong-bat-buoc.png` | F1.8 - Thiếu trường bắt buộc |
| `F1.9_luu-don-that-bai.png` | F1.9 - Lưu đơn thất bại |

## UC_06.2 Sửa đơn hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `F2.1_don-hang-truoc-khi-sua.png` | F2.1 - Đơn hàng trước khi sửa |
| `F2.2_chon-muc-can-sua.png` | F2.2 - Chọn mục cần sửa |
| `F2.3_sua-thong-tin.png` | F2.3 - Sửa thông tin |
| `F2.4_thong-tin-moi-khong-hop-le.png` | F2.4 - Thông tin mới không hợp lệ |
| `F2.5_don-da-hoan-tat-khong-the-sua.png` | F2.5 - Đơn đã hoàn tất không thể sửa |
| `F2.6_luu-thay-doi-that-bai.png` | F2.6 - Lưu thay đổi thất bại |
| `F2.7_sua-don-hang-thanh-cong.png` | F2.7 - Sửa đơn hàng thành công |

## UC_06.3 Xóa đơn hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `F3.1_don-da-hoan-tat-khong-the-xoa.png` | F3.1 - Đơn đã hoàn tất không thể xóa |
| `F3.2_thong-bao-xac-nhan-xoa.png` | F3.2 - Thông báo xác nhận xóa |
| `F3.3_loi-khong-xoa-duoc.png` | F3.3 - Lỗi không xóa được |
| `F3.4_xoa-thanh-cong-doi-trang-thai.png` | F3.4 - Xóa thành công_đổi trạng thái |

## UC_06.4 Tra cứu đơn hàng

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `F4.1_danh-sach-don-hang-va-khung-tim-kiem-1.png` | F4.1 - Danh sách đơn hàng và khung tìm kiếm 1 |
| `F4.2_danh-sach-don-hang-va-khung-tim-kiem-2.png` | F4.2 - Danh sách đơn hàng và khung tìm kiếm 2 |
| `F4.3_ket-qua-tim-kiem.png` | F4.3 - Kết quả tìm kiếm |
| `F4.4_chi-tiet-don-hang.png` | F4.4 - Chi tiết đơn hàng |
| `F4.5_dieu-kien-tim-kiem-khong-hop-le.png` | F4.5 - Điều kiện tìm kiếm không hợp lệ |
| `F4.6_khong-tim-thay-don-hang.png` | F4.6 - Không tìm thấy đơn hàng |
| `F4.7_khong-tai-duoc-danh-sach.png` | F4.7 - Không tải được danh sách |

## UC_06.5 Xác nhận thanh toán

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `F5.1_thong-bao-xac-nhan-lai.png` | F5.1 - Thông báo xác nhận lại |
| `F5.2_xac-nhan-thanh-cong.png` | F5.2 - Xác nhận thành công |
| `F5.3_loi-khong-the-xac-nhan.png` | F5.3 - Lỗi không thể xác nhận |

## UI24 Quản lý tồn kho (màn tổng quan)

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `G_quan-ly-ton-kho.png` | G - Quản lý tồn kho |

## UC_07.1 Tra cứu tồn kho

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `G1.10_loi-tu-khoa-khong-hop-le.png` | G1.10 - Lỗi từ khóa không hợp lệ |
| `G1.1_tra-cuu-ton-kho.png` | G1.1 - Tra cứu tồn kho |
| `G1.2_tra-cuu-ton-kho.png` | G1.2 - Tra cứu tồn kho |
| `G1.3_chon-1-san-pham-tu-danh-sach.png` | G1.3 - Chọn 1 sản phẩm từ danh sách |
| `G1.4_ket-qua-tim-kiem.png` | G1.4 - Kết quả tìm kiếm |
| `G1.5_ket-qua-tim-kiem.png` | G1.5 - Kết quả tìm kiếm |
| `G1.6_loi-truy-van-mat-ket-noi.png` | G1.6 - Lỗi truy vấn mất kết nối |
| `G1.7_khong-tim-thay-san-pham.png` | G1.7 - Không tìm thấy sản phẩm |
| `G1.8_khong-tai-duoc-danh-sach-san-pham.png` | G1.8 - Không tải được danh sách sản phẩm |
| `G1.9_loi-de-trong.png` | G1.9 - Lỗi để trống |

## UC_07.2 Cập nhật tồn kho

| File trong docs/screens/ | Tên màn hình (Figma) |
|---|---|
| `G2.10_loi-so-luong-khong-hop-le.png` | G2.10 - Lỗi số lượng không hợp lệ |
| `G2.11_loi-mat-ket-noi.png` | G2.11 - Lỗi mất kết nối |
| `G2.1_cap-nhat-ton-kho.png` | G2.1 - Cập nhật tồn kho |
| `G2.2_tim-san-pham-cap-nhat.png` | G2.2 - Tìm sản phẩm cập nhật |
| `G2.3_form-cap-nhat.png` | G2.3 - Form cập nhật |
| `G2.4_form-da-nhap.png` | G2.4 - Form đã nhập |
| `G2.5_xac-nhan-ton-truoc-va-sau.png` | G2.5 - Xác nhận tồn trước và sau |
| `G2.6_cap-nhat-thanh-cong.png` | G2.6 - Cập nhật thành công |
| `G2.7_loi-khong-tai-duoc-danh-sach.png` | G2.7 - Lỗi không tải được danh sách |
| `G2.8_tu-khoa-khong-hop-le.png` | G2.8 - Từ khóa không hợp lệ |
| `G2.9_khong-tim-thay-san-pham.png` | G2.9 - Không tìm thấy sản phẩm |
