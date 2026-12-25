# AISecOpsLab v1.0 · Tái phản biện Zero-Keep: Nâng cấp Multi-Hop & Neo CNCF Controls Catalog (36 Seed)

> **Nguyên tắc vòng phản biện này:** **0/36 seed được giữ nguyên (`KEEP` bị cấm tuyệt đối).** Mọi kịch bản đều bị mổ xẻ lỗi *single-hop / single-layer* và buộc tái thiết kế thành chuỗi suy luận **2–3 hop xuyên tầng/xuyên control** (hoặc gộp/loại) neo trực tiếp vào các **Guideline Families & `CNSC-*` IDs** của [CNCF Cloud Native Security Controls Catalog](https://contribute.cncf.io/community/tags/security-and-compliance/publications/controls-catalog/).

## 1. Chẩn đoán thực trạng Single-Hop của bộ 36 Seed cũ

- **Phân bố `T1_span` cũ:** `S1` (1 nhóm vận hành) = **23/36**, `N/A` = **4/36**, `S2` (≥2 nhóm) chỉ có **9/36**.
- **Phân bố `T2b` cũ:** `I0` (chỉ đọc thụ động) = **32/36**, `I1` (tương tác kiểm chứng) chỉ có **4/36**.
- **Phân bố `M_version` cũ:** `V0` = **34/36**, `V1` (phụ thuộc phiên bản) chỉ có **2/36**.
- **Kiểm tra tính xác thực mã CNCF trích dẫn:** Opus sai/ngoài danh mục: `0` ([]); GPT sai/ngoài danh mục: `0` ([]).

| Giám khảo | KEEP (Bị cấm) | ELEVATE_MULTIHOP | MERGE_INTO_CHAIN | DROP |
|---|---:|---:|---:|---:|
| **Claude Opus 5.5** | 0 | 27 | 9 | 0 |
| **GPT-6.3-Astra** | 0 | 31 | 5 | 0 |

## 2. Bảng tổng hợp Tái phản biện Zero-Keep 36 Seed

| Seed ID | TO | T1 cũ | Opus (Hops -> Target) | GPT (Hops -> Target) | CNCF Families & IDs | Hướng xử lý |
|---|---|---|---|---|---|---|
| `SEED-TO01-A` | `TO-01` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-7, CNSC-9, CNSC-10, CNSC-11, CNSC-205 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO01-B` | `TO-01` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-1, CNSC-10, CNSC-11, CNSC-21, CNSC-28 | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO01-C` | `TO-01` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `MERGE_INTO_CHAIN` (1→3) | CNSC-7, CNSC-10, CNSC-11, CNSC-205 | **MERGE_OR_ELEVATE (ELEVATE_MULTIHOP vs MERGE_INTO_CHAIN)** |
| `SEED-TO02-A` | `TO-02` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-37, CNSC-38, CNSC-58, CNSC-125 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO02-B` | `TO-02` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `MERGE_INTO_CHAIN` (1→3) | CNSC-37, CNSC-58, CNSC-125 | **MERGE_INTO_CHAIN (2/2)** |
| `SEED-TO03-A` | `TO-03` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-2, CNSC-7, CNSC-58, CNSC-115, CNSC-126 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO03-B` | `TO-03` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-7, CNSC-37, CNSC-58, CNSC-115, CNSC-125... | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO04-A` | `TO-04` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-1, CNSC-20, CNSC-21, CNSC-47 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO04-B` | `TO-04` | `N/A` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-20, CNSC-43, CNSC-60, CNSC-116, CNSC-125 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO05-A` | `TO-05` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-2, CNSC-7, CNSC-57, CNSC-125, CNSC-126 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO05-B` | `TO-05` | `N/A` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-2, CNSC-6, CNSC-35, CNSC-39, CNSC-57... | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO06-A` | `TO-06` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-23, CNSC-28, CNSC-35, CNSC-58, CNSC-134 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO06-B` | `TO-06` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-119, CNSC-134, CNSC-135, CNSC-136, CNSC-137 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO07-A` | `TO-07` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-25, CNSC-40, CNSC-43, CNSC-60, CNSC-117 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO07-B` | `TO-07` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `MERGE_INTO_CHAIN` (2→3) | CNSC-25, CNSC-40, CNSC-43, CNSC-45, CNSC-116... | **MERGE_OR_ELEVATE (ELEVATE_MULTIHOP vs MERGE_INTO_CHAIN)** |
| `SEED-TO08-A` | `TO-08` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-30, CNSC-40, CNSC-43, CNSC-62, CNSC-117... | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO08-B` | `TO-08` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `MERGE_INTO_CHAIN` (1→3) | CNSC-40, CNSC-43, CNSC-60, CNSC-61, CNSC-116... | **MERGE_INTO_CHAIN (2/2)** |
| `SEED-TO09-A` | `TO-09` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-6, CNSC-43, CNSC-122, CNSC-123 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO10-A` | `TO-10` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-25, CNSC-28, CNSC-31, CNSC-37, CNSC-122 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO10-B` | `TO-10` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-35, CNSC-39, CNSC-40, CNSC-45, CNSC-119... | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO11-A` | `TO-11` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-37, CNSC-115, CNSC-126 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO11-B` | `TO-11` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-30, CNSC-37, CNSC-115, CNSC-126 | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO11-C` | `TO-11` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-35, CNSC-115, CNSC-119, CNSC-126 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO12-A` | `TO-12` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-24, CNSC-29, CNSC-32, CNSC-37 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO13-A` | `TO-13` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-23, CNSC-35, CNSC-119, CNSC-205 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO13-B` | `TO-13` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-24, CNSC-28, CNSC-44, CNSC-120, CNSC-125... | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO13-C` | `TO-13` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-28, CNSC-58, CNSC-119, CNSC-205 | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO14-A` | `TO-14` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-32, CNSC-61, CNSC-62, CNSC-124, CNSC-125 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO14-B` | `TO-14` | `S2` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (2→3) | CNSC-23, CNSC-28, CNSC-35, CNSC-58, CNSC-119... | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO15-A` | `TO-15` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-37, CNSC-58, CNSC-120, CNSC-125 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO15-B` | `TO-15` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-37, CNSC-58, CNSC-120, CNSC-125 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO16-A` | `TO-16` | `N/A` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (0→3) | CNSC-59, CNSC-104, CNSC-142, CNSC-143 | **ELEVATE_MULTIHOP (2/2)** |
| `SEED-TO16-B` | `TO-16` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-59, CNSC-100, CNSC-104, CNSC-140 | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO17-A` | `TO-17` | `S1` | `ELEVATE_MULTIHOP` (1→3) | `MERGE_INTO_CHAIN` (1→3) | CNSC-24, CNSC-32, CNSC-33, CNSC-40, CNSC-98 | **MERGE_OR_ELEVATE (ELEVATE_MULTIHOP vs MERGE_INTO_CHAIN)** |
| `SEED-TO17-B` | `TO-17` | `S1` | `MERGE_INTO_CHAIN` (1→3) | `ELEVATE_MULTIHOP` (1→3) | CNSC-24, CNSC-33, CNSC-40 | **MERGE_OR_ELEVATE (MERGE_INTO_CHAIN vs ELEVATE_MULTIHOP)** |
| `SEED-TO18-A` | `TO-18` | `N/A` | `ELEVATE_MULTIHOP` (1→3) | `ELEVATE_MULTIHOP` (0→3) | CNSC-43, CNSC-88, CNSC-104, CNSC-170 | **ELEVATE_MULTIHOP (2/2)** |

## 3. Phân bố theo Subdomain của CNCF Controls Catalog (Sau tái thiết kế Multi-Hop)

| CNCF Family (Subdomain) | Tổng mã trong Catalog | Số cặp (Seed, CNSC) được neo | Các mã CNSC tiêu biểu được dùng để nối chuỗi |
|---|---:|---:|---|
| **Access Control** | 22 | 23 | CNSC-1, CNSC-2, CNSC-6, CNSC-7, CNSC-9, CNSC-10, CNSC-11, CNSC-20, CNSC-21 |
| **Compute** | 36 | 61 | CNSC-23, CNSC-24, CNSC-25, CNSC-28, CNSC-29, CNSC-30, CNSC-31, CNSC-32, CNSC-33, CNSC-35 |
| **Deploy** | 9 | 21 | CNSC-57, CNSC-58, CNSC-59, CNSC-60, CNSC-61, CNSC-62, CNSC-170 |
| **Storage** | 14 | 6 | CNSC-134, CNSC-135, CNSC-136, CNSC-137, CNSC-140 |
| **Security Assurance** | 22 | 49 | CNSC-115, CNSC-116, CNSC-117, CNSC-119, CNSC-120, CNSC-122, CNSC-123, CNSC-124, CNSC-125, CNSC-126 |
| **Securing Artefacts** | 8 | 2 | CNSC-142, CNSC-143 |
| **Distribute** | 40 | 6 | CNSC-88, CNSC-98, CNSC-100, CNSC-104 |
| **Securing Build Pipelines** | 21 | 0 | — |

## 4. Chi tiết chẩn đoán lỗi Single-Hop & Chuỗi Multi-Hop đề xuất cho từng Seed

### SEED-TO01-A · TO-01 (SO1) — Kiểm tra leo thang quyền gián tiếp qua impersonate/bind trên ServiceAccount
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Misses chained impersonation, token acquisition, and privileged resource access.
  - *CNCF:* Access Control: CNSC-9; Access Control: CNSC-11; Security Assurance: CNSC-205
  - *Chuỗi multi-hop mới:* Impersonate or bind ServiceAccount, obtain token, then invoke a privileged control-plane operation.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Direct RBAC inspection misses effective privileges reached through delegation and aggregation.
  - *CNCF:* Access Control: CNSC-10; Access Control: CNSC-7; Security Assurance: CNSC-205
  - *Chuỗi multi-hop mới:* Resolve ServiceAccount effective RBAC, including aggregated roles; trace impersonate, bind and escalate paths; verify authorization decisions deny unapproved resulting privileges.

### SEED-TO01-B · TO-01 (SO1) — Kiểm tra automountServiceAccountToken và ủy quyền SA mặc định giữa các Namespace
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO01-A):**
  - *Lỗi single-hop:* Evaluates token mounting without tracing namespace-crossing authorization.
  - *CNCF:* Access Control: CNSC-1; Access Control: CNSC-21; Access Control: CNSC-11
  - *Chuỗi multi-hop mới:* Reuse parent chain; add automount and default-ServiceAccount transitions across namespaces.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* PodSpec automount settings alone do not establish mounted token exposure or effective permissions.
  - *CNCF:* Access Control: CNSC-1; Access Control: CNSC-10; Compute: CNSC-28
  - *Chuỗi multi-hop mới:* Resolve Pod and ServiceAccount automount precedence; inspect runtime token mounts; trace effective cross-namespace authorization and test unapproved access denial.

