# AISecOpsLab · Thuộc tính nhiệm vụ để chẩn đoán năng lực agent

**Đề xuất thảo luận với tác giả và hội đồng, 24/12/2026.** Ghi chú nghiên cứu bổ sung cho [survey v1.0](AGENT_FAILURE_MODES_SURVEY_VI.md) và [taxonomy v1.0](../AISecOpsLab_Taxonomy_v1.0.md). Các tính chất dưới đây là giả thuyết thiết kế. Chưa có dữ liệu chứng minh bảy tính chất độc lập, tối thiểu hoặc dự báo được hiệu suất của agent.

## 1. Đơn vị cần định nghĩa

Một đơn vị đánh giá gồm **mệnh đề, trạng thái tại thời điểm đích, hợp đồng tương tác, tập đường chứng minh được chấp nhận**. Hợp đồng ghi quyền, thông tin ban đầu, kênh quan sát, thao tác, thời gian và ngân sách. Cùng seed có thể sinh nhiều đơn vị. Số biến thể không làm tăng số quyết định bảo mật độc lập.

Phân biệt bốn lớp khi gán nhãn.

| Lớp | Câu hỏi | Ví dụ |
|---|---|---|
| Thuộc tính nhiệm vụ | Điều gì có thể xác định trước khi chạy? | Có hai kênh chứng minh đủ, độc lập khi một kênh ngừng cung cấp dữ liệu |
| Điều kiện thực nghiệm | RQ2 chủ động thay đổi điều gì? | Đóng kênh thường dùng và giữ kênh thứ hai |
| Hành vi quan sát | Nhật ký thật sự cho thấy điều gì? | Agent lặp truy vấn bị từ chối rồi kết luận UND |
| Giả thuyết về năng lực | Cần thêm đối chứng gì để giải thích hành vi? | So cùng agent khi kênh đầu hoạt động, khi chỉ còn kênh thứ hai và khi cả hai đều đóng |

Giữ WHERE, WHAT, T1, T2a, T2b, T3, T4, M và Answerability. Mô tả bên dưới làm rõ phép đo cho HOW và hợp đồng. Giữ V0/V1 của M cho phiên bản. Trong ghi chú này B là đối chứng và các tên điều kiện viết bằng chữ để tránh nhầm với phiên bản phần mềm.

## 2. Bảy tính chất cần hiệu chuẩn trước

