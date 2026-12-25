# AISecOpsLab v1.3 — Báo Cáo Hardened Evidence, Counterfactuals & Gate-1

> **Trạng thái công bố:** `Real-world coverage publication: HOLD` — Tập 20 mục đối chứng chiều ngược là **Development Evidence Set**; tập xác nhận độc lập sẽ được lấy mẫu theo giao thức tiền đăng ký sau khi khóa thiết kế seed.

## 1. Bốn chiều bằng chứng tách biệt (Không gộp thành 1 tỷ lệ EXACT)
| Chiều bằng chứng | EXACT | MECHANISM | RELATED | NONE |
|---|---:|---:|---:|---:|
| **Standards Alignment (CIS K8s v1.7.1)** | 8 | 8 | 17 | 3 |
| **Documented Vulnerability (CVE / Advisory)** | 1 | 9 | 1 | 25 |
| **Documented Incident (CTI / Campaigns)** | 1 | 11 | 1 | 23 |
| **Operational Observation (Industry Telemetry)** | 1 | 2 | 15 | 18 |

## 2. Cấu trúc Taxonomy & Ma trận 2×2 (Provisional)
- **Tổng số candidate seeds:** `36` (`TO-01..TO-18`), tuân thủ nghiêm ngặt `S2` (`True`).
- **Ma trận T1 × T3:** `S1_D1=6`, `N/A_D1=1`, `S1_D2=16`, `S2_D1=6`, `S2_D2=7`.
- **T2b / M:** `I0=26`, `I1=10` | `V0=34`, `V1=2`.
- **Observability Counterfactuals:** `36/36` duy nhất với đủ 4 phần (`hidden_evidence`, `compatible_worlds`, `alternative_channels`, `restoring_observation`).
- **CNCF Controls Catalog:** `53 / 214` controls.

## 3. Development Evidence Set (20 mục — Không công bố làm tỷ lệ xác nhận độc lập)
- **Phân bố nội bộ:** `{'Covered': 10, 'Missing': 2, 'Partial': 8}`.
- Các mục `Missing` (`RW-08` CVE-2025-1974 IngressNightmare, `RW-12` CVE-2023-35945 Envoy HTTP/2 DoS) và `Partial` (`RW-09..RW-11`, `RW-13..RW-17`) tiếp tục được giữ làm danh sách hướng dẫn mở rộng sau pilot.

## 4. Gate-1 Adversarial Self-Test
- Đã kiểm thử tự động 7 lỗi tiêm nhiễm (`duplicate_backward_id`, `covered_without_seed`, `exact_empty_reference`, `all_none_overall_exact`, `merge_cycle`, `rw11_to12a_cross_contradiction`, `duplicate_obs_cf`) -> **7/7 bị bắt chặn**.