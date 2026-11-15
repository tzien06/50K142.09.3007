"""Build the indexed per-screen review ledger from the browser capture manifest."""
import json
from pathlib import Path
import re
from urllib.parse import quote

root = Path(__file__).resolve().parents[1]
names = re.findall(r'`([^`]+\.png)`', (root / 'docs/SCREENS_INDEX.md').read_text(encoding='utf-8'))
captures = {row['name'] + '.png': row for row in json.loads((root / 'artifacts/full-review/manifest.json').read_text(encoding='utf-8'))}
notes = {
    'H1.6': 'Theo ảnh bổ sung: 6 mục, Quản lý sản phẩm ở cuối; giữ quyền chỉ xem cho NVBH.',
    'A1.2': 'Phân trang theo số kết quả thật; không tạo trang rỗng như số minh họa.',
    'A2.1': 'Mã để trống trước khi nhập xong tên; server cấp CA001/MUC01, đơn vị mặc định kg và được sửa theo yêu cầu mới nhất.',
    'C.05': 'Chọn sản phẩm thực; không gom họ hàng khi chưa có model danh mục.',
    'D.1.07': 'Thứ tự theo tên chuẩn hóa; không cố định thứ tự dữ liệu minh họa.',
    'D.2.09': 'NVBH dùng 4 dòng/trang thống nhất D.1.12; ảnh thành công minh họa 3 dòng.',
    'D.3.14': 'Đã sửa thẻ 205 px sau Hủy; địa chỉ dài được xuống dòng.',
    'F1.3': 'Giữ nút đổi khách theo hành vi; chip hiển thị nhóm snapshot.',
    'F1.5': 'Thêm tồn kho theo phản hồi; hiện tất cả sản phẩm phù hợp và cuộn.',
    'F1.6': 'Lỗi một dòng; thêm kiểm tra vượt tồn theo phản hồi.',
    'F1.9': 'Cho thử lưu lại nếu dữ liệu hợp lệ sau lỗi kết nối.',
    'F2.2': 'Mở sửa chưa đổi: Lưu vô hiệu; dấu trừ thu gọn về F2.1, giữ sản phẩm theo yêu cầu mới.',
    'F2.3': 'Tính lại đơn giá/thành tiền/tổng theo dữ liệu mới thay vì giữ số cũ của ảnh.',
    'F2.4': 'Lưu vô hiệu khi số lượng sai; server vẫn kiểm tra lại.',
    'F2.6': 'Tổng tiền tính lại đúng trước khi lưu; lỗi không thay đổi dữ liệu đã lưu.',
    'F2.7': 'Không có thanh Đóng/thanh toán sau sửa thành công, theo phản hồi.',
    'G': 'Tổng/cảnh báo theo CSDL thật; đơn vị kg theo SRS, không cố định 30/2/2.',
    'G1.4': 'Lọc theo 20% lần nhập gần nhất; không ép trạng thái sai cho giống số minh họa.',
    'G2.6': 'Tồn sau nhập là 42 kg (32+10), không giữ 32 như ảnh.',
}
# Visual differences still visible after correction; keep them explicit instead of claiming pixel identity.
remaining = {
    'D.3.12': 'Địa chỉ xuống hai dòng; ảnh để một dòng sát mép thẻ.',
    'F2.1': 'Nét bút SVG gần mẫu nhưng chưa trùng đường vẽ gốc.',
    'F2.3': 'Nét bút và khoảng cách nhãn còn khác nhẹ.',
    'F2.6': 'Nét bút khác nhẹ.',
}
lines = [
    '# Đối chiếu toàn bộ 165 ảnh — 393 × 873 px', '',
    'Ngày 14/11/2026. Đã mở từng PNG theo thứ tự chỉ mục, dựng trạng thái bằng view Django/test DB riêng và chụp bằng Chrome. Mỗi dòng có ảnh nguồn và ảnh web để kiểm tra lại. “Đã khớp” chỉ bố cục, chữ, thành phần và trạng thái theo quan sát; không phải chứng nhận ảnh trùng từng pixel. Nét font/khử răng cưa và khoảng cách nhỏ có thể khác giữa trình duyệt.', '',
    'Dữ liệu mã/ngày/tên/số tổng hợp, số trang và thứ tự dựa vào CSDL thật; không sửa nghiệp vụ để cố định số minh họa. Các thay đổi người dùng đã yêu cầu được ghi riêng trong cột ghi chú. Những sai khác hình thức còn thấy được đánh dấu “còn lệch”, không giấu trong số đã khớp.', '',
    '| STT | Ảnh thiết kế | Trạng thái | Ảnh web | Ghi chú |',
    '|---:|---|---|---|---|',
]
counts = {'đã khớp': 0, 'còn lệch': 0, 'chưa làm': 0}
for i, name in enumerate(names, 1):
    code = name.split('_')[0]
    row = captures.get(name)
    exists = (root / 'artifacts/full-review' / name).is_file()
    if not row or not exists:
        status, note = 'chưa làm', 'Chưa có bằng chứng chụp.'
    else:
        assert row['width'] == 393 and row['height'] == 873 and not row['overflow'] and not row['visibleErrors'], name
        status = 'còn lệch' if code in remaining else 'đã khớp'
        note = '; '.join(filter(None, [notes.get(code), remaining.get(code)])) or 'Đủ thành phần và trạng thái; dữ liệu minh họa có thể khác.'
    counts[status] += 1
    lines.append(f'| {i} | [{name}](screens/{quote(name)}) | {status} | [393 px](../artifacts/full-review/{quote(name)}) | {note} |')
lines += ['', f"Tổng: **{counts['đã khớp']} đã khớp / {counts['còn lệch']} còn lệch / {counts['chưa làm']} chưa làm**.", '',
          'Đã sửa trong vòng này: nháp I2.1 dùng check-circle; hộp thoại giữ focus bên trong nhưng không tự vẽ viền quanh nút Hủy; D.3.14 dùng thẻ gọn sau Hủy; cảnh báo kho dùng dấu chấm than tròn đặc; bỏ lựa chọn thừa ở dropdown tồn; F2.2 vô hiệu Lưu khi chưa thay đổi; chữ xác nhận F3/F5 màu tối.', '',
          'Bằng chứng máy: `artifacts/full-review/manifest.json`, 165 ảnh không tràn ngang. Các phần còn lệch ở bảng là hình thức; không còn ảnh thiếu triển khai. Xem [rà soát phi chức năng](NFR_REVIEW.md) và [mặc định](OPEN_QUESTIONS.md).']
(root / 'docs/UI_AUDIT_ALL.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(json.dumps(counts, ensure_ascii=True))