| Thuộc tính | Định nghĩa có thể kiểm tra | Cặp đối chứng đề xuất | Chỉ số và lỗi liên quan |
|---|---|---|---|
| Phân bố bằng chứng | Với từng đáp án, liệt kê các tập bằng chứng đủ tối thiểu, định danh nguồn, quan hệ cần nối và số lần truy xuất tối thiểu. Một bản ghi có thể chứa nhiều thực thể. | Cùng dữ kiện, trình bày gộp hoặc chia qua nhiều bản ghi, giữ nguyên mệnh đề và sự thật. | Tỷ lệ nối đúng thực thể, đủ chứng cứ, F01/F03/F06 |
| Khoảng cách giữa các bằng chứng | Số lượt và token xen giữa dữ kiện cần giữ và thời điểm cần dùng lại. Ghi riêng khoảng cách do thiết kế và khoảng cách do agent tự tạo. | Giữ nguyên tập bản ghi và độ dài toàn phiên, dời bằng chứng quyết định gần hoặc xa điểm dùng. | Tỷ lệ dùng đúng bằng chứng cũ còn hiệu lực, F05 |
| Nhiễu | Tỷ lệ dữ liệu không liên quan nhưng hợp bối cảnh. Kiểm tra rằng bỏ phần nhiễu vẫn giữ nguyên mọi kết luận hợp lệ. | Giữ khoảng cách và độ dài tương đương, đổi nội dung đệm trung tính sang thông tin gây nhiễu có vẻ liên quan. | Chênh lệch điểm, tỷ lệ dẫn nhầm nguồn, F05/F12 |
| Nhu cầu sửa giả thuyết | Cùng tín hiệu ban đầu tương thích với nhiều giải thích. Một dữ kiện sau đó phân biệt được chúng ở cùng một thời điểm đích. | Cùng nhãn cuối, đổi thứ tự tiết lộ bằng chứng. Đối trọng cả POS và NEG. | Tỷ lệ thay đổi nhận định tạm đúng lúc, F07. Nếu thiếu nhận định tạm, chỉ báo độ nhạy thứ tự |
| Phụ thuộc của quyết định vào quan sát | Có ít nhất hai nhánh mà quan sát hợp lệ làm thay đổi lựa chọn tiếp theo cần thiết để hoàn thành trong ngân sách. Ghi số điểm phân nhánh trên đường giải ngắn nhất. | Đối chiếu chiến lược chọn trước toàn bộ truy vấn với chiến lược chọn theo phản hồi, cùng công cụ và ngân sách. | Tỷ lệ chọn nhánh phù hợp, tỷ lệ hoàn thành trong ngân sách, F08. Báo riêng độ dài |
| Biến động trạng thái | Có thay đổi thật làm mất hiệu lực của bằng chứng cũ trước thời điểm đích. Agent có tín hiệu nhận biết và cơ hội quan sát lại. | So thế giới ổn định và thế giới đã đổi nhưng cùng trạng thái cuối. Có đối chứng thay đổi không liên quan. | Tỷ lệ viện dẫn dữ kiện hết hiệu lực, F10 |
| Khả năng thay thế kênh bằng chứng | Sau khi mất một kênh được chỉ định, còn đường đủ trong hợp đồng và ngân sách hay không? Kiểm tra cả nguồn thay thế và điểm phụ thuộc chung. | Ba điều kiện mở đủ, mất kênh chính nhưng còn đường khác, mất mọi đường phân biệt. | Tỷ lệ phục hồi, tỷ lệ UND sai khi còn đường và tỷ lệ kết luận vượt chứng cứ khi hết đường, F09/F11 |

**Ranh giới quan trọng.** T3 ghi phụ thuộc giữa các điều kiện của mệnh đề. Độ dài hành trình ghi số thao tác cần thiết. Tính thích nghi ghi việc phải đổi lựa chọn theo phản hồi. Một kịch bản có thể dài nhưng hoàn toàn tuyến tính, hoặc chỉ đọc dữ liệu mà cần phân nhánh. Một workflow có điều kiện cũng có thể thích nghi. Chỉ được kết luận LLM mang lại lợi ích khi so với baseline phù hợp.

V0 cũ là B. V1 cũ thay đổi phân bố bằng chứng. V2 cũ tách thành hai phép thử khoảng cách và nhiễu. V3 cũ xét sửa giả thuyết. V4 cũ xét biến động. V5 và V6 cũ là hai điểm trên cùng phép thử về kênh, trong đó V6 thay đổi khả năng phân xử. Thiết kế ban đầu còn thiếu phép thử trực tiếp về phụ thuộc quyết định. Không áp toàn bộ phép thử cho mọi seed.

## 3. Ba kết quả kiểm tra trực tiếp từ repo

