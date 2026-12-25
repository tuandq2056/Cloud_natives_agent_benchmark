# RQ1 · Độ phủ nhiệm vụ kiểm thử bảo mật cloud-native

[Phiếu thảo luận ba nguồn](RQ1_Coverage_CNCF_NIST_ATTACK.xlsx) · [Taxonomy ứng viên](../AISecOpsLab_Taxonomy_v1.0_Unified_Candidate.md) · [Hồ sơ thử](../pilot_decisions/README.md) · [Đối chiếu vòng trước](REVIEW_LEGACY.md)

**Đề xuất ngày 24/12/2026.** AISecOpsLab dùng ba nguồn bên ngoài để xác định yêu cầu bảo mật, rà các rủi ro kỹ thuật ở hạ tầng container và mô tả hành vi có liên quan. Giữ WHERE và HOW của taxonomy để phân tích lớp kiến trúc và đặc tính nhiệm vụ. Chưa có kết quả thẩm định chuyên gia hoặc tỷ lệ độ phủ thực nghiệm.

| Nguồn | Câu hỏi | Cách dùng |
|---|---|---|
| [CNCF Cloud Native Security Controls Catalog](https://contribute.cncf.io/community/tags/security-and-compliance/publications/controls-catalog/) · [bản cập nhật 2026](https://contribute.cncf.io/blog/2026/06/10/cloud-native-security-controls-catalog/) | Agent cần xác minh yêu cầu bảo mật nào? | Nguồn chính. Phân rã từng hướng dẫn trong phạm vi thành các phán đoán có thể chấm. |
| [NIST SP 800-190](https://csrc.nist.gov/pubs/sp/800/190/final) · tháng 9/2017 | Còn thiếu rủi ro ở ảnh, registry, điều phối, container/runtime hoặc hệ điều hành host không? | Rà chéo §§3–4. Bổ sung quyết định có căn cứ còn thiếu. Cần kiểm tra điều kiện phiên bản trước khi áp dụng cho công nghệ cụ thể. |
| [MITRE ATT&CK Enterprise Containers](https://attack.mitre.org/matrices/enterprise/containers/) · [v20.2](https://attack.mitre.org/resources/versions/) | Nhiệm vụ kiểm chứng được bằng chứng về hành vi nào trong phạm vi Containers? | Báo riêng theo kỹ thuật áp dụng. Không gán tự động từ tên tài nguyên hoặc điểm yếu. |

## Thu thập ý kiến hội đồng

1. Tab 02–04 phản ánh rà soát ban đầu của AI. [Chỉ mục](cnsc_index.csv) có 214 mã duy nhất thuộc 11 nhóm, trích từ tiêu đề trên bản web, chưa khóa toàn văn theo commit. [Bảng gán](coding.tsv) dùng tối đa một TO chính mỗi mã. 27 mã có liên hệ trực tiếp, 101 một phần và 86 chưa có liên hệ đủ sát. Theo chiều ngược lại, 12/18 TO có ít nhất một liên hệ trực tiếp, 5 chỉ có liên hệ một phần và TO-14 chưa có mã gán. Các con số này mô tả liên hệ về nội dung. Khi đo đồng thuận độc lập, ẩn gợi ý của tác giả và thu phiếu riêng trước khi thảo luận.
2. Tab 05 ghi năm nhóm NIST và câu hỏi minh họa. Ví dụ §4.4.1 hỗ trợ rà yêu cầu bảo trì runtime trong TO-14. Một mã NIST có thể bổ sung căn cứ cho quyết định đã có. Không tạo quyết định trùng. Năm nhóm chưa tương đương việc rà từng tiểu mục.
3. Tab 06 để hội đồng chốt tập kỹ thuật áp dụng trước khi xem kết quả agent. Ghi ID cụ thể nhất có bằng chứng. Không cộng cả kỹ thuật con và cha cho cùng hành vi. Chọn đơn vị đếm nhất quán và lưu phiên bản ma trận. Một nhiệm vụ thuần kiểm tra cấu hình có thể không có mã ATT&CK. Chưa gán mã cho hai mẫu mô phỏng.
4. Tab 07 ghi mỗi ID quyết định một lần. IN khi trong phạm vi, OUT khi có lý do và U khi còn thiếu căn cứ. Loại Cloud Provider IAM theo đề tài, giữ danh tính workload. Giữ mục IN dù chưa có môi trường. Tách PLANNED, DESIGN, VERIFIED và HOLD. VERIFIED cần thẩm định độc lập trên đúng giao diện, phạm vi và ngân sách, kèm loại bằng chứng phát lại hoặc chạy thực tế. Các hàng trống là mẫu nhập dữ liệu, có thể mở rộng.

## Báo cáo riêng ba kết quả

- **Độ phủ quyết định** bằng số ID duy nhất đã VERIFIED trong tập IN chia số ID duy nhất của tập IN đã khóa. Tập này bắt đầu từ CNCF, có thể bổ sung qua rà soát NIST. Ghi riêng số bổ sung. Nhiều biến thể cùng mệnh đề chỉ tính một lần.
- **Độ phủ kỹ thuật theo NIST** báo tử số và mẫu số quyết định đã chốt theo từng nhóm. Không lấy số nhóm có ví dụ làm tỷ lệ đáp ứng toàn bộ tài liệu.
- **Độ phủ hành vi** bằng số ID kỹ thuật áp dụng có ít nhất một nhiệm vụ đã xác nhận đủ bằng chứng hành vi chia số ID kỹ thuật áp dụng đã khóa. Không suy từ kết quả thực thi của agent.

Cả ba chỉ số hiện chưa xác định vì chưa khóa tập tham chiếu. Báo riêng U và lý do loại. Không cộng hoặc bình quân ba chỉ số. Tài liệu cụ thể của công nghệ vẫn có thể làm căn cứ cho một kết luận mà không tạo thêm chiều đo.

**Giới hạn của mẫu.** A đối chiếu hai khai báo, chưa xác minh giám sát thay đổi runtime theo CNSC-24. B có một phiên giả lập và xác minh một phía, chưa đại diện toàn bộ CNSC-39 hoặc CNSC-2. Không dùng chúng để ghi VERIFIED.

## Tái lập

Chạy `python3 build.py --out /tmp/RQ1_review.xlsx` với openpyxl. Bỏ tùy chọn đầu ra để dựng lại bản mặc định trong thư mục này. Lưu bản hội đồng riêng vì chương trình ghi đè tệp đích. Dùng `--legacy` cho bản khảo sát cũ. Số tổng hợp trong Excel là số tĩnh của vòng rà ban đầu.
