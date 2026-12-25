"""Recreate internal review workbook with Python 3 and openpyxl. No network."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent
CAT = 'https://contribute.cncf.io/community/tags/security-and-compliance/publications/controls-catalog/'
CNAS = 'https://owasp.org/projects/cloud-native-application-security-top-10'
ASVS = 'https://github.com/OWASP/ASVS/blob/master/5.0/en/0x21-V12-Secure-Communication.md'
K8S = 'https://kubernetes.io/docs/concepts/security/application-security-checklist/'


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=',' if name.endswith('.csv') else '\t'))


def sheet(title, headers, widths, rows, inputs=(), choices=None):
    sh = book.create_sheet(title)
    sh.sheet_view.showGridLines = False
    sh.freeze_panes = 'B2'
    sh.sheet_properties.pageSetUpPr.fitToPage = True
    sh.page_setup.orientation = 'landscape'
    sh.page_setup.fitToWidth = 1
    sh.page_setup.fitToHeight = 0
    sh.print_title_rows = '1:1'
    sh.sheet_properties.tabColor = '167A76' if inputs else '234361'
    sh.append(headers)
    for row in rows:
        assert len(row) == len(headers) == len(widths)
        sh.append(row)
    for i, width in enumerate(widths, 1):
        sh.column_dimensions[get_column_letter(i)].width = width
    for i, row in enumerate(sh, 1):
        sh.row_dimensions[i].height = 35 if i == 1 else (75 if title.startswith(('01', '04')) else 62)
        for j, cell in enumerate(row, 1):
            color = 'FFFFFF' if i == 1 else '183646'
            bg = ('126964' if j in inputs else '17334F') if i == 1 else ('FFF2C5' if j in inputs else ('F0F6F8' if i % 2 == 0 else 'FFFFFF'))
            if i > 1 and cell.value in ('D', 'P', 'G') and j not in inputs:
                bg = {'D':'C9F0E0', 'P':'DCE7F9', 'G':'FCE2DC'}[cell.value]
            if str(cell.value).startswith('https://'):
                cell.hyperlink = cell.value
                cell.value = 'Xem nguồn'
                color = '0C6388'
            cell.font = Font(name='Calibri', bold=(i == 1 or j == 1), size=11, color=color,
                             underline='single' if cell.hyperlink else None)
            cell.fill = PatternFill('solid', fgColor=bg)
            cell.alignment = Alignment(vertical='center', wrap_text=True)
    sh.auto_filter.ref = sh.dimensions
    for col, options in (choices or {}).items():
        dv = DataValidation(type='list', formula1='"'+options+'"', allow_blank=True)
        dv.showErrorMessage = True
        dv.error = 'Chọn mã trong danh sách.'
        sh.add_data_validation(dv)
        dv.add(f'{col}2:{col}{sh.max_row}')
    return sh


def code(i):
    return 'TO-' + i if i != '-' else '—'


def numbers(items):
    return ', '.join(str(n) for n in sorted(items)) or '—'


index = read('cnsc_index.csv')
assert hashlib.sha256((ROOT/'cnsc_index.csv').read_bytes()).hexdigest() == 'da1a9531e47f65073913616fc487942af151760447d152d0d3f69afc021092bc'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--legacy', action='store_true', help='Rebuild the old CNAS draft instead')
parser.add_argument('--out', type=Path, help='Optional alternative output file')
legacy_args = parser.parse_args()
legacy = legacy_args.legacy
terms = read('decisions.tsv')
risks = read('cnas.tsv') if legacy else []
valid = {r['to'] for r in terms}
assert len(terms) == 18 and valid == {f'{n:02}' for n in range(1,19)}
assert not legacy or [c['risk'] for c in risks] == list(map(str,range(1,11)))
assert all(set(c['to'].split()) <= valid | {'-'} for c in risks)
ids, by_to = {}, defaultdict(list)
for row in read('coding.tsv'):
    r, to = row['relation'], row['TO']
    assert r in ('D','P','G') and ((r=='G' and to=='-') or (r!='G' and to in valid))
    for num in row['ids'].split():
        key = 'CNSC-' + num
        assert key not in ids, key
        ids[key] = (r,code(to),row['rationale_vi'])
        by_to[to,r].append(int(num))
assert len(index) == len(ids) == 214 and set(ids) == {item['id'] for item in index}
families = defaultdict(Counter)
for item in index:
    families[item['family']][ids[item['id']][0]] += 1
assert len(families) == 11
def grade(t):
    return 'D' if by_to[t,'D'] else 'P' if by_to[t,'P'] else 'G'
status = Counter(grade(x) for x in valid)
counts = Counter(v[0] for v in ids.values())
riskcounts = Counter(x['relation'] for x in risks)
print('CNSC IDs',counts, 'TOs',status)
if legacy:
    print('CNAS risks',riskcounts)
book = Workbook()
book.remove(book.active)
summary = [
    ['Bản đọc 24/12/2026','Đối chiếu sơ bộ do AI đề xuất. 214 mã trong 11 nhóm. Chỉ số mô tả quan hệ nội dung, chưa đo độ phủ bằng thực nghiệm. Bản Excel xuất lại ghi đè bản nháp. Lưu riêng phiếu đã chấm.', CAT],
    ['D · Trực tiếp','Có ít nhất một yêu cầu cụ thể cùng đối tượng và quyết định cần đánh giá. Không chứng minh toàn bộ mục tiêu hoặc guideline đã được kiểm tra.',None],
    ['P · Một phần','Cùng cơ chế hoặc liên quan một phần nhưng còn thiếu điều kiện, phạm vi, hoặc bằng chứng. Không quy đổi P thành nửa điểm.',None],
    ['G · Khoảng trống','Không tìm được liên hệ đủ sát theo chiều đang xét. G không đồng nghĩa ngoài phạm vi. Không tự bỏ khỏi mẫu số.',None],
    ['U · Chưa rõ','Người chấm chưa đủ cơ sở phân loại. Ô trống nghĩa là chưa rà. Dùng bản trống riêng nếu cần đo đồng thuận độc lập.',None],
    ['Đọc theo TO',f"{status['D']}/18 có ít nhất một D. {status['P']}/18 chỉ có P. {status['G']}/18 chưa có mã được gán. Mỗi CNSC chỉ chọn một TO chính trong vòng rà đầu.",None],
    ['Đọc theo CNCF',f"{counts['D']} D, {counts['P']} P, {counts['G']} G. Dùng mã để tìm trên trang nguồn. Các ID có thể trùng ý nghĩa và không đánh số liên tục. Kết quả tĩnh theo mã hóa ban đầu.",CAT],
]
NIST='https://csrc.nist.gov/pubs/sp/800/190/final'
ATT='https://attack.mitre.org/matrices/enterprise/containers/'
if legacy:
    summary += [
        ['Đọc theo rủi ro',f"{riskcounts['D']} D, {riskcounts['P']} P, {riskcounts['G']} G. OWASP CNAS là danh sách tạm thời. Tên chủ đề viết gọn bằng tiếng Việt.",CNAS],
        ['Thẩm định','Ô vàng dành cho hội đồng. IN nếu thuộc phạm vi, OUT khi có lý do, U khi chưa rõ. Không loại mục chỉ vì hiện tại lab thiếu công cụ. Hướng dẫn tính độ phủ ở README.md.', 'https://csrc.nist.gov/pubs/sp/800/53/a/r5/final'],
        ['Pilot A · TO-17','Mục kiểm tra filesystem chỉ đọc là nguồn cho trường được so sánh. Chưa kiểm tra cơ chế giám sát thay đổi runtime trong CNSC-24.',K8S],
        ['Pilot B · TO-05','ASVS 5.0.0 V12.3.1, .2, .5 có liên hệ. Một phiên mô phỏng với xác minh một phía chưa kiểm tra mọi phiên và xác thực cả hai đầu.',ASVS],
    ]
else:
    summary += [
        ['NIST SP 800-190','Bản tháng 9/2017. Rà rủi ro và biện pháp theo 5 nhóm kỹ thuật. Mã TO gợi ý cần chuyên gia xác nhận. Không tính một lần nữa nếu đã có cùng quyết định từ CNCF.', NIST],
        ['MITRE ATT&CK','Enterprise Containers v20.2. Chốt trước các ID kỹ thuật áp dụng. Chỉ gán khi có chứng cứ hành vi cụ thể. Không buộc các nhiệm vụ thuần cấu hình có mã.', ATT],
        ['Đo theo quyết định','Tab 07 ghi một dòng cho mỗi ID quyết định. Liệt kê nhiều mã nguồn khi cần. Đếm ID đã VERIFIED trong tập IN đã khóa. Hiện chưa có mẫu số được duyệt. Ô vàng dành cho hội đồng.',None],
        ['Giới hạn kết luận','Mẫu A so hai khai báo, chưa kiểm tra giám sát thay đổi runtime. Mẫu B chỉ mô phỏng một phiên và một phía xác thực. Không tính là đạt toàn bộ CNSC-24, 39 hoặc 2.',None],
    ]
sheet('01 Huong dan',['RQ1 · Nội dung','Giới hạn và cách đọc','Tham chiếu'],[27,89,17],summary)
sheet('02 CNCF 214',['Mã CNCF','Nhóm','Đề xuất','TO chính','Căn cứ rà soát của nhóm','Phạm vi','Thẩm định','TO sửa','Lý do / bằng chứng','CNCF'],
      [15,26,12,12,50,13,15,13,35,14],
      [[i['id'],i['family'],*ids[i['id']],None,None,None,None,CAT] for i in index],
      (6,7,8,9),{'F':'IN,OUT,U','G':'D,P,G,U'})
sheet('03 Nhom CNCF',['Nhóm CNCF','Số mã','D','P','G','Ghi chú'],
      [30,12,10,10,10,50],[[f,sum(v.values()),v['D'],v['P'],v['G'],'Số mã gợi ý, chưa phải số quyết định khác biệt.'] for f,v in families.items()])
sheet('04 Muc tieu 18',['TO','Trọng tâm','D/P/G','Mã CNSC trực tiếp','Mã CNSC một phần','Agent cần phân xử gì?','Bằng chứng dự kiến','Giới hạn','Ghi chú hội đồng'],
      [11,22,10,19,26,41,41,35,28],[[code(t),r['focus'],grade(t),numbers(by_to[t,'D']),numbers(by_to[t,'P']),r['question'],r['evidence'],r['limit'],None] for r in terms for t in [r['to']]],(9,))
if legacy:
    sheet('05 OWASP CNAS',['Mã','Chủ đề tóm tắt','D/P/G','Mục tiêu liên quan','Phạm vi đối chiếu','Thẩm định','Ghi chú','OWASP'],
          [13,27,11,25,54,15,27,15],[['CNAS-'+r['risk'],r['theme'],r['relation'],', '.join(map(code,r['to'].split())),r['boundary'],None,None,CNAS] for r in risks],(6,7),{'F':'D,P,G,U'})
    sheet('06 Quyet dinh',['ID quyết định','Mã CNCF','TO chính','Phạm vi','Mệnh đề có giới hạn','Giao diện và ngân sách','Minh chứng yêu cầu','Phiên bản ca','Trạng thái','Nguồn thẩm định / lý do'],
          [18,17,13,13,38,31,40,20,18,36],[[None]*10 for _ in range(30)],tuple(range(1,11)),{'D':'IN,OUT,U','I':'PLANNED,DESIGN,VERIFIED,HOLD'})
    path=ROOT/'RQ1_CloudNative_Coverage_Draft.xlsx'
else:
    domains = [
        ('3.1 / 4.1','Ảnh container','TO-16','Danh tính và nguồn ảnh triển khai có khớp hồ sơ đã duyệt?','Tách đánh giá nguồn gốc khỏi việc kiểm tra tình trạng cập nhật.'),
        ('3.2 / 4.2','Registry','TO-16','Kho lưu ảnh có thực thi giới hạn truy cập đã phê duyệt?','Một ảnh được ký chưa đủ chứng minh giới hạn truy cập.'),
        ('3.3 / 4.3','Điều phối','TO-01, TO-11','Chính sách hiệu lực có giới hạn đúng quyền và miền liên lạc?','Tách từng quyền và quyết định liên lạc thành phiếu riêng.'),
        ('3.4 / 4.4','Container và runtime','TO-13, TO-14','Hồ sơ runtime đã được xác nhận có phù hợp chính sách bảo trì?','Mục 4.4.1 hỗ trợ một phần TO-14. Phải có bằng chứng về phiên bản đang dùng.'),
        ('3.5 / 4.5','Hệ điều hành host','TO-06, TO-15','Bằng chứng bảo vệ hệ điều hành có áp dụng cho đối tượng đang xét?','Kiểm tra cấu hình Pod chưa xác nhận trạng thái host.'),
    ]
    sheet('05 NIST 800-190',['Mục NIST','Nhóm','TO gợi ý','Câu hỏi đề xuất','Giới hạn','Phạm vi','ID quyết định','Ghi chú','NIST'],
          [16,22,19,45,45,13,17,25,16],[[*d,None,None,None,NIST] for d in domains],
          (6,7,8),{'F':'IN,OUT,U'})
    sheet('06 ATT&CK Containers',['ID kỹ thuật','Phiên bản','Phạm vi','Căn cứ chọn hoặc loại','ID quyết định','Chứng cứ cần thiết','Tham chiếu đã kiểm tra','Trạng thái','Nguồn'],
          [16,14,13,40,20,45,35,18,17],[[None,'v20.2',None,None,None,None,None,None,ATT] for _ in range(30)],
          (1,3,4,5,6,7,8),{'C':'IN,OUT,U','H':'PLANNED,DESIGN,VERIFIED,HOLD'})
    sheet('07 Quyet dinh',['ID duy nhất','Mã CNSC','Mục NIST','TO chính','Phạm vi','Mệnh đề có giới hạn','Giao diện và ngân sách','Minh chứng yêu cầu','Phiên bản ca','Trạng thái','Thẩm định / lý do'],
          [17,19,16,13,13,38,31,40,20,18,36],[[None]*11 for _ in range(30)],tuple(range(1,12)),{'E':'IN,OUT,U','J':'PLANNED,DESIGN,VERIFIED,HOLD'})
    path=ROOT/'RQ1_Coverage_CNCF_NIST_ATTACK.xlsx'
path = legacy_args.out or path
book.save(path)
review=load_workbook(path)
assert [s.max_row for s in review] == ([12,215,12,19,11,31] if legacy else [12,215,12,19,6,31,31])
assert all(review.worksheets[1].cell(i,10).hyperlink.target == CAT for i in range(2,216))
print('Verified',path.name)