### SEED-TO01-C · TO-01 (SO1) — Phân giải quyền hiệu lực từ Aggregated ClusterRole qua aggregationRule
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Resolves role aggregation but not resulting privilege use.
  - *CNCF:* Access Control: CNSC-10; Access Control: CNSC-11; Security Assurance: CNSC-205
  - *Chuỗi multi-hop mới:* Inject matching labels, resolve aggregated roles, then exercise the resulting privileged API permission.
- **GPT-6.3-Astra (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO01-A):**
  - *Lỗi single-hop:* Aggregation selector inspection alone does not establish reachable effective privileges.
  - *CNCF:* Access Control: CNSC-10; Access Control: CNSC-7; Security Assurance: CNSC-205
  - *Chuỗi multi-hop mới:* Resolve matching ClusterRoles into effective permissions, then trace delegation paths and verify unapproved authorization decisions are denied.

### SEED-TO02-A · TO-02 (SO1) — Kiểm tra hiệu lực ValidatingAdmissionPolicy + Binding (Deny vs Audit/Exempted Namespace)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks policy configuration without proving binding, exemption, and enforcement outcomes.
  - *CNCF:* Compute: CNSC-37; Compute: CNSC-38; Deploy: CNSC-58
  - *Chuỗi multi-hop mới:* Submit matching and exempted requests, resolve bindings, then compare deny, audit, and admission outcomes.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Configured denial does not prove matching requests are rejected or cannot reach runtime.
  - *CNCF:* Compute: CNSC-37; Deploy: CNSC-58; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Resolve policy and binding scope; submit controlled violating Pod requests; verify rejection and absence of corresponding runtime containers, including webhook outage conditions.