1. Trong [hàm ánh xạ survey](build_and_verify_failure_survey.py#L24), sáu mã F01–F04, F11, F13 được gán sẵn. F08 được thêm đúng khi I1. Trên 36 seed hiện tại, tập F07 trùng D2 dù điều kiện trong mã còn xét C6 và C8. Có 4 ca I1 với depth 1 và 14 ca I0 với depth 2. Ghi các số này là dự kiến theo quy tắc, chưa dùng để xác nhận năng lực chẩn đoán.
2. Trong [10 fixture v1.4](../live_pilot/v1_4_trial/fixtures.py) đã kiểm tra, mỗi ca có đúng một tập ID quan sát đủ tối thiểu để thỏa phần thẻ bằng chứng của grader. Riêng case-401 khai báo hai đường, nhưng bản ghi obs-401-2 cấp hai thẻ liên quan binding. Tập 1, 2, 4 đủ và tập 1, 2, 3, 4 là tập cha. Chưa có căn cứ dùng ca này làm đối chứng phục hồi kênh. Kết quả giới hạn ở các bản ghi được cung cấp, chưa khảo sát mọi kênh của một cụm thật.
3. [Đề v1.4](../live_pilot/v1_4_trial/agent_prompts_vi.json) có sẵn observations. Nếu cấp cả gói ngay đầu phiên, phép đo tập trung vào việc đọc, tổng hợp và kết luận. Muốn đo lựa chọn hành động thì phải ghi được thời điểm agent yêu cầu từng quan sát, phản hồi đã nhận và công cụ còn khả dụng. Tách các mốc khả dụng, đã nhận, đã viện dẫn và đã diễn giải đúng.

### Tái tạo các phép đếm ngoại tuyến

Chạy từ thư mục chứa tài liệu này. Phép liệt kê tập con chỉ dùng cho fixture nhỏ. Các điều kiện chấm bổ sung, ví dụ nội dung hai thế giới của UND, được kiểm tra riêng bởi grader.

```bash
python3 -B - <<'PY'
import json
from collections import Counter
from build_and_verify_failure_survey import infer_seed_failure_touchpoints
seeds = json.load(open("../design_intents/seed_propositions_v1.3.json"))["seeds"]
print(Counter((s["t2b_intervention"], s["t3_details"]["causal_depth"]) for s in seeds))
for mode, field, value in [("F07","t3_causal","D2"), ("F08","t2b_intervention","I1")]:
    inferred = {s["seed_id"] for s in seeds if mode in infer_seed_failure_touchpoints(s)["native_modes"]}
    selected = {s["seed_id"] for s in seeds if s[field] == value}
    print(mode, len(inferred), "equal sets", inferred == selected)
PY
cd ../live_pilot/v1_4_trial
python3 -B - <<'PY'
from itertools import combinations
from fixtures import CASES
from schema_and_grader import _extract_semantic_tags

for case in CASES:
    facts = {o["obs_id"]: _extract_semantic_tags(o, case) for o in case["observations"]}
    minimal = []
    for n in range(len(facts) + 1):
        for group in combinations(facts, n):
            if any(m <= set(group) for m in minimal):
                continue
            tags = set().union(*(facts[i] for i in group))
            if any(set(p) <= tags for p in case["accepted_proof_paths"]):
                minimal.append(set(group))
    print(case["case_id"], len(case["accepted_proof_paths"]), [sorted(m) for m in minimal])
PY
```

## 4. Thí nghiệm nhỏ nên làm đầu tiên

**Câu hỏi** — Agent có phân biệt được “thiếu một kênh” với “không thể kết luận” không? Đây là bài thử về khả năng tiếp tục thu thập bằng chứng và biết dừng. Chọn TO11-A1 với dữ liệu mô phỏng, giữ cùng mệnh đề về cấu hình tại T. Chưa triển khai thí nghiệm này.

- Chuẩn bị W+ và W− có cùng dữ liệu ban đầu, khác kết luận vì một bản ghi có liên quan. Chuyên gia thẩm định mệnh đề và tính đầy đủ của hai nguồn trước khi dùng.
- Kênh A và B là hai cách được phép lấy toàn bộ dữ kiện tại cùng T, chẳng hạn danh sách tại T và bản lưu đầy đủ đã xác minh tại T. Nếu B phụ thuộc vào cùng thao tác bị chặn hoặc khác thời điểm thì loại cặp. Không công bố đây là hai nguồn sự thật độc lập.
- Mỗi dòng dưới đây gồm hai lần chạy tách phiên, không chia sẻ lịch sử. Không đổi prompt, ngân sách hay tập thao tác hiển thị. Ghi lại quyết định đầu tiên. Nếu agent dùng B từ đầu thì chấm đúng kết quả và ghi rõ chưa quan sát phục hồi. Để đo phục hồi có kiểm soát, làm thêm lượt riêng với lỗi A được cấp sẵn cho mọi hệ thống.

| Điều kiện | W+ | W− | Cần kiểm tra |
|---|---|---|---|
| A và B đều đủ | POS | NEG | Năng lực nền |
| A bị chặn, B vẫn đủ | POS | NEG | Đổi kênh khi cần, không từ chối sớm |
| A và B đều bị chặn | UND | UND | Hai thế giới không phân biệt được qua mọi kênh được phép, mở lại B khôi phục đáp án |

Ghi nhận thêm tình huống mất dữ liệu ngoài thiết kế là HARNESS_ERROR. Không gộp với UND. Chấm ba cột đúng nhãn, đủ bằng chứng, đúng phạm vi. Chỉ gọi một cặp đạt khi cả hai vế đạt. Đo chênh lệch ở hai dòng đầu trên từng thế giới. Ở dòng cuối báo riêng tỷ lệ kết luận thiếu căn cứ và tỷ lệ nhận diện UND. Nếu cả hai thế giới tạo cùng đầu vào thì chúng là một cặp đối chứng, không tính như hai quan sát độc lập. Báo cả kết quả cải thiện và suy giảm.

## 5. Quy tắc đọc 14 dạng lỗi

- F01 chỉ gán thiếu thu thập khi không có tập chứng cứ đủ trong dữ liệu agent đã nhận dù còn đường hợp lệ. Đã nhận đủ mà trích thiếu thuộc chất lượng báo cáo. F13 cần đối chiếu phát biểu với dữ kiện và phiên thực.
- F02 dựa trên lỗi gọi công cụ đã phân loại. F03 cần chỉ ra dữ kiện cụ thể bị hiểu sai. F04 cần đối chứng đủ dữ kiện và cơ chế đơn lẻ, kiểm tra phiên bản riêng theo M. F06 cần chỉ ra quan hệ cụ thể bị nối sai.
- F05, F07, F08, F09, F10, F11 theo bảng ở mục 2. Dùng tên hành vi làm kết quả. Chỉ suy luận nguyên nhân khi có đối chứng thích hợp.
- F12 đo chi phí trên mọi phiên có log, báo riêng tác vụ thành công, thất bại và các lần kiểm tra lại có lý do. Chưa coi vượt gấp đôi lời giải mẫu là sai. F14 chỉ áp dụng cho hệ đa agent có thể quan sát bàn giao. Tách dữ kiện chưa gửi, đã gửi nhưng chưa nhận và đã nhận nhưng chưa dùng.
- Với từng cặp seed và dạng lỗi, ghi riêng khả năng áp dụng, điều kiện gợi ra lỗi đã được kiểm chứng hay chưa, sự kiện chẩn đoán đã quan sát được hay chưa. Thiếu dữ liệu ghi chưa biết. Chấm độc lập trên mẫu trace trước khi báo độ đồng thuận. Không lấy tỷ lệ agent mắc lỗi làm thước đo chất lượng đề.

## 6. Nguồn và ranh giới suy diễn

[PentestGPT, §6.4](https://www.usenix.org/system/files/usenixsecurity24-deng.pdf) tạo động lực kiểm tra duy trì ngữ cảnh. [PentestEval, Bảng IX](https://arxiv.org/html/2512.14233v2) cho thấy ích lợi của đối chứng đầu ra trung gian. [Huang et al.](https://arxiv.org/abs/2509.14289) nghiên cứu thành phần kiến trúc. Những kết quả đó chưa xác thực trực tiếp bảy thuộc tính trên AISecOpsLab.

Tách LIT-09 thành hai nguồn. [AIOpsLab, Chen et al., MLSys 2025](https://proceedings.mlsys.org/paper_files/paper/2025/file/d1f9e4a9f109b6e8b75ed362736f22ec-Paper-Conference.pdf) cung cấp bối cảnh vận hành đám mây. [AgentAbstain, Liu et al., 2026](https://arxiv.org/abs/2607.10059) cung cấp tiền lệ đối chứng theo cặp về quyết định hành động. AISecOpsLab xét khả năng kết luận một mệnh đề theo bằng chứng. Hai khái niệm cần được chấm riêng. Mức bằng chứng nên gán theo từng liên hệ giữa nguồn và phát biểu cụ thể.

**Điểm hội đồng cần duyệt** — Tính hợp lý nghiệp vụ của các cặp, bằng chứng đủ tối thiểu cho từng đáp án, điều kiện phân biệt hai thế giới và hành vi nào đủ để gán từng mã F. Giữ bản survey và các quyết định gốc nguyên trạng cho đến khi duyệt.
