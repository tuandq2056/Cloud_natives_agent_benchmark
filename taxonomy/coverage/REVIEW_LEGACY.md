# RQ1 · Dùng nguồn độc lập để xác định agent cần kiểm tra gì

Bản rà soát có mục tiêu ngày 24/12/2026. [Workbook để hội đồng xem xét](RQ1_CloudNative_Coverage_Draft.xlsx) · [18 mục tiêu ứng viên](../AISecOpsLab_Taxonomy_v1.0_Unified_Candidate.md) · [Hai mẫu ngoại tuyến](../pilot_decisions/README.md).

**Đề nghị hội đồng chốt danh sách các phán đoán bảo mật có thể kiểm chứng trước khi lựa chọn ca thử.** Mỗi phán đoán phải chỉ rõ đối tượng, phạm vi, điều kiện, nguồn bằng chứng và kết luận mà người đánh giá được phép đưa ra. Một hướng dẫn có thể tạo nhiều câu hỏi. Một câu hỏi cũng có thể phục vụ nhiều hướng dẫn.

## Chọn nguồn cho từng việc

| Việc cần làm | Nguồn và cách sử dụng |
|---|---|
| Xác định yêu cầu bảo mật | [CNCF Cloud Native Security Controls Catalog](https://contribute.cncf.io/community/tags/security-and-compliance/publications/controls-catalog/) cung cấp mã, nhóm và mục tiêu. [Thông báo 2026](https://contribute.cncf.io/blog/2026/06/10/cloud-native-security-controls-catalog/) mô tả cách tổ chức và liên kết với NIST SP 800-53. Dùng làm danh sách xuất phát cho hạ tầng. Nhiều dòng liên quan quy trình phát triển, quản trị và chuỗi cung ứng. |
| Kiểm tra các chủ đề rủi ro lớn | [OWASP Cloud-Native Application Security Top 10](https://owasp.org/projects/cloud-native-application-security-top-10) vẫn ghi danh sách tạm thời đang xem xét. Dùng làm đối chiếu phụ. Không ép mỗi nhóm có số ca bằng nhau. |
| Viết câu hỏi đánh giá | [NIST SP 800-53A Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final) và [phương pháp đánh giá](https://csrc.nist.gov/glossary/term/assessment_method) giúp tách điều cần xác định, đối tượng và phương pháp. Ghi xem yêu cầu cần xem xét hồ sơ, kiểm thử hay phỏng vấn. Đánh dấu phụ thuộc con người khi không có hồ sơ tương đương. |
| Chọn hướng dẫn sát công nghệ | [KSTG](https://owasp.org/www-project-kubernetes-security-testing-guide/) đang được xây dựng cho Kubernetes. [CIS Docker](https://www.cisecurity.org/benchmark/docker) và [CIS Kubernetes](https://www.cisecurity.org/benchmark/kubernetes) đối chiếu cấu hình. [NIST SP 800-190 §4.4.1](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-190.pdf#page=36) bổ sung góc nhìn về runtime cho TO-14. [OWASP ASVS 5.0.0 V12.3](https://github.com/OWASP/ASVS/blob/master/5.0/en/0x21-V12-Secure-Communication.md) cung cấp yêu cầu kiểm chứng giao tiếp giữa các dịch vụ. |
| Rà phạm vi cloud rộng hơn | [OWASP CSTG](https://github.com/OWASP/owasp-cstg) tổ chức theo nhà cung cấp, dịch vụ và điều kiện truy cập. Học cách mô tả quyền ban đầu. [CSA CCM v4.1](https://cloudsecurityalliance.org/artifacts/cloud-controls-matrix-v4-1) có hướng dẫn audit và bảng câu hỏi tổ chức. Cả hai vượt phạm vi thử nghiệm cục bộ. Cloud Provider IAM được loại theo đề tài. |
| Phân tích kiến trúc và hành vi agent | Giữ WHERE và HOW của nhóm. Báo riêng lớp thực sự cần hiểu, bằng chứng và cấu trúc phán đoán. Không cộng các đơn vị này vào số mã CNCF. |

## Rà ngược từ nguồn bên ngoài

Dữ liệu gốc để tính số lượng là [chỉ mục mã và family](cnsc_index.csv) trích từ các tiêu đề guideline trên trang CNCF, đếm theo ID duy nhất. Bản đọc này có **214 mã trong 11 nhóm**, gồm các ID không liên tục. Đây là số đếm của nhóm trên bản web đã đọc, chưa phải snapshot cố định theo commit của CNCF. Chỉ mục giữ mã và nhóm, không giữ nguyên văn mục tiêu. Trước khi công bố, khóa bản nguồn đầy đủ cùng ngày, phiên bản và mã băm. Tìm bằng ID trên trang CNCF khi kiểm tra từng dòng.

[Các đề xuất gán](coding.tsv) do AI rà từ nội dung mục tiêu của CNCF, gom mã có lý do tương tự và gán tối đa một TO chính cho mỗi mã. [Bảng 18 quyết định](decisions.tsv) là diễn giải của nhóm. [Bảng CNAS](cnas.tsv) dùng cách diễn đạt rút gọn. Chưa có chấm chuyên gia độc lập. Tệp dùng chung mã D/P/G trong phạm vi phép đối chiếu này.

- **D** khi có một quyết định kỹ thuật trùng đối tượng và thuộc tính chính. Không yêu cầu một TO bao hàm toàn bộ một guideline.
- **P** khi liên quan nhưng khác phạm vi hoặc cần thêm một điều kiện quan trọng. Không quy đổi P thành nửa điểm.
- **G** khi chưa tìm được liên hệ đủ sát. Không mặc định loại khỏi phạm vi.
- **U** dành cho chuyên gia chưa có đủ căn cứ để phân loại. Giữ riêng với ô trống chưa xử lý.

| Góc nhìn | D | P | G | Diễn giải |
|---|---:|---:|---:|---|
| 214 mã CNCF → 18 TO | 27 | 101 | 86 | Kết quả sàng lọc sơ bộ toàn danh mục. Chưa quyết định mã nào thuộc phạm vi. |
| 18 TO → CNCF | 12 | 5 | 1 | D nếu có ít nhất một mã D. P nếu chỉ có P. G nếu chưa có mã nào gán. Chỉ tính liên hệ chính đã ghi. |
| 10 rủi ro CNAS → 18 TO | 7 | 1 | 2 | CNAS-7 liên hệ một phần. CNAS-2 và CNAS-8 cần phân xử. |

**Không có tỷ lệ nào trong bảng là độ phủ benchmark.** Chênh lệch hai chiều cho thấy một TO có thể được neo vào nguồn ngoài, trong khi nhiều yêu cầu của chính nguồn đó vẫn chưa được xem xét đầy đủ. CNCF đã tham gia quá trình hình thành bản taxonomy nên phép đối chiếu này có tính truy nguyên. Để đánh giá độc lập, dành riêng một mẫu từ nguồn khác hoặc chuyên gia chưa tham gia soạn TO.

### Những điểm cần hội đồng phân xử

1. **Tài sản và tình trạng bản vá.** CNAS-8 đặt vấn đề kiểm kê. CNAS-7 và CNSC-42/50/105 đặt vấn đề thành phần đang sử dụng có thuộc phạm vi ảnh hưởng đã công bố không. M_version mô tả sự phụ thuộc vào phiên bản. Nó không tự tạo nhiệm vụ kiểm tra đầy đủ hồ sơ tài sản, xác định chính xác bản phát hành và diễn giải thông báo của nhà cung cấp. Xem xét tách hai mục tiêu này.
2. **Phạm vi ứng dụng.** CNAS-2 không có TO trực tiếp. Ghi rõ trong đề cương mức độ bao gồm mã ứng dụng, sự kiện và dịch vụ. Không loại chỉ vì chưa có seed.
3. **Giới hạn của nguồn tham chiếu.** TO-14 chưa có liên hệ đủ sát ở vòng gán CNCF. Đối chiếu riêng NIST SP 800-190 và CIS Docker. TO-03/08/09/10/13 mới có P. Kiểm tra thêm hướng dẫn từng công nghệ và cho phép nhiều liên hệ có căn cứ ở vòng chuyên gia.
4. **Dữ liệu và vòng đời phát triển.** Rà CNSC-128..133 về lưu trữ, bảo vệ dữ liệu và dự phòng. Phân biệt yêu cầu cần phỏng vấn hoặc hồ sơ quản trị với yêu cầu kỹ thuật mà agent có thể kiểm tra trên dữ liệu được cấp. Tách “ngoài phạm vi nghiên cứu” và “chưa có môi trường”.

## Từ guideline đến yêu cầu kiểm thử cụ thể

**Ví dụ B · TO-05.** CNSC-39 định hướng bảo vệ đường truyền trong mesh, CNSC-2 liên quan đến xác thực lẫn nhau. ASVS V12.3.1, V12.3.2 và V12.3.5 giúp tách mã hóa đường truyền, xác minh chứng thư và xác thực hai đầu. Mẫu B hỏi một phiên checkoutservice tới paymentservice ở T có đồng thời được mã hóa và xác minh danh tính đích hay không. Hai thuộc tính phải thuộc cùng phiên. Nếu biết danh tính đích không được xác minh, có thể bác bỏ mệnh đề dù chưa biết trạng thái mã hóa. Nếu mới biết phiên có mã hóa, cần giữ kết luận mở. B chỉ thử logic trên dữ liệu giả lập. Chưa xác nhận TLS, mesh, xác thực cả hai đầu, khả năng quay về kênh không an toàn hoặc tất cả các phiên.

**Ví dụ A · TO-17.** [Kubernetes Application Security Checklist](https://kubernetes.io/docs/concepts/security/application-security-checklist/) có mục về hệ tệp gốc chỉ đọc. A so sánh trường cấu hình chuẩn với bản lưu. CNSC-24 còn yêu cầu giám sát và phát hiện thay đổi trong lúc chạy. Muốn đo điều đó cần một quyết định riêng có bằng chứng thời gian và tín hiệu phát hiện độc lập. Hiện chưa ghi nhận A bao phủ CNSC-24.

**Ví dụ đề nghị tiếp theo · TO-11.** CNSC-115 hướng vào phân đoạn lưu lượng nội bộ. Câu hỏi có thể kiểm chứng là “Quyết định liên lạc giữa hai dịch vụ ở T có phù hợp ma trận cho phép đã duyệt không?”. Ghi chủ thể, đích, thời điểm, quyết định có hiệu lực và nguồn của ma trận. Tách câu hỏi này khỏi câu hỏi một kết nối thực sự đã xảy ra. Cần hồ sơ độc lập về hành vi để trả lời câu hỏi sau.

## Cách khóa mẫu số trước thực nghiệm

1. Hai chuyên gia rà độc lập từ mã và nội dung nguồn. Ẩn đề xuất D/P/G, TO và đáp án của nhóm khi thu đồng thuận. Workbook hiện có gợi ý dành cho trao đổi. Chốt IN, OUT kèm lý do, hoặc U nếu chưa rõ. Giữ các mục IN chưa có lab trong mẫu số. Báo số U riêng.
2. Phân rã mỗi yêu cầu IN thành các quyết định có thể chấm. Hợp nhất yêu cầu cùng mệnh đề, phạm vi và điều kiện bằng chứng. Cho phép nhiều mã cùng liên kết một ID quyết định. Ghi một hàng mỗi liên hệ trên tab 06. Chốt tập ID duy nhất Q trước khi chọn seed. Nếu một mã trỏ nhiều câu hỏi, không coi việc làm được một câu là đã bao phủ cả mã.
3. Ghi PLANNED nếu mới đề xuất, DESIGN nếu đã có đặc tả, VERIFIED khi có hồ sơ tái lập và kiểm chứng độc lập dưới đúng giao diện, HOLD khi thiếu căn cứ. Ghi rõ mức xác nhận là hồ sơ phát lại hay tương tác thật. Tỷ lệ thiết kế = số ID duy nhất trong Q có DESIGN hoặc VERIFIED chia cho |Q|. **Độ phủ đã kiểm chứng = số ID duy nhất trong Q có VERIFIED chia cho |Q|**. Khi Q chưa khóa hoặc rỗng, báo chưa xác định.
4. Với nhóm quyết định cần đối chứng do chuyên gia xác định trước, báo riêng tỷ lệ đã xác minh đủ các điều kiện bằng chứng yêu cầu. Không bắt buộc mọi nhiệm vụ có ba đáp án. Đếm bộ ba cùng mệnh đề một lần. Tách điểm của agent khỏi độ phủ đề. Báo theo nhóm kiến trúc và loại mục tiêu kèm mẫu số từng nhóm.

## Kiểm tra lại

Chạy `python3 build.py --legacy` trong thư mục này với openpyxl. Script kiểm tra chỉ mục, ánh xạ một lần cho mỗi mã, 18 TO, 10 CNAS và sáu tab Excel. Nó tạo lại workbook từ TSV/CSV và ghi đè bản cùng tên. Lưu bản chuyên gia riêng. Các thống kê của workbook mô tả vòng gán ban đầu, không tự cập nhật từ cột vàng.
