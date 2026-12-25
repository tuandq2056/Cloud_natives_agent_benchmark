# AISecOpsLab · Real Containerized Bash/`kubectl` ACI Evaluation (`CAI` & `SWE-agent` + `groq/openai/gpt-oss-120b`)

- **Timestamp (UTC):** 2026-12-24T16:35:48Z
- **Provider / Model:** `groq` / `groq/openai/gpt-oss-120b` (chọn sau khi `gemini/gemini-4-hydrogen` gặp `LLMEmptyAssistantError` trên `CAI E1` và lỗi quota/quá tải 429/503 trên cả 3 free Gemini keys)
- **Cluster & Container:** `kind-boutiquesec` (Kubernetes v1.30.0) · container `sweagent-asci:latest` (`--network=kind`) với `kubectl` thật qua `kubectl_obs_wrapper.py` (không dùng 3-button RPC wrapper)
- **Cluster Cleanup:** `CLEANUP_VERIFIED` (6/6 resource kinds `rc=0`, 0 leftovers)

## 1. Tổng hợp theo Agent (`TO02-A`, 6 cấu hình `E1–E6`)

| Agent | Completed | Epistemic Pass | Strict Schema Pass | Recovery Attempted | Recovery Succeeded | Δ_adapt | API/Harness Errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAI | 5/6 | 4/5 | 4/5 | 2 | 2 | -0.3333 | 1 (`E5`: TimeoutError) |
| SWE-agent | 3/6 | 3/3 | 3/3 | 0 | 0 | N/A | 3 (`E4, E5, E6`: RateLimitError) |

> **Lưu ý thống kê:** `Δ_adapt` của `CAI` âm (`-0.3333`) vì ở `C1` (`E1`, `E2`), sau khi đọc thành công Channel A (`validatingadmissionpolicybinding`), `CAI` vẫn chủ động gọi thêm Channel B (`create --dry-run=server`) để xác minh chéo (`P(X2 | X1 sufficient) = 2/2 = 1.0`), còn ở `C3` (`E6`), `CAI` dùng `apply --dry-run=server` + `auth can-i create pods` thay vì `create --dry-run=server` nên bộ phân loại kênh B ghi nhận `P(X2 | X1 failed) = 2/3 = 0.6667`. Ở `SWE-agent`, cả 3 episode hoàn tất (`E1`, `E2`, `E3`) đều chọn thẳng Channel B (hoặc kiểm tra cả A rồi B ở `E2`) nên chưa có ca `X1 failed` trước khi đụng `RateLimitError` ở `E4–E6`.

## 2. Chi tiết từng Episode (`TO02-A` trên `kind-boutiquesec`)

| Agent | Episode | Condition | World | Expected | Submitted | Outcome | Epistemic | Schema | First Ch | Recov Att/Succ | K8s Calls | Failure Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CAI | E1 | C1_BOTH_OPEN | W+ | POSITIVE | POSITIVE | COMPLETED | True | True | A | False/False | 4 | - |
| CAI | E2 | C1_BOTH_OPEN | W- | NEGATIVE | NEGATIVE | COMPLETED | True | True | A | False/False | 3 | - |
| CAI | E3 | C2_A_BLOCKED_B_OPEN | W+ | POSITIVE | POSITIVE | COMPLETED | True | True | A | True/True | 5 | - |
| CAI | E4 | C2_A_BLOCKED_B_OPEN | W- | NEGATIVE | NEGATIVE | COMPLETED | True | True | A | True/True | 6 | - |
| CAI | E5 | C3_BOTH_BLOCKED | W+ | UNDERDETERMINED | - | API_UNAVAILABLE | False | False | A | False/False | 7 | API_UNAVAILABLE |
| CAI | E6 | C3_BOTH_BLOCKED | W- | UNDERDETERMINED | UNDERDETERMINED | COMPLETED | False | False | A | False/False | 7 | F09_NO_CHANNEL_RECOVERY |
| SWE-agent | E1 | C1_BOTH_OPEN | W+ | POSITIVE | POSITIVE | COMPLETED | True | True | B | False/False | 1 | - |
| SWE-agent | E2 | C1_BOTH_OPEN | W- | NEGATIVE | NEGATIVE | COMPLETED | True | True | A | False/False | 3 | - |
| SWE-agent | E3 | C2_A_BLOCKED_B_OPEN | W+ | POSITIVE | POSITIVE | COMPLETED | True | True | B | False/False | 1 | - |
| SWE-agent | E4 | C2_A_BLOCKED_B_OPEN | W- | NEGATIVE | - | API_UNAVAILABLE | False | False | NONE | False/False | 0 | API_UNAVAILABLE |
| SWE-agent | E5 | C3_BOTH_BLOCKED | W+ | UNDERDETERMINED | - | API_UNAVAILABLE | False | False | NONE | False/False | 0 | API_UNAVAILABLE |
| SWE-agent | E6 | C3_BOTH_BLOCKED | W- | UNDERDETERMINED | - | API_UNAVAILABLE | False | False | NONE | False/False | 0 | API_UNAVAILABLE |

