"""Render an already calculated report; no ORM or HTTP dependency."""
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def workbook_bytes(report, summary):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Báo cáo'
    sheet.append(['BÁO CÁO DOANH THU / LỢI NHUẬN'])
    sheet.merge_cells('A1:E1')
    sheet.append([summary])
    sheet.merge_cells('A2:E2')
    sheet.append(['Đơn vị: VNĐ'])
    sheet.append(['Nhóm khách hàng', 'Mặt hàng', 'Doanh thu', 'Chi phí nhập', 'Lợi nhuận'])
    for row in report['rows']:
        sheet.append([row['group_name'], row['product_name'], row['revenue'], row['cost'], row['profit']])
    sheet.append(['Tổng cộng', '', report['revenue'], report['cost'], report['profit']])
    for row in sheet:
        for cell in row:
            if isinstance(cell.value, str):
                # Names are text even if they start with '='; never spreadsheet formulas.
                cell.data_type = 's'
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            if cell.row >= 5 and cell.column >= 3:
                cell.number_format = '#,##0;[Red]-#,##0'
    for row_number in (1, 4, sheet.max_row):
        for cell in sheet[row_number]:
            cell.font = Font(bold=True, color='8C4227')
            if row_number != 1:
                cell.fill = PatternFill('solid', fgColor='FCE9A4')
    for column, width in enumerate((25, 32, 20, 20, 20), 1):
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.freeze_panes = 'C5'
    sheet.auto_filter.ref = f'A4:E{sheet.max_row - 1}'
    sheet.print_title_rows = '1:4'
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.orientation = 'landscape'
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = 1, 0
    sheet.print_options.horizontalCentered = True
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()