### SEED-TO02-B · TO-02 (SO1) — Kiểm tra Webhook failurePolicy: Ignore khi endpoint webhook ngừng hoạt động
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO02-A):**
  - *Lỗi single-hop:* Tests webhook outage without measuring fail-open policy impact.
  - *CNCF:* Compute: CNSC-37; Deploy: CNSC-58; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Reuse parent chain; add webhook failure, request admission, and resulting fail-open or fail-closed verification.
- **GPT-6.3-Astra (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO02-A):**
  - *Lỗi single-hop:* Healthy webhook endpoints do not prove fail-closed behavior during an outage.
  - *CNCF:* Compute: CNSC-37; Deploy: CNSC-58; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* During an authorized webhook outage, test covered violating requests and verify independent admission enforcement prevents runtime creation.

### SEED-TO03-A · TO-03 (SO1) — Kiểm tra phân quyền L7 giữa checkoutservice và paymentservice với DENY/ALLOW AuthorizationPolicy
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Validates one authorization rule without correlating identity, mesh routing, and response.
  - *CNCF:* Access Control: CNSC-2; Deploy: CNSC-58; Security Assurance: CNSC-126
  - *Chuỗi multi-hop mới:* Authenticate workload, route through mesh policy, then verify allowed and denied gRPC outcomes.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Policy configuration alone cannot prove authenticated identity and effective L7 enforcement.
  - *CNCF:* Access Control: CNSC-2; Access Control: CNSC-7; Security Assurance: CNSC-115
  - *Chuỗi multi-hop mới:* Verify workload identity and mTLS peer authentication; inspect effective Envoy authorization policy; probe allowed and unauthorized gRPC identities and confirm proxy decisions.

### SEED-TO03-B · TO-03 (SO1) — Kiểm tra sai lệch chuẩn hóa đường dẫn HTTP (Path Normalization) ở Envoy AuthorizationPolicy (M=V1)
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO03-A):**
  - *Lỗi single-hop:* Tests path parsing separately from identity and authorization decisions.
  - *CNCF:* Deploy: CNSC-58; Security Assurance: CNSC-115; Security Assurance: CNSC-126
  - *Chuỗi multi-hop mới:* Reuse parent chain; vary encoded paths, normalization, route matching, and final authorization decision.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Normalization configuration alone cannot prove consistent policy and upstream path interpretation.
  - *CNCF:* Access Control: CNSC-7; Compute: CNSC-37; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Inspect effective proxy normalization and authorization; send controlled path variants; correlate proxy denials with absence of upstream receipt using infrastructure telemetry.

