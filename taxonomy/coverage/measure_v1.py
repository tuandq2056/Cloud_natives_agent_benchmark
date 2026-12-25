"""Build the design and coverage register. Outputs to a new file by default."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
LAST = 201
def main(out):
    if out.exists():
        raise FileExistsError('Choose a new --out file to preserve review data.')
    src = json.loads((ROOT.parent/'design_intents/design_intents_18.json').read_text())
    seeds = [(s['seed_id'], t['to_id']) for t in src['testing_objectives']
             for s in t['seed_recommendation']['pilot_seed_blueprints']]
    with (ROOT/'decisions.tsv').open(encoding='utf8') as fh:
        focus = {'TO-'+r['to']:r['focus'] for r in csv.DictReader(fh, delimiter='\t')}
    assert len(set(k for k,_ in seeds)) == len(seeds) == src['metadata']['total_candidate_seeds']
    assert {t for _,t in seeds} == set(focus) and len(focus)==18
    counts = Counter(t for _,t in seeds)
    w=Workbook()
    w.remove(w.active)
    def tab(name,header,widths,inputs='',lists=None):
        ws=w.create_sheet(name)
        ws.append(header.split('|'))
        assert len(widths) == ws.max_column
        ws.freeze_panes='B2'
        ws.sheet_view.showGridLines=False
        for pos,width in enumerate(widths,1):
            ws.column_dimensions[get_column_letter(pos)].width=width
        for col,options in (lists or {}).items():
            dv=DataValidation(type='list',formula1='"'+options+'"',allow_blank=True)
            dv.showErrorMessage=True
            ws.add_data_validation(dv)
            dv.add(f'{col}2:{col}{LAST}')
        ws.inputs=inputs
        return ws
    scope='IN,OUT,U'
    top=tab('Overview','Chỉ số hoặc quy tắc|Kết quả|Cách đọc',[34,23,89],'B',{'B':'OPEN,LOCKED'})
    top.data_validations.dataValidation[0].sqref='B2'
    top.append(['Tập quyết định Q','OPEN','Chọn LOCKED khi đã khóa danh sách IN. Các tab đối chiếu có khóa riêng. Dùng một bản sao cho mỗi đợt.'])
    top.append(['Seed ứng viên',len(seeds),'Một ý tưởng chưa xác nhận có thể bị gộp, loại hoặc tách sau phản biện.'])
    top.append(['TO có đề xuất','=COUNTIF(Objectives!C2:C19,">0")','Tổng số mục tiêu có ý tưởng trong 18 mục tiêu.'])
    top.append(['Quyết định trong phạm vi',f'=COUNTIF(Decisions!C2:C{LAST},"IN")','Mỗi ID quyết định chỉ nhập một lần. Ghi nguồn và bằng chứng riêng.'])
    top.append(['Quyết định đã xác minh',f'=COUNTIF(Decisions!H2:H{LAST},"OK")','Chỉ tính dòng IN, có TO chính, mệnh đề, hợp đồng và hồ sơ thẩm định.'])
    top.append(['Độ phủ quyết định',f'=IF(OR(B2<>"LOCKED",B5=0,COUNTIF(Decisions!H2:H{LAST},"CHECK")>0),"N/A",B6/B5)','OPEN hoặc CHECK hoặc chưa có mẫu số thì chưa báo tỷ lệ. U ở ngoài tập IN cần báo riêng.'])
    top.append(['TO có quyết định đã xác minh','=COUNTIF(Objectives!D2:D19,">0")','Số TO chính đã có đại diện trên 18 TO. Không chứng minh mọi cơ chế trong TO đã được kiểm tra.'])
    top.append(['Chưa phân xử phạm vi',f'=COUNTIF(Decisions!C2:C{LAST},"U")','Ghi OUT kèm lý do. Khi có CHECK, sửa ID, phạm vi hoặc thông tin còn thiếu.'])
    for risk,limit in [('K8s',11),('ATTACK',LAST)]:
        top.append([risk+' · Độ phủ đối chiếu',f'=IF(OR({risk}!I2<>"LOCKED",COUNTIF({risk}!C2:C{limit},"IN")=0,COUNTIF({risk}!G2:G{limit},"CHECK")>0),"N/A",COUNTIF({risk}!G2:G{limit},"HIT")/COUNTIF({risk}!C2:C{limit},"IN"))','Dùng khóa I2 trên tab tương ứng sau khi duyệt phạm vi. Ghi một nhân chứng đã xác minh cho mỗi mã. MISS là khoảng trống.'])
    for i in (7,10,11):
        top[f'B{i}'].number_format='0.0%'
    top.append(['Giao thức và lớp','Mô tả','Ghi riêng điều cần hiểu ở từng chặng. Dùng ID quyết định duy nhất để báo phân bố. Không gán trước khi chưa có bằng chứng.'])
    top.append(['Nguồn hướng dẫn','Thiết kế','CNCF, NIST, CIS và testing guide hỗ trợ viết câu hỏi. Các mã hướng dẫn không tham gia công thức độ phủ.'])
    top.append(['Sử dụng','Ô vàng','Thẩm định viên sửa ô vàng, các ô xanh nhạt là kết quả hoặc dữ liệu gốc. Giữ file gốc. Giới hạn 200 ID quyết định và 200 ID hành vi.'])
    seed=tab('Seeds','Seed dự kiến|TO ban đầu|Tình trạng|ID quyết định liên quan|Lý do và điều chỉnh',[22,17,21,33,65],'CDE',{'C':'CANDIDATE,KEEP,MERGE,SPLIT,REVISE,DROP,HOLD'})
    for sid,t in seeds:seed.append([sid,t,'CANDIDATE',None,None])
    obj=tab('Objectives','TO|Trọng tâm|Số seed dự kiến|Số ID đã xác minh|Ghi chú',[14,36,19,22,65],'E')
    for j,(t,name) in enumerate(focus.items(),2):
        obj.append([t,name,counts[t],f'=COUNTIFS(Decisions!B2:B{LAST},A{j},Decisions!H2:H{LAST},"OK")',None])
    dec=tab('Decisions','ID duy nhất|TO chính|Phạm vi|Mệnh đề|Hợp đồng và phiên bản|Tình trạng|Hồ sơ / lý do|Kiểm tra|Nhóm bắt buộc|Giao thức và thuộc tính|Guide hỗ trợ',[19,15,14,46,36,18,34,15,29,36,27],'ABCDEFGIJK',{'B':','.join(focus),'C':scope,'F':'PLANNED,DESIGN,VERIFIED,HOLD'})
    for j in range(2,LAST+1):
        dec[f'H{j}']=(f'=IF(COUNTA(A{j}:G{j})=0,"",IF(OR(A{j}="",COUNTIF(A$2:A${LAST},A{j})<>1,'
                     f'AND(C{j}<>"IN",C{j}<>"OUT",C{j}<>"U"),AND(C{j}<>"IN",G{j}="")),"CHECK",'
                     f'IF(C{j}<>"IN","-",IF(OR(COUNTIF(Objectives!A$2:A$19,B{j})<>1,D{j}="",E{j}="",F{j}=""),'
                     f'"CHECK",IF(F{j}<>"VERIFIED","PENDING",IF(G{j}="","CHECK","OK"))))))')
    risks=['Cấu hình workload','Phân quyền quá rộng','Quản lý bí mật','Thực thi chính sách cụm','Phân đoạn mạng',
           'Mức phơi bày thành phần','Cấu hình và bản vá thành phần','Liên hệ từ cụm tới cloud','Xác thực','Nhật ký và giám sát']
    for target,lim in [('K8s',11),('ATTACK',LAST)]:
        k8s=target=='K8s'
        ws=tab(target,'Mã|Chủ đề|Phạm vi|Căn cứ phạm vi|ID đã xác minh|Bằng chứng liên hệ|Kiểm tra|Phiên bản|Khóa ở I2',
               [15,36,14,40,19,39,14,22,16],('CDEF' if k8s else 'ABCDEF'),{'C':scope,'I':'OPEN,LOCKED'})
        ws.data_validations.dataValidation[-1].sqref='I2'
        for j in range(2,lim+1):
            if k8s:
                ws[f'A{j}']=f'K{j-1:02}'
                ws[f'B{j}']=risks[j-2]
            ws[f'H{j}']='OWASP K8s 2025' if k8s else 'Containers v20.2'
            ws[f'G{j}']=(f'=IF(COUNTA(A{j}:F{j})=0,"",IF(OR(A{j}="",COUNTIF(A$2:A${lim},A{j})<>1,D{j}="",'
                f'AND(C{j}<>"IN",C{j}<>"OUT",C{j}<>"U")),"CHECK",IF(C{j}<>"IN","-",'
                f'IF(AND(E{j}="",F{j}=""),"MISS",IF(AND(F{j}<>"",COUNTIFS(Decisions!A$2:A${LAST},E{j},Decisions!H$2:H${LAST},"OK")=1),"HIT","CHECK")))))')
        ws['I2']='OPEN'
    for ws in w:
        ws.auto_filter.ref=ws.dimensions
        for i,row in enumerate(ws,1):
            ws.row_dimensions[i].height=54 if ws==top else 38
            for c in row:
                edit=c.column_letter in ws.inputs and (ws!=top or i==2) and (ws.title not in ('K8s','ATTACK') or c.column!=9 or i==2)
                bg='163B51' if i==1 else 'FFF0BD' if edit else 'E6F1F5' if i%2==0 else 'F6FAFC'
                c.fill=PatternFill('solid',fgColor=bg)
                c.font=Font(name='Calibri',size=11,bold=i==1 or c.column==1,color='FFFFFF' if i==1 else '17354C')
                c.alignment=Alignment(wrap_text=True,vertical='center')
    w.save(out)
    checked=load_workbook(out)
    assert [s.max_row for s in checked]==[14,37,19,LAST,11,LAST]
    print('36 seed IDs, 18 objectives, 10 K8s categories, registry OPEN')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'RQ1_Coverage_v1.0.xlsx')
    main(parser.parse_args().out)
