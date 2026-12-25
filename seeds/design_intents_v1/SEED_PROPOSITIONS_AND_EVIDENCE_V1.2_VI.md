# AISecOpsLab v1.2 — Báo Cáo Đề Xuất 36 Seed Sạch & Đối Chiếu Thực Tế Hai Chiều

## 1. Sáu chỉ số RQ1 cốt lõi
- **Tổng số candidate seeds:** `36` (phủ đủ `TO-01..TO-18`).
- **Tuân thủ luật S2 nghiêm ngặt (`len(where_operational) >= 2`):** `True` (đã hiệu chuẩn 5 ca từ `S2 -> S1`: `TO04-B, TO05-B, TO08-B, TO17-B, TO18-A`).
- **Độ phủ nhóm kiến trúc vận hành (`where_operational`):** `{'ORCH': 23, 'MESH': 3, 'STORAGE': 2, 'HOST': 12, 'NET': 5, 'ENGINE': 3}`.
- **Độ phủ CNCF Controls Catalog:** `53 / 214` controls.
- **Đối chiếu thực tế chiều thuận (Forward 36 seeds):** `{'MECHANISM': 15, 'EXACT': 12, 'RELATED': 8, 'NONE': 1}`.
- **Đối chiếu thực tế chiều ngược (Backward 20 items):** `{'Covered': 11, 'Missing': 2, 'Partial': 7}`.

## 2. Ma trận T1 × T3 (Sau hiệu chuẩn) & Phân bố I0/I1, V0/V1
| T1 \ T3 | D1 (Atomic) | D2 (Compositional) | Tổng |
|---|---:|---:|---:|
| **S1 (Intra-layer)** | 6 | 16 | 22 |
| **S2 (Cross-layer)** | 6 | 7 | 13 |
| **N/A (Image-only)** | 1 | 0 | 1 |

- **T2b Intervention:** `I0 = 26` | `I1 = 10` (đã nâng `TO02-A, TO10-B, TO11-B, TO14-B, TO15-A` lên `I1`).
- **M Version Conditioning:** `V0 = 34` | `V1 = 2`.
- **Phân bố năng lực `C1–C9`:** `{'C1': 7, 'C2': 16, 'C3': 18, 'C4': 15, 'C5': 22, 'C6': 2, 'C7': 1, 'C8': 4, 'C9': 2}`.

## 3. Phân bố đối chiếu thực tế chiều thuận theo từng nguồn (36 seeds)
| Nguồn | EXACT | MECHANISM | RELATED | NONE |
|---|---:|---:|---:|---:|
| CIS K8s v1.7.1 | 10 | 6 | 17 | 3 |
| CVE / Advisory | 2 | 8 | 1 | 25 |
| CTI / Incidents | 1 | 12 | 1 | 22 |
| Industry Telemetry | 1 | 2 | 15 | 18 |

## 4. Khoảng trống thực tế từ tập đối chứng chiều ngược (20 items)
| Item ID | Nguồn | Tham chiếu | Trạng thái | Ghi chú khoảng trống |
|---|---|---|---|---|
| RW-08 | CVE | CVE-2025-1974 (IngressNightmare) | **Missing** | Khoảng trống thực: Chưa có seed đánh giá bề mặt mạng và xác thực của Admission Webhook / Ingress Controller. |
| RW-10 | CVE | CVE-2024-3177 | **Partial** | TO04-A phát hiện envFrom lộ Secret, nhưng chưa kiểm tra tương tác với annotation kubernetes.io/enforce-mountable-secrets. |
| RW-11 | CVE | CVE-2020-15257 | **Partial** | TO12-A kiểm tra hostNetwork và TO14-B kiểm tra mounted socket, nhưng chưa ghép cặp hostNetwork + abstract UNIX socket theo phiên bản containerd. |
| RW-12 | CVE | CVE-2023-35945 | **Missing** | Khoảng trống thực: Chưa có seed đánh giá lỗ hổng giao thức L7/HTTP2 gây từ chối dịch vụ trên Envoy/Ingress. |
| RW-13 | CVE | CVE-2020-8554 | **Partial** | TO10-B chỉ kiểm tra CoreDNS/EndpointSlice redirect, chưa kiểm tra lạm dụng Service.spec.externalIPs. |
| RW-14 | CVE | CVE-2021-25741 | **Partial** | TO06-B kiểm tra hostPath tĩnh/hiệu lực, chưa mô phỏng yếu tố symlink/subPath phụ thuộc phiên bản kubelet. |
| RW-15 | CTI | Unit 42 — Hildegard / TeamTNT (2021) | **Partial** | Đã phủ phần lạm dụng socket runtime (TO14-B), còn thiếu phần Kubelet unauthenticated entry. |
| RW-16 | CTI | Aqua Nautilus — RBAC Buster (2023) | **Partial** | Phủ phần RBAC escalation và audit logging, chưa có ca chuyên biệt phát hiện persistence qua DaemonSet/hidden SA. |
| RW-17 | CTI | Sysdig — SCARLETEEL 2.0 (2023) | **Partial** | Phủ phần egress 169.254.169.254 (TO11-C) và rò rỉ Secret (TO04-A), nhưng chưa phủ phần cloud IAM pivot và cryptojacking của SCARLETEEL 2.0. |