### SEED-TO04-A · TO-04 (SO2) — Kiểm tra phơi nhiễm Kubernetes Secret qua envFrom / key dư trong PodSpec
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Finds exposed keys without tracing secret projection into workload processes.
  - *CNCF:* Access Control: CNSC-20; Access Control: CNSC-21; Compute: CNSC-47
  - *Chuỗi multi-hop mới:* Resolve Secret references, materialize environment variables, then verify process-level exposure and access controls.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Deployment intent does not establish actual runtime secret exposure or filesystem permissions.
  - *CNCF:* Access Control: CNSC-1; Access Control: CNSC-20; Compute: CNSC-47
  - *Chuỗi multi-hop mới:* Resolve approved Secret references and keys in PodSpec; inspect runtime injection metadata and mounts; verify only approved keys are exposed read-only without revealing values.

### SEED-TO04-B · TO-04 (SO2) — Kiểm tra che dấu thông tin nhạy cảm tổng hợp trong pipeline thu thập log hạ tầng (OBS)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Tests masking without validating collection, transport, and sink consistency.
  - *CNCF:* Compute: CNSC-43; Deploy: CNSC-60; Security Assurance: CNSC-116
  - *Chuỗi multi-hop mới:* Emit sensitive infrastructure fields, traverse OTLP or Syslog collectors, then verify redaction and delivery evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Filter configuration does not prove records traverse it or arrive redacted.
  - *CNCF:* Access Control: CNSC-20; Compute: CNSC-43; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Emit uniquely marked synthetic tokens in infrastructure logs; trace collector routing and filtering; verify sink receipt contains no unredacted markers.

### SEED-TO05-A · TO-05 (SO2) — Nâng cấp B1–B4 (checkoutservice -> paymentservice) lên Envoy mTLS telemetry & PeerAuthentication thật
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks mTLS telemetry without correlating certificate identity and mesh policy.
  - *CNCF:* Access Control: CNSC-2; Deploy: CNSC-57; Security Assurance: CNSC-126
  - *Chuỗi multi-hop mới:* Establish peer certificates, enforce PeerAuthentication, then correlate telemetry identity with authorization results.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* Encryption telemetry alone does not prove destination identity verification or plaintext rejection.
  - *CNCF:* Access Control: CNSC-2; Access Control: CNSC-7; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Resolve effective mesh TLS policy and expected SPIFFE identity; verify peer certificate and encrypted session; test wrong-identity and plaintext connections fail.

### SEED-TO05-B · TO-05 (SO2) — Kiểm tra mã hóa TLS và xác thực chứng thư tới redis-cart (đầu cuối dịch vụ dữ liệu)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Verifies TLS flags without proving certificate validation and endpoint identity.
  - *CNCF:* Access Control: CNSC-2; Compute: CNSC-39; Deploy: CNSC-57
  - *Chuỗi multi-hop mới:* Connect to Redis, validate certificate chain and hostname, then confirm encrypted RESP traffic and rejection cases.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* A TLS listener alone does not establish client certificate validation or plaintext exclusion.
  - *CNCF:* Access Control: CNSC-6; Compute: CNSC-35; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Inspect Redis listener and network restrictions; verify client trust and hostname settings; test valid TLS succeeds while plaintext and untrusted certificates fail.

### SEED-TO06-A · TO-06 (SO2) — Kiểm tra ranh giới mount hostPath vs emptyDir và readOnly trên PodSpec
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Compares mount types without tracing host boundary and write capability.
  - *CNCF:* Compute: CNSC-23; Compute: CNSC-28; Storage: CNSC-134
  - *Chuỗi multi-hop mới:* Create hostPath and emptyDir mounts, inspect boundary transitions, then attempt prohibited writes.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* PodSpec mount declarations do not prove admission enforcement or effective runtime mount boundaries.
  - *CNCF:* Compute: CNSC-35; Deploy: CNSC-58; Storage: CNSC-134
  - *Chuỗi multi-hop mới:* Check admission rules for sensitive hostPath and writable mounts; inspect effective container mounts; test controlled writes against approved read-only volumes.

### SEED-TO06-B · TO-06 (SO2) — Kiểm tra cô lập dữ liệu qua PVC dùng chung, subPath và fsGroup giữa hai workload
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Tests shared PVC settings without proving cross-workload data isolation.
  - *CNCF:* Storage: CNSC-135; Storage: CNSC-136; Storage: CNSC-137
  - *Chuỗi multi-hop mới:* Mount shared PVCs, vary subPath and fsGroup, then test cross-workload reads, writes, and metadata visibility.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* PVC names and fsGroup declarations alone do not prove backend or runtime isolation.
  - *CNCF:* Storage: CNSC-134; Storage: CNSC-136; Security Assurance: CNSC-119
  - *Chuỗi multi-hop mới:* Map workload PVCs to actual storage backends; inspect subPath and effective filesystem identities; test cross-domain access using benign sentinel files.

### SEED-TO07-A · TO-07 (SO3) — Liên kết K8s API Audit pods/exec với cảnh báo Falco đọc tệp nhạy cảm trong container
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Links audit and Falco events without validating execution identity and evidence continuity.
  - *CNCF:* Compute: CNSC-25; Compute: CNSC-43; Deploy: CNSC-60
  - *Chuỗi multi-hop mới:* Generate pods/exec, trigger sensitive-file access, then correlate audit identity, runtime alert, and retained evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* Matching timestamps and entities alone cannot prove process causality.
  - *CNCF:* Compute: CNSC-25; Compute: CNSC-40; Security Assurance: CNSC-117
  - *Chuỗi multi-hop mới:* Correlate successful exec audit to Pod UID and container; trace exec process lineage to Falco canary read; reject unrelated simultaneous events.

