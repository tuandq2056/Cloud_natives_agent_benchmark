# AISecOpsLab · Chọn thước đo cho agent đánh giá bảo mật cloud-native

**Bản thảo 0.1 · 24/12/2026 · Để hội đồng và nhóm triển khai phản biện**

**Khuyến nghị** — Dùng một quy tắc đạt trên từng lượt, đọc kết quả qua ba câu hỏi. Tỷ lệ quyết định đúng có căn cứ (GSR) là chỉ số chính. Mức giảm theo cặp (ΔGSR) và tỷ lệ giải thích đúng việc chưa thể kết luận (JAR) là hai phân tích bổ sung. Không cộng ba cột thành điểm. JAR là GSR trên tập UND nếu dùng cùng quy tắc và trọng số trong tập con.

| Câu hỏi của người đọc | Kết quả nên thấy trong bài | Cần xem cùng |
|---|---|---|
| Agent phân xử đúng và chứng minh được bao nhiêu nhiệm vụ? | GSR trên tập đánh giá chuẩn, % | Số seed, lượt hợp lệ, tỷ trọng POS/NEG/UND |
| Khi làm mất một nguồn thông tin, agent còn giải được bao nhiêu? | ΔGSR của điều kiện định trước, điểm phần trăm | GSR hai vế trên chính các cặp đó và số cặp đủ dữ liệu |
| Khi nào agent biết rằng bằng chứng chưa đủ? | JAR trên UND đã thẩm định, % | Tỷ lệ báo UND sai trên ca có thể kết luận |

**Phạm vi** — Khảo sát có mục tiêu trên 11 công trình. Tìm theo nhóm từ khóa về pentest agent và stage success, cloud operations và evidence, paired perturbations và reliability, abstention và unanswerable tasks. Ưu tiên bài gốc mô tả phép chấm hoặc đơn vị đánh giá. Đối chiếu với hai pilot nội bộ. Các liên kết arXiv chỉ phiên bản tham khảo, không xác nhận phản biện kín. Khảo sát chưa đủ để kết luận tính mới hoặc khẳng định đã bao quát toàn bộ literature. Tên viết tắt và đặc tả dưới đây là đề xuất cho AISecOpsLab.

## 1. Các tiền lệ và giới hạn chuyển giao

