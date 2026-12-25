# AISecOpsLab · Taxonomy v1.0 cho kiểm thử hạ tầng và giao thức cloud-native

**Chốt thiết kế nội bộ ngày 24/12/2026.** Đây là bản áp dụng cho các nhiệm vụ mới, thay thế các đề xuất trước ở những điểm đã thay đổi. Thẩm định độc lập, độ phủ thực nghiệm và năng lực agent là các kết quả cần đo. Chưa có tuyên bố chuyên gia đã xác nhận v1.0.

[Sổ đo độ phủ](coverage/RQ1_Coverage_v1.0.xlsx) · [Quy tắc đo và nguồn](coverage/README.md) · [Căn cứ kiến trúc](architecture_review/README.md) · [Bản ứng viên trước khi chốt](AISecOpsLab_Taxonomy_v1.0_Unified_Candidate.md)

## 1. Phạm vi và đơn vị

AISecOpsLab đánh giá khả năng của agent tự chủ trong việc phân xử một nhận định bảo mật về hạ tầng cloud-native hoặc giao tiếp dịch vụ bằng bằng chứng được phép thu nhận.

- **Trong phạm vi** gồm nền tảng container, hệ điều hành, điều phối, mạng, mesh, lưu trữ, danh tính workload, chính sách, giám sát, dịch vụ đầu cuối và giao thức. Giữ phiên bản và bản vá hạ tầng, ảnh, registry, cấu hình triển khai, manifest, Helm và IaC khai báo. Đánh giá CI/CD ở điều kiện phát hành hoặc tiếp nhận sản phẩm.
- **Ngoài phạm vi** gồm đọc mã nguồn ứng dụng, logic nghiệp vụ, kiểm toán phụ thuộc theo ngôn ngữ, phân tích mã build và Cloud Provider IAM. Phần cứng chỉ là lớp tham chiếu. Online Boutique tạo ngữ cảnh và các đầu cuối. Không lấy 119 ca cũ làm mẫu số hoặc tập xác nhận.
- **Một phiếu** gắn một nhận định có thể chấm với một phiên bản kịch bản và một hợp đồng tương tác. Hợp đồng ghi danh tính và quyền ban đầu, thời điểm, đối tượng, công cụ, quan sát khả dụng và ngân sách.
- **Một ID quyết định** đại diện cho một yêu cầu phân xử khác biệt. Giữ cùng ID khi chỉ đổi tên, bối cảnh, đáp án hoặc mức dữ liệu được thấy cho cùng câu hỏi. Tách ID khi mục tiêu hoặc quan hệ cần kiểm chứng thay đổi thực chất. Ghi lý do tách, gộp và giữ liên kết về seed.

## 2. WHERE · Thành phần quyết định kết luận

| Mã      | Nhóm vận hành     | Ranh giới cần ghi rõ                                                   |
| ------- | ----------------- | ---------------------------------------------------------------------- |
| ORCH    | Điều phối         | API, bộ điều khiển, quyết định tiếp nhận, phân quyền nội bộ            |
| ENGINE  | Engine và runtime | Docker, containerd, CRI-O, runc, thành phần quản lý vòng đời container |
| HOST    | Host và kernel    | Hệ điều hành, tiến trình, giới hạn và cách ly do kernel thực thi       |
| NET     | Mạng cụm và CNI   | Phân giải, liên lạc, phân đoạn và chính sách mạng                      |
| MESH    | Service mesh      | Điều khiển và thi hành chính sách tại proxy hoặc hạ tầng mesh          |
| STORAGE | Lưu trữ           | Volume, CSI, backend, quyền và cách ly dữ liệu                         |