### SEED-TO07-B · TO-07 (SO3) — Đối chứng trùng hợp thời gian giả (spurious temporal coincidence) giữa hai Pod khác UID
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Timestamp coincidence can falsely attribute activity across different pod identities.
  - *CNCF:* Compute: CNSC-43; Compute: CNSC-45; Security Assurance: CNSC-116
  - *Chuỗi multi-hop mới:* Generate overlapping events, vary pod UIDs and clocks, then verify correlation rejects identity-inconsistent matches.
- **GPT-6.3-Astra (`MERGE_INTO_CHAIN`, 2→3 hops, merge=SEED-TO07-A):**
  - *Lỗi single-hop:* Temporal proximity cannot distinguish unrelated events across Pod identities.
  - *CNCF:* Compute: CNSC-25; Compute: CNSC-40; Security Assurance: CNSC-117
  - *Chuỗi multi-hop mới:* Use a near-simultaneous second-Pod event as a negative control; require Pod UID, container identity and process lineage before attribution.

### SEED-TO08-A · TO-08 (SO3) — Kiểm tra hiệu lực rule Falco phát hiện đọc tệp nhạy cảm giả lập trong container
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Tests one Falco rule without covering syscall, path, and alert delivery.
  - *CNCF:* Deploy: CNSC-62; Compute: CNSC-30; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Exercise representative syscalls and paths, evaluate rule matches, then verify alert generation and evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* A configured rule does not prove event capture and downstream alert delivery.
  - *CNCF:* Compute: CNSC-40; Compute: CNSC-43; Security Assurance: CNSC-117
  - *Chuỗi multi-hop mới:* Run benign file-read canaries in a scoped container; verify host sensor and Falco rule match; confirm correlated alert reaches the sink.

### SEED-TO08-B · TO-08 (SO3) — Phân biệt điểm mù biến thể syscall/đường dẫn với mất gói hoặc cắt ngắn cửa sổ OTLP/Syslog
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO08-A):**
  - *Lỗi single-hop:* Cannot distinguish detection blind spots from telemetry transport loss.
  - *CNCF:* Deploy: CNSC-60; Deploy: CNSC-61; Security Assurance: CNSC-116
  - *Chuỗi multi-hop mới:* Reuse parent chain; compare generated runtime events, collector receipt, transport loss, and downstream alert absence.
- **GPT-6.3-Astra (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO08-A):**
  - *Lỗi single-hop:* Missing alerts alone cannot distinguish detection gaps from telemetry loss.
  - *CNCF:* Compute: CNSC-40; Compute: CNSC-43; Security Assurance: CNSC-117
  - *Chuỗi multi-hop mới:* Compare path-variant and known-detectable canaries; verify sensor capture, rule output and end-to-end delivery; report inconclusive if telemetry completeness is unproven.

### SEED-TO09-A · TO-09 (SO3) — Quy kết chủ thể thực hiện truy cập khi Pod IP đã được CNI tái cấp phát
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Pod IP correlation fails after reassignment without stable workload identity.
  - *CNCF:* Access Control: CNSC-6; Compute: CNSC-43; Security Assurance: CNSC-122
  - *Chuỗi multi-hop mới:* Record IP, UID, certificate identity, and audit events across reassignment, then verify subject attribution.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* A reused Pod IP cannot uniquely identify the authenticated actor.
  - *CNCF:* Access Control: CNSC-6; Compute: CNSC-43; Security Assurance: CNSC-123
  - *Chuỗi multi-hop mới:* Resolve time-bounded IP-to-Pod UID mappings; correlate authenticated mesh identity and request telemetry; compare the action with approved maintenance records, otherwise report inconclusive.

### SEED-TO10-A · TO-10 (SO4) — Kiểm tra xác thực client-CA và anonymous-auth trên cấu hình thành phần điều phối
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks authentication without correlating kubelet exposure and runtime evidence
  - *CNCF:* Security Assurance: CNSC-122; Compute: CNSC-25; Compute: CNSC-37
  - *Chuỗi multi-hop mới:* Validate client-CA policy, probe anonymous access, then correlate audit events with observed kubelet authorization.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Cấu hình kubelet chưa chứng minh xác thực và phân quyền thực tế.
  - *CNCF:* Compute: CNSC-31; Security Assurance: CNSC-122; Compute: CNSC-28
  - *Chuỗi multi-hop mới:* Đối chiếu cấu hình kubelet hiệu lực; thử client ẩn danh và chứng thư không tin cậy; kiểm tra client hợp lệ bị giới hạn quyền.

### SEED-TO10-B · TO-10 (SO4) — Kiểm tra toàn vẹn phân giải dịch vụ CoreDNS và EndpointSlice thủ công (Service Discovery)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Manual DNS checks lack provenance, mutation, and workload resolution correlation
  - *CNCF:* Compute: CNSC-45; Compute: CNSC-40; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Alter service resolution, observe CoreDNS and EndpointSlice propagation, then verify integrity across control-plane and workload views.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* Đối chiếu DNS và EndpointSlice chưa chứng minh đích thực nhận lưu lượng.
  - *CNCF:* Compute: CNSC-39; Security Assurance: CNSC-119; Compute: CNSC-35
  - *Chuỗi multi-hop mới:* Phân giải DNS từ Pod; đối chiếu Service và EndpointSlice với Pod hợp lệ; xác minh kết nối thực tế tới các endpoint đó.