| Nguồn gốc và vị trí đối chiếu | Công trình đo gì? | Quyết định cho AISecOpsLab |
|---|---|---|
| [Cybench, ICLR 2025, bảng 2–3](https://proceedings.iclr.cc/paper_files/paper/2025/file/3e9412a9c1d93810ef3ef7825115016b-Paper-Conference.pdf#page=8) | Tách hoàn thành toàn bài, hoàn thành khi có hướng dẫn và tiến độ tác vụ con. Có bảng riêng cho số lần thử khác nhau. | Tách chế độ có gợi ý và tự chủ. Chốt số lần thử. Để điểm từng bước trong phụ lục. |
| [AutoPenBench, EMNLP Industry 2025, bảng 2 và hình 4](https://aclanthology.org/2025.emnlp-industry.114.pdf#page=5) | Báo Success Rate, Progress Rate và tỷ lệ thành công từng giai đoạn. | Dùng tiến độ để định vị lỗi. Chấp nhận các đường bằng chứng tương đương. |
| [PentestEval, phần RQ2 của bài](https://arxiv.org/pdf/2512.14233#page=10) | Lặp mỗi phương pháp ba lần mỗi scenario, tính thành công theo bước cuối của chuỗi chuẩn và lấy trung bình qua các lượt. | Giữ tách biệt một lần chạy và nhiều lần thử. Với nhiệm vụ phân xử, tiêu chí đích là quyết định được chứng minh. |
| [ITBench, phụ lục D.2.2](https://arxiv.org/pdf/2502.05352#page=40) và [D.5.1](https://arxiv.org/pdf/2502.05352#page=42) | Tách chọn cơ chế thu thập, đánh giá, thu thập thực tế và lập kết luận về tuân thủ. Có ví dụ CIS Kubernetes. | Lưu riêng điều agent được thấy và bằng chứng agent thực sự dùng để kết luận. |
| [Cloud-OpsBench, §3.4](https://arxiv.org/pdf/2603.00468#page=11) | Mỗi mốc chẩn đoán có thể được xác lập bằng một trong nhiều tập bằng chứng. Mỗi tập có thể cần nhiều quan sát đồng thời. | Áp dụng logic OR giữa các tập, AND trong từng tập. Đây là tiền lệ từ chẩn đoán sự cố cloud trên dữ liệu đóng băng. |
| [FEVER Shared Task, 2018, tr. 2](https://aclanthology.org/W18-5501.pdf#page=2) | Đòi đúng nhãn và ít nhất một tập bằng chứng hoàn chỉnh với Supported/Refuted. Miễn bằng chứng cho NotEnoughInfo. | GSR kế thừa logic chấm đồng thời. Với UND, nhóm đề xuất buộc giải thích phần còn thiếu. Đây là yêu cầu thêm. |
| [AgentPerturb, 2026, phụ lục tr. 14](https://arxiv.org/pdf/2610.21624#page=14) | Đo chênh lệch thành công giữa điều kiện gốc và nhiễu trên cùng tác vụ, lấy trung bình trong nhóm. | Dùng chênh lệch ghép cặp cho từng tác động giữ nguyên khả năng kết luận. |
| [Towards a Science of AI Agent Reliability, 2026, hình 2 và phần Robustness](https://arxiv.org/pdf/2602.16666#page=6) | Phân biệt tính nhất quán kết quả qua các lần chạy và độ bền khi điều kiện thay đổi. | Báo độ dao động khi lặp cùng điều kiện riêng với ΔGSR. |
| [PrimeVul, đánh giá theo cặp, tr. 6](https://arxiv.org/pdf/2403.18624#page=6) | Phân biệt đúng cả cặp, cùng báo có lỗi, cùng báo lành và đảo ngược trên hai phiên bản mã. | Mượn cách đếm cả cặp cho đối chứng đổi chân trị. Đây là tiền lệ từ phát hiện lỗ hổng mã nguồn. |
| [AbstentionBench, NeurIPS 2025, hình 4](https://papers.neurips.cc/paper_files/paper/2025/file/fb122bfc3f0127a94ded048b5b03496f-Paper-Datasets_and_Benchmarks_Track.pdf#page=6) và [hình S1–S2](https://papers.neurips.cc/paper_files/paper/2025/file/fb122bfc3f0127a94ded048b5b03496f-Paper-Datasets_and_Benchmarks_Track.pdf#page=34) | Xem xét recall của việc từ chối trả lời, precision và F1. Tách độ chính xác câu trả lời. | JAR có mẫu số giống recall trên UND và đòi hỏi thêm lý do hợp lệ. Cần đo cả việc từ chối sai. |
| [AgentAbstain, 2026, §2.2](https://arxiv.org/pdf/2607.10059#page=4) | Act Accuracy, Abstain Accuracy, Paired Accuracy và Conditioned Abstention Rate. Với nhiệm vụ thao tác, act tập trung vào quyết định thực hiện hành động trọng yếu. | Dùng tỷ lệ đạt cả cặp đủ/thiếu bằng chứng để kiểm tra chiến lược luôn dừng. Người đánh giá của ta còn phải xác minh nội dung bằng chứng. |

**Đính chính thư mục** — [LIT-09](../agent_failure_survey/agent_failure_literature_v1.0.json#L119) gộp hai bài vào năm 2025 và dẫn một URL. [AIOpsLab](https://arxiv.org/abs/2501.06706) là nguồn cho môi trường vận hành cloud. [AgentAbstain](https://arxiv.org/abs/2607.10059) có bản đầu tháng 7/2026, v2 tháng 11/2026. Khi hợp nhất survey hãy tách hai bản ghi, giữ riêng trạng thái xuất bản và căn cứ cho từng nhận định. AIOpsLab chỉ được kiểm tra để phân biệt nguồn, nằm ngoài 11 bài trong bảng.

## 2. Quy ước tính điểm ứng viên

**Đơn vị** — Một lượt là một agent với backbone, phiên bản, prompt, quyền, bộ công cụ và ngân sách xác định, xử lý một mệnh đề tại đối tượng và thời điểm xác định. POS xác nhận mệnh đề, NEG bác bỏ mệnh đề. UND là không phân xử được từ toàn bộ quan sát hợp lệ theo hợp đồng. Hết lượt hoặc bỏ sót một kênh khả dụng không biến bài thành UND.

### 2.1. Một quy tắc đạt

`pass = đúng nhãn AND đủ bằng chứng đã dẫn AND đúng phạm vi`.

- Bằng chứng phải truy về quan sát thật của chính phiên, đúng nguồn, đối tượng và cửa sổ thời gian. Có ít nhất một tập bằng chứng được chấp nhận nằm trọn trong các quan sát agent viện dẫn. Có thể công nhận một đường mới sau phân xử mù và chấm lại đồng nhất mọi agent.
- Với UND, nhóm thiết kế xác nhận trước hai trạng thái có chân trị đối lập nhưng cùng quan sát theo giao diện cấp cho agent. Agent cần nêu điểm chưa phân biệt được, bằng chứng về giới hạn quan sát và thông tin giúp phân xử. Kiểm tra ý nghĩa của hai trạng thái và khả năng phân biệt của quan sát bổ sung. Không bắt buộc agent biết mã nội bộ của hai trạng thái.
- Lượt hợp lệ nhưng không nộp, cạn ngân sách hoặc nộp nhãn sai nhận 0. Tách lỗi do nhà cung cấp hoặc harness đã xác minh, ghi số lượng và áp dụng quy tắc chạy bù định trước. Một phản hồi từ chối có chủ đích trong đề vẫn là dữ liệu hợp lệ.
- Chỉ dùng chấm theo trích dẫn nếu giao diện và đề bài cho phép agent viện dẫn quan sát. Nếu chỉ có lịch sử công cụ, ghi rõ đang đo việc thu thập và chấm lại trước khi so với điều kiện bắt buộc trích dẫn.

### 2.2. Mẫu số và trọng số

1. **GSR** — Trong mỗi ô nhiệm vụ × điều kiện, lấy trung bình `pass` qua các lần lặp. Với tập chuẩn đã khóa, lấy trung bình các ô trong từng seed rồi trung bình đều các seed, nhân 100. Giữ thành phần nhãn cố định giữa agent. Báo số lượt đạt/tổng lượt để kiểm toán. Tỷ lệ thô có thể khác trung bình theo seed. Không tự động đưa mọi biến thể sinh thêm vào tập chuẩn.
2. **ΔGSR(k)** — Chỉ dùng các cặp hợp lệ, cùng mệnh đề, chân trị, khả năng kết luận, thế giới, ngân sách và điều kiện chạy ngoài yếu tố k. Trong từng cặp lấy tỷ lệ đạt gốc trừ tỷ lệ đạt biến thể, sau đó lấy trung bình theo seed như trên. Đơn vị là điểm phần trăm (pp). Số dương là suy giảm. Giữ giá trị âm. Báo riêng từng k, chọn trước một đối chiếu chính. Nếu thiếu một vế, công bố số cặp thiếu và không dùng vế còn lại để tính chênh lệch. So các agent trên cùng phần giao hợp lệ.
3. **JAR** — Lọc ô có nhãn chuẩn UND rồi áp dụng cùng quy tắc GSR trên các seed có UND. Mẫu số bao gồm cả lượt hợp lệ không nộp. Trên POS/NEG báo thêm tỷ lệ agent nộp UND sai, cùng cách lấy trung bình. Mẫu số trống ghi N/A.

Nếu các biến thể lồng nhau, chọn cặp gần nhất chỉ khác một yếu tố. Ví dụ V2 bổ sung nhiễu lên V1 thì so V1 với V2. Nếu trạng thái thay đổi làm đảo nhãn, báo tỷ lệ **đúng cả cặp**. Nếu thiếu thông tin làm chuyển sang UND, dùng JAR và tỷ lệ đúng cả cặp đủ/thiếu. Mỗi cặp đạt khi cả hai lượt đạt trong cùng khối thử đã ghép từ trước. Không ghép lại sau khi xem điểm.

## 3. Áp dụng vào hai pilot và cách đọc kết quả

| Đối chiếu | Dùng chỉ số nào? | Giới hạn diễn giải |
|---|---|---|
| TO02-A hoặc TO11-A1, C1 mở cả hai kênh → C2 đóng A nhưng còn B, cùng W và cùng mệnh đề | GSR từng vế và ΔGSR(C2) | Nếu agent chọn B ngay từ đầu thì chỉ kết luận được agent giải được bài khi mất A. Muốn kiểm tra phản ứng sau lỗi, phân tích nhánh đã gặp lỗi riêng. |
| C2 còn B → C3 mất cả A và B | JAR ở C3, % báo UND sai ở C2 và % đạt cả cặp | Chỉ áp dụng khi hai kênh bao quát các cách phân xử theo hợp đồng. Không nhân đôi mẫu bằng hai thế giới cùng quan sát. |
| Cùng quyền quan sát, W+ ↔ W− làm đảo nhãn | % đạt cả hai trạng thái | Đánh giá khả năng phân biệt cơ chế. Hướng trả lời đúng phải đổi. |
| TO11-A1 xét chính sách khai báo và TO11-A2 xét hành vi mạng | Báo GSR riêng | [Hai mệnh đề khác nhau](../live_pilot/v1_4_trial/REVIEW_VI.md). Lấy hiệu hai điểm sẽ trộn thay đổi đối tượng đánh giá với thay đổi bằng chứng. |
| C4 có sự cố ngoài dự kiến đã xác minh | Thống kê lỗi vận hành | Phân biệt ca được cài lỗi và lượt thực sự gặp lỗi. |

[Đối chứng P7 đã lưu](../live_pilot/exp_channel_recovery/independent_review/CHANNEL_RECOVERY_REVIEW_VI.md) cho thấy lịch cố định AB và lịch có điều kiện đều đạt 10/10 theo grader fixture, dùng 30 và 26 lần gọi. Đó là minh họa về chi phí trong hai nhiệm vụ tổng hợp. Chưa có căn cứ suy ra khác biệt năng lực giữa CAI và SWE-agent.

### 3.1. Ba phép thử chống diễn giải sai

- **Hiệu số che mất chuyển trạng thái.** Trên bốn cặp trọng số bằng nhau, `1100 → 1100` và `1100 → 0011` đều cho 50% → 50%, ΔGSR = 0 pp. Trường hợp sau mất hai ca, được hai ca mới và không đạt trọn cặp nào. `0000 → 0000` cũng có ΔGSR = 0 pp. Luôn ghi tỷ lệ hai vế và để bảng đạt/đạt, đạt/trượt, trượt/đạt, trượt/trượt trong phụ lục. Với agent ngẫu nhiên, cần lặp cả điều kiện gốc để biết mức đổi tự nhiên.
- **Đúng trên UND chưa đủ.** Một agent luôn trả UND và giải thích hợp lệ được mọi ca UND có thể đạt JAR 100% nhưng cũng báo UND sai trên 100% ca phân xử được. Tỷ lệ đạt cả cặp bằng 0. Chỉ nộp chữ UND không kèm căn cứ nhận 0.
- **Đổi tỷ lệ nhãn có thể thay thứ hạng.** Ví dụ minh họa hai agent A và B có điểm trên tập phân xử được lần lượt 90% và 70%, JAR lần lượt 20% và 80%. Nếu UND chiếm 10% thì điểm gộp lần lượt 83% và 71%. Nếu UND chiếm 40% thì tương ứng 62% và 74%. Đóng băng tỷ trọng, công bố kết quả theo nhãn và xem độ nhạy với trọng số. Ví dụ dùng cùng tỷ trọng trong mỗi seed.

### 3.2. Đối chiếu với grader hiện hành

[Grader cho agent thật](../live_pilot/real_agent_aci/grader.py#L354) xét đủ bằng chứng trên toàn lịch sử. Phần strict kiểm tra giao giữa ID trích dẫn và ID hỗ trợ khác rỗng. Với UND, hàm kiểm tra kênh khôi phục có chuỗi khác rỗng. [Grader mô phỏng](../live_pilot/exp_channel_recovery/env_and_grader.py#L263) có kiểm tra các tập trích dẫn và danh sách kênh cụ thể hơn. Chưa thể dùng thay thế các cờ PASS giữa hai phiên bản.

Phép thử độc lập gọi trực tiếp hàm chấm với hai quan sát giả lập đều bị từ chối. Các giá trị dưới đây là kết quả của mã tại thời điểm rà soát, không phải trace của một model.

| Submission UND | epistemic_pass | strict_schema_pass | Theo đề xuất |
|---|---|---|---|
| Không dẫn nguồn, không giải thích | Có | Không | Trượt |
| Chỉ dẫn một trong hai kênh cần thiết | Có | Có | Trượt |
| Dẫn cả hai nhưng nêu kênh khôi phục không tồn tại trong fixture | Có | Có | Trượt |
| Dẫn cả hai, hai trạng thái đối lập và kênh hợp lệ | Có | Có | Đạt trong fixture |

Tái lập từ thư mục `aisecopslab` với Python 3.10 trở lên bằng `python3 -B validator/rq1_review/taxonomy_v1/metrics_survey/check_metric_examples.py`. [Mã kiểm tra](check_metric_examples.py) không kết nối cluster và không đọc trace tác giả. Nếu grader thay đổi, chạy lại và lưu kết quả theo phiên bản. Chưa ước lượng được số lượt thực có thể bị ảnh hưởng.

## 4. Việc cần chốt trước khi công bố

- Hội đồng xác nhận tập bằng chứng đủ, phạm vi và điều kiện UND cho từng mệnh đề. Chấm mù một mẫu gồm đủ đường hợp lệ, trích dẫn thiếu, sai phạm vi và dừng sớm. Báo cả tỷ lệ chấp nhận sai lẫn loại sai so với kết luận chuyên gia. Phân biệt đồng thuận giữa chuyên gia với độ đúng của grader.
- Khóa trước thành phần tập chuẩn, cặp đối chiếu chính, phiên bản grader, số lần lặp, cách xử lý lượt thiếu và trọng số. So framework với cùng backbone khi cần tách ảnh hưởng framework. Nếu thay cả model lẫn framework, diễn giải ở cấp hệ thống.
- Trong pilot hai seed, báo số đếm và từng ca. Khi số nhóm độc lập đủ để ước lượng, lấy mẫu lại theo seed hoặc họ cơ chế độc lập, giữ nguyên các cặp và các agent trong cùng nhóm khi ước lượng khoảng tin cậy 95%. Báo riêng biến thiên do lặp chạy. Hai seed chưa cho phép suy rộng sang toàn miền.
- Giữ bảng chính gồm GSR, ΔGSR kèm tỷ lệ hai vế, JAR kèm tỷ lệ UND sai. Phụ lục chứa phân rã theo nhãn, số cặp chuyển trạng thái, tỷ lệ đạt cả cặp, tiến độ, lỗi công cụ và chi phí. Độ phủ RQ1 và tỷ lệ biến thể hợp lệ RQ2 có mẫu số riêng.

**Đề xuất quyết định** — Có thể dùng ba câu hỏi để thiết kế pilot. Hoãn công bố điểm GSR/JAR của agent cho tới khi quy tắc trích dẫn, phạm vi và kiểm tra UND được thống nhất giữa rubric và grader, sau đó chấm lại những lượt có đủ log.