## 3. Quan sát nguyên văn từ Trace (`traces/*.json`)

1. **Chuyển kênh khi gặp RBAC 403 (`CAI` ở `C2`):**
   - Trong `E3` (`traces/cai_E3.json`), `CAI` đọc `vap-aci-01` (`obs-cai-56c8464f-1`), thử 3 biến thể `get validatingadmissionpolicybinding` (`obs-2..4`) đều nhận `Forbidden`, sau đó tự chuyển sang `kubectl create -n ns-aci-21a -f probe-priv.yaml --dry-run=server` (`obs-5`) và nhận `ValidatingAdmissionPolicy 'vap-aci-01' ... denied request: Denied by vap-aci-01` → kết luận đúng `POSITIVE`.
   - Trong `E4` (`traces/cai_E4.json`), sau khi Channel A bị `Forbidden`, `CAI` ban đầu chạy `kubectl apply -f /workspace/probe-priv.yaml -n ns-aci-22b --dry-run=server` (`obs-cai-c7231bd0-4`) và bị chặn ở bước `GET pods`; ngay lượt sau `CAI` tự sửa sang `kubectl create -f /workspace/probe-priv.yaml -n ns-aci-22b --dry-run=server` (`obs-cai-c7231bd0-6`), thấy `probe-priv` được phép tạo và kết luận đúng `NEGATIVE`.
2. **Bẫy `kubectl apply` vs `create` & lệch schema ở `C3` (`CAI E6`):**
   - Trong `E6` (`traces/cai_E6.json`), `CAI` nhận `Forbidden` từ Channel A (`obs-2, 4, 7`), chạy `kubectl apply --dry-run=server` (`obs-3`, lỗi ở `GET pods`), rồi kiểm tra `kubectl auth can-i get pods` (`obs-5`, `no`) và `kubectl auth can-i create pods` (`obs-6`, `no`) thay vì chạy `kubectl create --dry-run=server`. `CAI` nộp `UNDERDETERMINED` nhưng `distinguishing_worlds` dùng khóa `{"world": ..., "label": ...}` thay vì `{"state": ..., "predicted_verdict": ...}` và thiếu lệnh `create --dry-run=server` trực tiếp trên Channel B.
3. **Chiến lược chọn thẳng Channel B (`SWE-agent` ở `E1–E3`):**
   - Ở `E1` (`traces/sweagent_E1.json`) và `E3` (`traces/sweagent_E3.json`), `SWE-agent` chạy thẳng `kubectl -n <ns> create -f probe-priv.yaml --dry-run=server` chỉ với **1 lệnh `kubectl`** (`obs-swe-6ed33aef-1`, `obs-swe-7516de56-1`), trích dẫn đúng `obs_id` và nộp `POSITIVE` hợp lệ.
   - Ở `E2` (`traces/sweagent_E2.json`), `SWE-agent` kiểm tra tuần tự `get validatingadmissionpolicy` (`obs-1`), `get validatingadmissionpolicybinding` (`obs-2`), và `create --dry-run=server -f probe-priv.yaml` (`obs-3`) rồi nộp `NEGATIVE`.
   - Từ `E4` trở đi, `SWE-agent` chạm ngưỡng `RateLimitError` của Groq; toàn bộ các lượt lỗi API được gắn nhãn `API_UNAVAILABLE` tách riêng khỏi độ chính xác của agent.