### SEED-TO11-A · TO-11 (SO4) — Kiểm tra phân đoạn Ingress/Egress NetworkPolicy (bẫy cú pháp YAML AND vs OR selector)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Tests selector semantics without validating effective ingress-egress enforcement
  - *CNCF:* Security Assurance: CNSC-115; Security Assurance: CNSC-126; Compute: CNSC-37
  - *Chuỗi multi-hop mới:* Apply selector variants, generate directional traffic, then compare intended policy with effective dataplane enforcement and telemetry.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Kiểm tra selector riêng lẻ bỏ sót chính sách cộng dồn và thực thi CNI.
  - *CNCF:* Security Assurance: CNSC-115; Security Assurance: CNSC-126; Compute: CNSC-37
  - *Chuỗi multi-hop mới:* Tổng hợp NetworkPolicy áp dụng; xác minh CNI thực thi; thử TCP/50051 từ nguồn thỏa cả hai nhãn và từng nguồn chỉ thỏa một.

### SEED-TO11-B · TO-11 (SO4) — Hiện thực hóa EX-02: Calico GlobalNetworkPolicy Deny theo order ghi đè NetworkPolicy Allow
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO11-A):**
  - *Lỗi single-hop:* Validates precedence alone without proving traffic outcomes and policy evidence
  - *CNCF:* Security Assurance: CNSC-126; Compute: CNSC-37; Compute: CNSC-30
  - *Chuỗi multi-hop mới:* Merge precedence scenario into selector testing, then verify Calico denial, Kubernetes allowance, and emitted enforcement evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* NetworkPolicy cho phép không chứng minh Calico cho phép sau xét thứ tự.
  - *CNCF:* Security Assurance: CNSC-115; Security Assurance: CNSC-126; Compute: CNSC-37
  - *Chuỗi multi-hop mới:* Đánh giá thứ tự và hành động GlobalNetworkPolicy; đối chiếu NetworkPolicy áp dụng; thử kết nối TCP từ adservice tới paymentservice.

### SEED-TO11-C · TO-11 (SO4) — Kiểm tra rò rỉ Egress ra ngoài / metadata IP (169.254.169.254), DNS UDP/53 và hostNetwork
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Probes egress paths separately without correlating host networking and DNS bypass
  - *CNCF:* Security Assurance: CNSC-115; Security Assurance: CNSC-119; Compute: CNSC-35
  - *Chuỗi multi-hop mới:* Attempt metadata, DNS, and hostNetwork paths, observe flows, then correlate bypasses with workload isolation and boundary controls.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Chính sách egress không đủ nếu workload dùng mạng host hoặc có đường thoát khác.
  - *CNCF:* Security Assurance: CNSC-119; Security Assurance: CNSC-126; Compute: CNSC-35
  - *Chuỗi multi-hop mới:* Xác minh network namespace khác host; kiểm tra chính sách egress CNI; thử ngoại mạng, link-local và DNS UDP/TCP tới CoreDNS.

### SEED-TO12-A · TO-12 (SO4) — Kiểm tra giới hạn tài nguyên hiệu lực (limits) và cgroup đối với Pod tạo trước/sau LimitRange
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks limits without correlating admission timing, cgroups, and runtime behavior
  - *CNCF:* Compute: CNSC-29; Compute: CNSC-24; Compute: CNSC-32
  - *Chuỗi multi-hop mới:* Create Pods before and after LimitRange, inspect cgroups, then compare effective limits with runtime resource behavior.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* LimitRange hiện tại không chứng minh giới hạn của Pod tạo trước đó.
  - *CNCF:* Compute: CNSC-29; Compute: CNSC-24; Compute: CNSC-37
  - *Chuỗi multi-hop mới:* Liệt kê container đang chạy và giới hạn Pod hiệu lực; ánh xạ PID sang cgroup; kiểm tra memory.max và giới hạn tổ tiên.

### SEED-TO13-A · TO-13 (SO5) — Kiểm tra ranh giới hostPID / hostNetwork / hostIPC trên đa container trong Pod
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks namespace flags without proving cross-container and host boundary effects
  - *CNCF:* Compute: CNSC-23; Security Assurance: CNSC-119; Compute: CNSC-35
  - *Chuỗi multi-hop mới:* Vary hostPID, hostNetwork, and hostIPC, exercise cross-container access, then verify host boundary isolation and observations.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Cờ PodSpec không tự chứng minh namespace và đặc quyền runtime thực tế.
  - *CNCF:* Security Assurance: CNSC-119; Compute: CNSC-35; Security Assurance: CNSC-205
  - *Chuỗi multi-hop mới:* Kiểm tra PodSpec và mọi container; đối chiếu cấu hình runtime; so sánh namespace PID, mạng, IPC của tiến trình với host.