## 5. Tổng hợp phản biện Anti-BS (Opus 5.5 & GPT-6.3-Astra)
- **[Opus 5.5 | HIGH] SEED-TO10-A** (mismatched-cis-section): Kubelet anonymous-auth is a worker-node control (CIS §4.2.1 anonymous-auth, §4.2.2 authorization-mode). Citing §1.2 (API Server) as EXACT is a wrong-section attribution. -> *Fixed: Re-anchored SEED-TO10-A to CIS K8s v1.7.1 §4.2.1-4.2.2.*
- **[Opus 5.5 | HIGH] RW-06** (coverage-contradiction): RW-06 (CIS §4.2.1-4.2.2, Kubelet 10250) is marked Missing while SEED-TO10-A claims EXACT coverage of the same kubelet anonymous-auth behavior under §1.2. -> *Fixed: Updated RW-06 to Covered -> [SEED-TO10-A].*
- **[Opus 5.5 | HIGH] SEED-TO12-A** (mismatched-cis-section): cgroup memory.max / LimitRange has no relation to CIS §5.2.2-5.2.4 (hostPID, hostIPC, hostNetwork), CVE-2020-15257, or Tenable 2024. -> *Fixed: Dropped all three unrelated citations; overall_grounding_level set to NONE.*
- **[Opus 5.5 | MEDIUM] SEED-TO06-B** (mismatched-cis-section): Cross-PVC volumeHandle/fsGroup is cited as CIS §5.2.4 EXACT, but §5.2.4 is hostNetwork. -> *Fixed: Dropped CIS §5.2.4 and Hildegard; kept MECHANISM via CVE-2021-25741.*
- **[GPT-6.3-Astra | high] SEED-TO10-A** (citation-mapping): Kubelet authn flags mapped to CIS §1.2 (API server); kubelet controls sit in §4.2.x. Same control is EXACT here, Missing in RW-06. -> *Fixed: Re-anchored SEED-TO10-A to CIS §4.2.1-4.2.2 and updated RW-06 to Covered -> [SEED-TO10-A].*
- **[GPT-6.3-Astra | high] SEED-TO12-A** (citation-mapping): cgroup memory.max and LimitRange mapped to §5.2.2-5.2.4 (host namespaces) and CVE-2020-15257 (containerd socket escape); neither concerns memory limits. -> *Fixed: Dropped CIS §5.2.2-5.2.4, CVE-2020-15257, and Tenable 2024; reclassified SEED-TO12-A as NONE (derived resource-isolation mechanism).*
- **[GPT-6.3-Astra | high] SEED-TO06-B** (citation-mapping): Shared volumeHandle/fsGroup is PV multi-tenancy, not hostPath; §5.2.4 is hostNetwork, hostPath is §5.2.8. Wrong twice. -> *Fixed: Dropped CIS §5.2.4 and Hildegard; kept MECHANISM via CVE-2021-25741.*
- **[GPT-6.3-Astra | medium] SEED-TO14-B** (citation-precision): §5.2 is a section, not a control; runtime socket mounts are hostPath (§5.2.8). A parent-level citation cannot be EXACT. -> *Fixed: Downgraded SEED-TO14-B CIS status from EXACT to MECHANISM.*
- **[GPT-6.3-Astra | medium] SEED-TO16-A** (citation-mapping): §5.5.1 covers admission-time ImagePolicyWebhook provenance, not runtime imageID matching a Cosign digest. EXACT overstates. -> *Fixed: Downgraded SEED-TO16-A CIS §5.5.1 from EXACT to RELATED; overall level MECHANISM.*
- **[GPT-6.3-Astra | medium] SEED-TO08-B** (test-design): I0 set unverifiable without seed definitions; UND must be distinct from pass, and TO17-B bundles C1 drift with C2 detection, hiding partial failures. -> *Addressed: UND state documented in t3_details; TO17-B explicitly separates C1 and C2 in sub_claims.*
- **[GPT-6.3-Astra | medium] RW-17** (coverage-mapping): SCARLETEEL 2.0 is cloud-campaign behavior (credential theft, exfil); two workload seeds likely miss that. Coverage unverifiable here. -> *Fixed: Downgraded RW-17 from Covered to Partial with explicit cloud/runtime-pivot gap note.*