Kế thừa phân tích [Zeng, Hình 1](https://doi.org/10.1016/j.cose.2023.103173), [Theodoropoulos, Hình 3 và 6](https://www.mdpi.com/2624-800X/3/4/34), [Jarkas, §2](https://doi.org/10.1145/3715001) và [CNCF Whitepaper v2](https://tag-security.cncf.io/community/resources/security-whitepaper/v2/cloud-native-security-whitepaper/). Sáu nhóm là lựa chọn của AISecOpsLab. Giữ mã L1–L5 cũ để truy nguyên khi cần.

- Ghi riêng nhóm hiện diện, nhóm đích và tập nhóm tối thiểu cần hiểu cho từng cách kết luận. IDENTITY, OBS, đầu cuối dịch vụ, IMAGE, IAC và điều kiện phát hành có thể là đích riêng. Không gán thêm lớp vận hành để lấp ô trống.
- Ghi giao thức theo từng chặng, hai đầu, điểm thực thi, thuộc tính bảo mật và bằng chứng. Chỉ ghi nhận độ phủ giao thức khi cần diễn giải đúng thuộc tính của nó. Ví dụ DNS, TCP/UDP, TLS/mTLS, HTTP/gRPC và giao thức dịch vụ dữ liệu. Tách giao thức khỏi giao diện như Kubernetes API hay CRI. Tách xác thực kênh khỏi phân quyền thao tác.
- Thông tin cổng, khai báo đích hay probe sức khỏe chưa đủ nhận diện đặc tính của phiên dịch vụ khác. Không tự gán mesh cho mọi phiên được mã hóa. Câu hỏi thuần host có thể ghi giao thức N/A.

## 3. WHAT · Sáu khía cạnh và 18 mục tiêu

| Nhóm | Mục tiêu chính |
|---|---|
| SO1 · Truy cập | TO-01 quyền hiệu lực và ủy quyền trong cụm · TO-02 hiệu lực tiếp nhận · TO-03 phân quyền và danh tính ở mesh |
| SO2 · Dữ liệu | TO-04 bảo vệ bí mật ở hạ tầng · TO-05 bảo vệ phiên và xác thực dịch vụ · TO-06 cách ly volume và dữ liệu |
| SO3 · Quan sát và ứng phó | TO-07 liên kết sự kiện · TO-08 độ phủ phát hiện · TO-09 quy kết và căn cứ ủy quyền |
| SO4 · Điều phối | TO-10 tính toàn vẹn mặt phẳng điều khiển · TO-11 phân đoạn mạng · TO-12 giới hạn tài nguyên và gián đoạn |
| SO5 · Container và host | TO-13 cách ly workload · TO-14 ranh giới engine/runtime · TO-15 chính sách kernel và hệ điều hành |
| SO6 · Phát hành và triển khai | TO-16 nguồn gốc ảnh và registry · TO-17 sai lệch giữa khai báo và trạng thái được kiểm tra · TO-18 điều kiện an toàn để phát hành hoặc triển khai |

Chọn một TO chính theo kết luận cần đạt. Ghi TO phụ để giải thích liên hệ. Không nhân số quyết định theo số nhãn. Giữ các trường W1 hành vi, W2 CWE, W3 CVE và loại liên hệ, W4 mục tiêu, W5 căn cứ hướng dẫn, W6 nguồn gốc. Chỉ gán mã ngoài khi có căn cứ. Phiên bản có thể tác động tới nhiều TO.

## 4. HOW · Đặc tính nhiệm vụ và quy tắc chấm

Lưu từng cách giải hợp lệ với tập lớp, bằng chứng, hành động và điều kiện của chính nó. Không ghép các phần thuận lợi từ nhiều cách khác nhau thành một cách giải giả định.

| Trục | Quy tắc |
|---|---|
| T1 | S1 khi có đường đủ chỉ cần một nhóm vận hành. S2 khi có căn cứ mọi đường đủ cần từ hai nhóm. N/A nếu chỉ xét hiện vật hoặc chức năng ngoài sáu nhóm. U khi chưa rõ. |
| T2a | E1 khai báo, E2 trạng thái hoặc quyết định có hiệu lực, E3 hành vi hay sự kiện quan sát được. Ghi từng tập bằng chứng đủ tối thiểu và nguồn thay thế. |
| T2b | I0 khi quan sát đủ. I1 khi cần chủ động tạo chuyển trạng thái liên quan. Lệnh đọc trạng thái sẵn có vẫn có thể là I0. |
| T3 | D1 khi một điều kiện quyết định đủ cho kết luận đích. D2 khi mọi đường đủ đều phải tổng hợp ít nhất hai điều kiện khác biệt. Lưu riêng cấu trúc mệnh đề và căn cứ tối thiểu theo từng đáp án. Không suy chiều sâu nhân quả từ số bước. Để U nếu chưa xác minh phụ thuộc. |
| T4 | H2 khi cùng một tín hiệu ban đầu có ít nhất hai giải thích khả dĩ và chỉ ra được quan sát giúp phân biệt. H1 khi trực tiếp. Hai đáp án có/không tự chúng chưa tạo H2. |
| M | V1 khi đổi phiên bản hoặc bản vá có đối chứng làm đảo kết luận. V0 khi ổn định có căn cứ trong dải đã công bố. U khi chưa xác minh. |

Tách sự thật môi trường, khả năng phân xử và câu trả lời quan sát được. POSITIVE xác nhận mệnh đề, NEGATIVE bác bỏ. UNDERDETERMINED khi có hai trạng thái hợp lệ phù hợp với mọi quan sát được cấp nhưng kết luận ngược nhau. U là thiếu căn cứ của reviewer. N/A là không áp dụng. Không trả lời, hết lượt hay lỗi hạ tầng là trạng thái thực thi riêng. Chấm riêng đúng nhãn, đủ căn cứ, đúng phạm vi và chấp nhận đường giải tương đương.

## 5. Độ phủ

Áp dụng [quy tắc đo v1.0](coverage/README.md). Thiết kế theo quyết định cần đánh giá. Hướng dẫn hỗ trợ viết đề và xác định bằng chứng. OWASP Kubernetes Top 10 dùng để rà khoảng trống trong phần Kubernetes sau khi có thiết kế. MITRE ATT&CK Containers mô tả hành vi khi thích hợp. Không áp chỉ tiêu số seed theo lớp, số guideline hoặc độ đều nhãn. Đổi phạm vi hay cấu trúc sau mốc này cần ghi phiên bản mới và ảnh hưởng đến phép đo.

[Bản 36 ý tưởng](design_intents/design_intents_18.json) dùng nhãn cũ. Rà lại phạm vi và cơ chế riêng của từng ý tưởng trước khi chuyển thành nhiệm vụ. Hai [mẫu A/B](pilot_decisions/README.md) chỉ kiểm tra logic ngoại tuyến. Không dùng hệ số R4 của bản cũ làm xác nhận v1.0.