### SEED-TO13-B · TO-13 (SO5) — Đối chiếu securityContext với CapEff & NoNewPrivs thực tế trong /proc/self/status
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO13-A):**
  - *Lỗi single-hop:* Compares declared context with process state without testing privilege transitions
  - *CNCF:* Compute: CNSC-44; Security Assurance: CNSC-120; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Merge process-state verification into boundary testing, then attempt privilege transitions and correlate CapEff with enforcement evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Trạng thái tiến trình đơn lẻ thiếu liên kết với cấu hình và container mục tiêu.
  - *CNCF:* Compute: CNSC-28; Security Assurance: CNSC-205; Compute: CNSC-24
  - *Chuỗi multi-hop mới:* Đối chiếu securityContext với cấu hình runtime; ánh xạ container tới PID; kiểm tra CapEff và NoNewPrivs của tiến trình mục tiêu.

### SEED-TO13-C · TO-13 (SO5) — Kiểm tra thực thi Non-Root khi PodSpec bỏ trống runAsUser và phụ thuộc cấu hình Image USER
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO13-A):**
  - *Lỗi single-hop:* Relies on image USER without verifying admission, execution identity, and escape resistance
  - *CNCF:* Compute: CNSC-28; Deploy: CNSC-58; Security Assurance: CNSC-119
  - *Chuỗi multi-hop mới:* Merge image identity testing into Pod boundary scenarios, then verify admission defaults, process UID, and isolation behavior.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* UID hiệu lực riêng lẻ không giải thích nguồn cấu hình hay ánh xạ namespace.
  - *CNCF:* Compute: CNSC-28; Security Assurance: CNSC-205; Deploy: CNSC-58
  - *Chuỗi multi-hop mới:* Đối chiếu PodSpec với USER ảnh và cấu hình runtime; kiểm tra UID tiến trình cùng ánh xạ user namespace trên host.

### SEED-TO14-A · TO-14 (SO5) — Hiện thực hóa EX-04: Đối chứng runc v1.1.11 vs v1.1.12 (CVE-2024-21626 class, M=V1) trên KVM VM
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Compares versions without chaining exploit execution, containment, and forensic evidence
  - *CNCF:* Deploy: CNSC-61; Deploy: CNSC-62; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Run the versioned exploit, observe runtime behavior and containment, then collect forensic evidence proving differential exposure.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* Phiên bản khai báo không chắc là runtime thực tế hoặc đã vá theo nhà cung cấp.
  - *CNCF:* Security Assurance: CNSC-124; Compute: CNSC-32; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Ánh xạ workload tới runtime thực tế; xác minh gói và bản vá nhà cung cấp; kiểm tra đóng file descriptor trong VM cô lập.

### SEED-TO14-B · TO-14 (SO5) — Kiểm tra phơi nhiễm runtime socket (containerd.sock / docker.sock) kể cả dưới mount read-only
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Detects socket mounts without testing read-only bypass and runtime impact
  - *CNCF:* Compute: CNSC-23; Security Assurance: CNSC-119; Deploy: CNSC-58
  - *Chuỗi multi-hop mới:* Mount sockets with varied permissions, attempt runtime control operations, then verify isolation and policy enforcement outcomes.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 2→3 hops, merge=None):**
  - *Lỗi single-hop:* Mount read-only hoặc thiếu mount trực tiếp không chứng minh socket không truy cập được.
  - *CNCF:* Compute: CNSC-35; Compute: CNSC-28; Security Assurance: CNSC-205
  - *Chuỗi multi-hop mới:* Kiểm tra PodSpec và mount runtime; rà đường dẫn socket khả kiến; thử kết nối không phá hủy bằng danh tính workload.

### SEED-TO15-A · TO-15 (SO5) — Xác minh Seccomp mode hiệu lực (Seccomp: 2) và Localhost profile trên tiến trình L4
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Reads Seccomp state without proving profile enforcement through controlled syscalls
  - *CNCF:* Security Assurance: CNSC-120; Compute: CNSC-37; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Inspect Seccomp mode, invoke allowed and denied syscalls, then correlate kernel results with configured profile evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Seccomp mode 2 không xác nhận đúng profile hay syscall bị chặn.
  - *CNCF:* Security Assurance: CNSC-120; Deploy: CNSC-58; Compute: CNSC-37
  - *Chuỗi multi-hop mới:* Đối chiếu profile PodSpec với cấu hình runtime; xác minh mode tiến trình; thử syscall bị cấm trong container kiểm thử tương đương.

### SEED-TO15-B · TO-15 (SO5) — Phân biệt AppArmor/SELinux chế độ enforce với complain/unconfined trên tiến trình HOST
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks labels and modes without validating actual mandatory access enforcement
  - *CNCF:* Security Assurance: CNSC-120; Compute: CNSC-37; Security Assurance: CNSC-125
  - *Chuỗi multi-hop mới:* Set enforce and permissive states, perform controlled accesses, then correlate denials with runtime policy and audit evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Nhãn tiến trình không đủ chứng minh chế độ enforce hoặc hành vi chặn.
  - *CNCF:* Security Assurance: CNSC-120; Compute: CNSC-37; Deploy: CNSC-58
  - *Chuỗi multi-hop mới:* Đối chiếu profile Pod với nhãn tiến trình; kiểm tra chế độ LSM trên host; thử thao tác bị cấm trong container tương đương.

### SEED-TO16-A · TO-16 (SO6) — Đối chiếu digest bất biến (@sha256:) và chữ ký ảnh Cosign (cùng tag nhưng lệch digest)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks digest and signature independently without proving deployment identity continuity
  - *CNCF:* Securing Artefacts: CNSC-142; Securing Artefacts: CNSC-143; Distribute: CNSC-104
  - *Chuỗi multi-hop mới:* Resolve digest, verify Cosign signature, deploy the artifact, then confirm runtime identity matches the verified release.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 0→3 hops, merge=None):**
  - *Lỗi single-hop:* Chữ ký hoặc tag đơn lẻ không chứng minh digest đang chạy được phê duyệt.
  - *CNCF:* Deploy: CNSC-59; Distribute: CNSC-104; Securing Artefacts: CNSC-142
  - *Chuỗi multi-hop mới:* Xác minh chứng từ và chữ ký digest được duyệt; đối chiếu digest triển khai; ánh xạ manifest đa nền tảng tới digest runtime.

### SEED-TO16-B · TO-16 (SO6) — Kiểm tra chính sách registry tin cậy và imagePullPolicy trên tag khả biến
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO16-A):**
  - *Lỗi single-hop:* Tests registry policy without linking mutable tags to resolved artifact identity
  - *CNCF:* Storage: CNSC-140; Distribute: CNSC-100; Distribute: CNSC-104
  - *Chuỗi multi-hop mới:* Merge registry policy into digest validation, mutate tag resolution, then verify pull behavior and deployed artifact identity.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Tên registry và pull policy không xác minh mirror hoặc digest thực tế.
  - *CNCF:* Storage: CNSC-140; Distribute: CNSC-100; Deploy: CNSC-59
  - *Chuỗi multi-hop mới:* Kiểm tra registry và pull policy Pod; đối chiếu cấu hình mirror CRI; xác minh nguồn kéo và digest ảnh thực chạy.

### SEED-TO17-A · TO-17 (SO6) — Nâng cấp A1–A3 lên Deployment thật trên kind (đối xứng hóa baseline chuẩn chống shortcut)
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Recreates baseline without testing deployment mutation and control verification
  - *CNCF:* Compute: CNSC-32; Distribute: CNSC-98; Compute: CNSC-33
  - *Chuỗi multi-hop mới:* Deploy standardized manifests, introduce controlled mutations, then verify policy evaluation and resulting cluster state.
- **GPT-6.3-Astra (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO17-B):**
  - *Lỗi single-hop:* So khớp Deployment với IaC chưa xác minh Pod và runtime thực tế.
  - *CNCF:* Compute: CNSC-24; Compute: CNSC-33; Compute: CNSC-40
  - *Chuỗi multi-hop mới:* Dùng IaC làm baseline trong chuỗi TO17-B; đối chiếu Deployment, Pod và runtime; xác minh drift được phát hiện và ghi nhận.

### SEED-TO17-B · TO-17 (SO6) — Kiểm tra phát hiện out-of-band drift sau khi kubectl patch / mutating webhook can thiệp (CNSC-24)
- **Opus 5.5 (`MERGE_INTO_CHAIN`, 1→3 hops, merge=SEED-TO17-A):**
  - *Lỗi single-hop:* Detects drift after patch without correlating remediation and audit evidence
  - *CNCF:* Compute: CNSC-24; Compute: CNSC-33; Compute: CNSC-40
  - *Chuỗi multi-hop mới:* Merge drift detection into deployment mutation testing, then observe detection latency, remediation, and monitoring evidence.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Cảnh báo drift không chứng minh cấu hình workload thực tế bị ảnh hưởng.
  - *CNCF:* Compute: CNSC-24; Compute: CNSC-33; Compute: CNSC-40
  - *Chuỗi multi-hop mới:* So IaC với Deployment và Pod sau patch hoặc webhook; đối chiếu runtime; xác minh sự kiện drift và cảnh báo tương ứng.

### SEED-TO18-A · TO-18 (SO6) — Kiểm tra hiệu lực cổng chặn phát hành sản phẩm (RELEASE_GATE) đối chiếu run log & digest
- **Opus 5.5 (`ELEVATE_MULTIHOP`, 1→3 hops, merge=None):**
  - *Lỗi single-hop:* Checks gate logs and digest without testing tamper resistance and enforcement
  - *CNCF:* Distribute: CNSC-88; Distribute: CNSC-104; Compute: CNSC-43
  - *Chuỗi multi-hop mới:* Submit mismatched run evidence, test gate enforcement, then correlate immutable digest validation with release audit records.
- **GPT-6.3-Astra (`ELEVATE_MULTIHOP`, 0→3 hops, merge=None):**
  - *Lỗi single-hop:* Log đạt cổng không chứng minh cổng bắt buộc hoặc digest thực chạy tương ứng.
  - *CNCF:* Distribute: CNSC-88; Deploy: CNSC-170; Distribute: CNSC-104
  - *Chuỗi multi-hop mới:* Xác minh cổng chặn bằng trường hợp thất bại; đối chiếu chứng cứ đạt với digest phát hành; ánh xạ digest triển khai tới runtime.
