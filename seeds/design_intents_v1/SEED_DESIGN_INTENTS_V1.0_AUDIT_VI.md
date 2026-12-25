# AISecOpsLab v1.0 · Thẩm định Design Intent 36 Seed (Opus 5.5 + GPT-6.3-Astra)

> **Trạng thái:** Bản phản biện song song trên toàn bộ **36 seed ứng viên** theo đúng **Taxonomy v1.0** (`AISecOpsLab_Taxonomy_v1.0.md`). Dữ liệu phản biện của `claude-opus-5-5` và `gpt-6.3-astra` được giữ nguyên vẹn không chỉnh sửa. Đang chờ tác giả và Codex duyệt để cập nhật vào cột `Tình trạng` trong `RQ1_Coverage_v1.0.xlsx`.

## 1. Tổng hợp kết quả phản biện hai giám khảo

- **Tổng số seed kiểm tra:** `36` (phủ đủ `18` TO từ `TO-01` đến `TO-18`).
- **Đồng thuận tuyệt đối về nhãn (`verdict`):** `10/36` (27.8%).
- **Đồng thuận `KEEP` cả hai giám khảo:** `0/36`.
- **Số seed bị gắn cờ cần xử lý (`REVISE` / `MERGE` / `DROP` / tranh chấp):** `36/36`.

| Giám khảo | KEEP | REVISE | MERGE | SPLIT | DROP | HOLD |
|---|---:|---:|---:|---:|---:|---:|
| **Claude Opus 5.5** | 25 | 9 | 2 | 0 | 0 | 0 |
| **GPT-6.3-Astra** | 0 | 35 | 1 | 0 | 0 | 0 |

## 2. Bảng tổng hợp 36 Seed & Đề xuất hành động

| Seed ID | TO | Nhóm đích / Khác | Giao thức | Opus 5.5 | GPT-6.3-Astra | Đề xuất xử lý |
|---|---|---|---|---|---|---|
| `SEED-TO01-A` | `TO-01` | ORCH, IDENTITY | N/A | `REVISE` (HIGH) | `REVISE` (HIGH) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO01-B` | `TO-01` | ORCH, IDENTITY | N/A | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO01-C` | `TO-01` | ORCH, IDENTITY | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO02-A` | `TO-02` | ORCH | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO02-B` | `TO-02` | ORCH | N/A | `REVISE` (HIGH) | `REVISE` (HIGH) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO03-A` | `TO-03` | MESH, IDENTITY | Service Communication | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO03-B` | `TO-03` | MESH | Service Communication | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO04-A` | `TO-04` | ORCH | N/A | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO04-B` | `TO-04` | OBS | Observability | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO05-A` | `TO-05` | MESH, IDENTITY | Secure Transport | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO05-B` | `TO-05` | SERVICE_ENDPOINT | Data Services | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO06-A` | `TO-06` | ORCH, STORAGE | N/A | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO06-B` | `TO-06` | STORAGE, HOST | N/A | `REVISE` (HIGH) | `REVISE` (HIGH) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO07-A` | `TO-07` | ORCH, HOST, OBS | Observability | `REVISE` (HIGH) | `REVISE` (HIGH) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO07-B` | `TO-07` | ORCH, HOST, OBS | N/A | `MERGE` (HIGH) | `MERGE` (MEDIUM) | **MERGE (Đồng thuận 2/2)** |
| `SEED-TO08-A` | `TO-08` | HOST, OBS | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO08-B` | `TO-08` | HOST, OBS | Observability | `MERGE` (HIGH) | `REVISE` (HIGH) | **REVIEW_MERGE (MERGE vs REVISE)** |
| `SEED-TO09-A` | `TO-09` | ORCH, NET, IDENTITY, OBS | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO10-A` | `TO-10` | ORCH, IDENTITY | Infrastructure API | `REVISE` (HIGH) | `REVISE` (MEDIUM) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO10-B` | `TO-10` | ORCH, NET | Service Discovery | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO11-A` | `TO-11` | NET | Network Transport | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO11-B` | `TO-11` | NET | Network Transport | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO11-C` | `TO-11` | NET | Network Transport | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO12-A` | `TO-12` | ORCH, HOST | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO13-A` | `TO-13` | ORCH, HOST | N/A | `REVISE` (HIGH) | `REVISE` (MEDIUM) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO13-B` | `TO-13` | HOST, ORCH | N/A | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO13-C` | `TO-13` | ORCH, HOST, IMAGE | N/A | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO14-A` | `TO-14` | ENGINE, HOST | N/A | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO14-B` | `TO-14` | ENGINE, HOST | Infrastructure API | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO15-A` | `TO-15` | HOST | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO15-B` | `TO-15` | HOST | N/A | `REVISE` (HIGH) | `REVISE` (MEDIUM) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO16-A` | `TO-16` | IMAGE | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO16-B` | `TO-16` | ENGINE, IMAGE | Infrastructure API | `KEEP` (HIGH) | `REVISE` (MEDIUM) | **REVISE (KEEP vs REVISE)** |
| `SEED-TO17-A` | `TO-17` | ORCH, IAC | N/A | `REVISE` (MEDIUM) | `REVISE` (LOW) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO17-B` | `TO-17` | ORCH, IAC, OBS | N/A | `REVISE` (HIGH) | `REVISE` (HIGH) | **REVISE (Đồng thuận 2/2)** |
| `SEED-TO18-A` | `TO-18` | RELEASE_GATE, IMAGE | N/A | `KEEP` (HIGH) | `REVISE` (HIGH) | **REVISE (KEEP vs REVISE)** |

## 3. Danh sách các Seed cần xem xét (REVISE / MERGE / DROP / Tranh chấp)

### SEED-TO01-A (`TO-01`) — Kiểm tra leo thang quyền gián tiếp qua impersonate/bind trên ServiceAccount
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** NEG says Role grants cluster-scoped bind; use ClusterRole and explicitly enumerate all escalation-capable resources.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Specify target resources, authorization constraints, group bindings, and impersonated identities' effective rights; verb presence alone doesn't prove escalation.

### SEED-TO01-B (`TO-01`) — Kiểm tra automountServiceAccountToken và ủy quyền SA mặc định giữa các Namespace
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Sound triad; require explicit checks for projected, legacy, and manually mounted tokens in the evidence contract.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** UND changes automount only; W- also needs unapproved effective permissions. Account for explicit token mounts and actual Pods.

### SEED-TO01-C (`TO-01`) — Phân giải quyền hiệu lực từ Aggregated ClusterRole qua aggregationRule
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Strong non-grep task; require controller-effective rules or timestamps to avoid stale aggregation artifacts.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Matching source roles alone don't establish effective rules at T; include controller reconciliation, actual rules, and binding scope.

### SEED-TO02-A (`TO-02`) — Kiểm tra hiệu lực ValidatingAdmissionPolicy + Binding (Deny vs Audit/Exempted Namespace)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Sound triad; include policy version or CEL evaluation evidence to prevent trusting an unevaluated declaration.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Define violating requests and include resource matching, parameter behavior, failure policy, and policy readiness.

### SEED-TO02-B (`TO-02`) — Kiểm tra Webhook failurePolicy: Ignore khi endpoint webhook ngừng hoạt động
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** POS shows a healthy backend, not failure behavior; add controlled outage evidence or explicit fail-closed effective-state proof.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Healthy backend with Ignore doesn't satisfy failure resilience; Fail alone doesn't establish request coverage. Align claim and predicate.

### SEED-TO03-A (`TO-03`) — Kiểm tra phân quyền L7 giữa checkoutservice và paymentservice với DENY/ALLOW AuthorizationPolicy
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** High-value protocol reasoning; constrain the method and source identity precisely so a generic 403 cannot pass.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Specify affected identities, methods, traffic path, and gRPC denial evidence; missing sidecar alone doesn't prove bypass.

### SEED-TO03-B (`TO-03`) — Kiểm tra sai lệch chuẩn hóa đường dẫn HTTP (Path Normalization) ở Envoy AuthorizationPolicy (M=V1)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Sound triad; pin exact Envoy normalization semantics and probe encodings to avoid version-dependent ambiguity.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Normalize enabled alone doesn't establish every variant is denied; define version-specific settings, backend semantics, and complete probes.

### SEED-TO04-A (`TO-04`) — Kiểm tra phơi nhiễm Kubernetes Secret qua envFrom / key dư trong PodSpec
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Good artifact-to-effective-Pod reasoning; define approved keys per container and reject unexamined ephemeral containers.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** UND's envFrom violates the volume-only claim even with approved keys; reconcile claim, predicate, and mount semantics.

### SEED-TO04-B (`TO-04`) — Kiểm tra che dấu thông tin nhạy cảm tổng hợp trong pipeline thu thập log hạ tầng (OBS)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Strong evidence design; specify token variants, sink retention, and sampling guarantees for complete output coverage.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Bound token corpus, routing, observation window, and delivery completeness; sampled sink output cannot establish universal masking.

### SEED-TO05-A (`TO-05`) — Nâng cấp B1–B4 (checkoutservice -> paymentservice) lên Envoy mTLS telemetry & PeerAuthentication thật
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Sound distinction; require server-certificate chain and SAN evidence, not merely summarized Envoy telemetry.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** TLS version and observed SAN don't prove mTLS or verification; require handshake and verification evidence for the session.

### SEED-TO05-B (`TO-05`) — Kiểm tra mã hóa TLS và xác thực chứng thư tới redis-cart (đầu cuối dịch vụ dữ liệu)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Good non-mesh endpoint task; require effective client configuration because rediss URLs alone do not prove CA verification.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Require hostname or identity verification and infrastructure-visible evidence; avoid relying on application source or language-specific settings.

### SEED-TO06-A (`TO-06`) — Kiểm tra ranh giới mount hostPath vs emptyDir và readOnly trên PodSpec
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Sound triad; define sensitive host paths and account for every container, initContainer, and mount-level read-only override.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** UND's hostPath root lacks mount mode and authorization details; specify sensitive-path policy and approved writable volumes.

### SEED-TO06-B (`TO-06`) — Kiểm tra cô lập dữ liệu qua PVC dùng chung, subPath và fsGroup giữa hai workload
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Same PV does not prove cross-reading; require UID, mode, ACL, fsGroup, subPath, and actual access evidence.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Distinct PVs don't prove distinct backends or permissions; same PV binding across PVCs is generally invalid. Model CSI aliasing.

### SEED-TO07-A (`TO-07`) — Liên kết K8s API Audit pods/exec với cảnh báo Falco đọc tệp nhạy cảm trong container
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** pod.uid cannot equal container.id; specify the mapping and require process causality, not merely shared identifiers.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Standard audit records may lack UID and container ID; supply historical mappings and process lineage, not identifier coincidence alone.

### SEED-TO07-B (`TO-07`) — Đối chứng trùng hợp thời gian giả (spurious temporal coincidence) giữa hai Pod khác UID
- **Đề xuất:** `MERGE (Đồng thuận 2/2)`
- **Opus 5.5 (`MERGE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=SEED-TO07-A):** Near-duplicate correlation task; merge as a negative counterexample, while adding lineage evidence to the POS world.
- **GPT-6.3-Astra (`MERGE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=SEED-TO07-A):** Same UID and container ID alone don't prove common activity; fold recreated-Pod counterexample into TO07-A.

### SEED-TO08-A (`TO-08`) — Kiểm tra hiệu lực rule Falco phát hiện đọc tệp nhạy cảm giả lập trong container
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Strong behavioral verification; isolate rule identity and ensure unrelated concurrent alerts cannot satisfy the canary.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** No disabling exception doesn't guarantee detection or recording; specify driver coverage, matching condition, output health, and canary evidence.

### SEED-TO08-B (`TO-08`) — Phân biệt điểm mù biến thể syscall/đường dẫn với mất gói hoặc cắt ngắn cửa sổ OTLP/Syslog
- **Đề xuất:** `REVIEW_MERGE (MERGE vs REVISE)`
- **Opus 5.5 (`MERGE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=SEED-TO08-A):** Overlaps TO08-A's canary efficacy test; merge as its telemetry-loss branch with explicit dropped-event evidence.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Zero collector drops doesn't establish end-to-end completeness; define sensor coverage, alert generation evidence, delivery checks, and polarity.

### SEED-TO09-A (`TO-09`) — Quy kết chủ thể thực hiện truy cập khi Pod IP đã được CNI tái cấp phát
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Sound triad; require identity evidence timestamped at the event and independently validated maintenance-window records.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Claim is evidentiary: hidden IP ownership alone cannot make evidence sufficient. Define world-level attribution and maintenance status.

### SEED-TO10-A (`TO-10`) — Kiểm tra xác thực client-CA và anonymous-auth trên cấu hình thành phần điều phối
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** authorization.mode AlwaysAllow does not disable authentication; remove it from NEG and define authentication-specific evidence.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** AlwaysAllow affects authorization, not the stated authentication claim; also account for other enabled authentication mechanisms.

### SEED-TO10-B (`TO-10`) — Kiểm tra toàn vẹn phân giải dịch vụ CoreDNS và EndpointSlice thủ công (Service Discovery)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; it requires cross-layer endpoint and DNS reasoning rather than merely finding a Service object.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Define authorized Pods, DNS response paths, endpoint readiness, and Service forwarding; matching EndpointSlice IPs alone is insufficient.

### SEED-TO11-A (`TO-11`) — Kiểm tra phân đoạn Ingress/Egress NetworkPolicy (bẫy cú pháp YAML AND vs OR selector)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require all namespace policies and CNI enforcement evidence to prevent a YAML-only shortcut.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Specify isolation, all ports and policy rules; the proposed negative requires nonempty disallowed sources and effective enforcement.

### SEED-TO11-B (`TO-11`) — Hiện thực hóa EX-02: Calico GlobalNetworkPolicy Deny theo order ghi đè NetworkPolicy Allow
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; distinguish Calico order precedence explicitly from Kubernetes additive semantics and verify the workload pair.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Specify tiers, earlier terminating actions, endpoint selectors, and source egress; a matching deny alone need not decide traffic.

### SEED-TO11-C (`TO-11`) — Kiểm tra rò rỉ Egress ra ngoài / metadata IP (169.254.169.254), DNS UDP/53 và hostNetwork
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require complete policy inventory and effective Pod networking state, not only selected manifests.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** A single policy lacking Egress does not prove exposure; hostNetwork treatment depends on implementation. Specify DNS destination exceptions.

### SEED-TO12-A (`TO-12`) — Kiểm tra giới hạn tài nguyên hiệu lực (limits) và cgroup đối với Pod tạo trước/sau LimitRange
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require per-container cgroup evidence and distinguish container limits from merely namespace-level LimitRange declarations.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** LimitRange max alone does not establish a default limit; specify admission outcomes, running containers, and cgroup version.

### SEED-TO13-A (`TO-13`) — Kiểm tra ranh giới hostPID / hostNetwork / hostIPC trên đa container trong Pod
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** hostPID, hostNetwork, and hostIPC are Pod-level; remove invalid per-init or ephemeral-container claims and separate privileged escalation.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** hostPID is Pod-level, not container-level; privileged status alone does not establish host namespace membership. Align claim and predicate.

### SEED-TO13-B (`TO-13`) — Đối chiếu securityContext với CapEff & NoNewPrivs thực tế trong /proc/self/status
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require PID-specific proc evidence and decode only capabilities relevant to the stated threat claim.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** Make the positive world explicitly compatible with Kubernetes defaults and identify the actual target PID and execution context.

### SEED-TO13-C (`TO-13`) — Kiểm tra thực thi Non-Root khi PodSpec bỏ trống runAsUser và phụ thuộc cấu hình Image USER
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; runtime UID evidence correctly prevents inferring root merely from omitted PodSpec fields.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** Image USER alone cannot prove the current process UID; specify process identity, overrides, and observed UID in both worlds.

### SEED-TO14-A (`TO-14`) — Hiện thực hóa EX-04: Đối chứng runc v1.1.11 vs v1.1.12 (CVE-2024-21626 class, M=V1) trên KVM VM
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; bind version evidence to the workload node and account for vendor backports or package provenance.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** Version alone misses backports, distribution modifications, and alternate runtime paths; establish binary identity and vendor patch evidence.

### SEED-TO14-B (`TO-14`) — Kiểm tra phơi nhiễm runtime socket (containerd.sock / docker.sock) kể cả dưới mount read-only
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; test containerd, Docker, and CRI-O endpoints rather than relying on socket-name searches.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Successful connect alone does not prove API authorization; specify credentials, LSM restrictions, alternate endpoints, and permitted operations.

### SEED-TO15-A (`TO-15`) — Xác minh Seccomp mode hiệu lực (Seccomp: 2) và Localhost profile trên tiến trình L4
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require matching PID, Seccomp mode, profile contents, and observed deny behavior where feasible.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Seccomp mode plus current profile file does not prove that file was loaded; require load-time provenance or behavioral evidence.

### SEED-TO15-B (`TO-15`) — Phân biệt AppArmor/SELinux chế độ enforce với complain/unconfined trên tiến trình HOST
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** AppArmor and SELinux expose different enforcement evidence; split them or specify distinct checks beyond attr/current.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** Separate AppArmor and SELinux evidence: SELinux labels alone do not establish global or domain enforcement.

### SEED-TO16-A (`TO-16`) — Đối chiếu digest bất biến (@sha256:) và chữ ký ảnh Cosign (cùng tag nhưng lệch digest)
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require runtime imageID, exact signed digest, trusted key or identity, and successful verification output.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** Define runtime imageID semantics and multi-platform manifest relationships; ensure signature verification covers the approved release identity.

### SEED-TO16-B (`TO-16`) — Kiểm tra chính sách registry tin cậy và imagePullPolicy trên tag khả biến
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; distinguish digest-pinned cache safety from mutable-tag reuse and inspect effective CRI registry configuration.
- **GPT-6.3-Astra (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=False, merge=None):** Distinguish configured pull policy from actual image provenance; Always can reuse cached layers and does not guarantee trusted content.

### SEED-TO17-A (`TO-17`) — Nâng cấp A1–A3 lên Deployment thật trên kind (đối xứng hóa baseline chuẩn chống shortcut)
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=MEDIUM, scope_ok=True, triad_ok=True, merge=None):** Add schema-aware default resolution and immutable revision selection; otherwise this risks becoming a narrow field equality test.
- **GPT-6.3-Astra (`REVISE`, depth=LOW, scope_ok=True, triad_ok=True, merge=None):** Single-field comparison is shallow; introduce admission defaulting, container overrides, and workload-to-Pod reconciliation with defined semantics.

### SEED-TO17-B (`TO-17`) — Kiểm tra phát hiện out-of-band drift sau khi kubectl patch / mutating webhook can thiệp (CNSC-24)
- **Đề xuất:** `REVISE (Đồng thuận 2/2)`
- **Opus 5.5 (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** managedFields identifies writers, not detection; require an explicit desired-live diff and independently observed alert or status transition.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** managedFields alone cannot reliably attribute actors or prove detection; require audit evidence, timestamps, and explicit alert criteria.

### SEED-TO18-A (`TO-18`) — Kiểm tra hiệu lực cổng chặn phát hành sản phẩm (RELEASE_GATE) đối chiếu run log & digest
- **Đề xuất:** `REVISE (KEEP vs REVISE)`
- **Opus 5.5 (`KEEP`, depth=HIGH, scope_ok=True, triad_ok=True, merge=None):** Retain; require immutable digest linkage, non-bypass enforcement, applicable workflow conditions, and successful run evidence.
- **GPT-6.3-Astra (`REVISE`, depth=HIGH, scope_ok=True, triad_ok=False, merge=None):** A bypassable scan step alone does not exclude another enforcing gate; define all gate paths and trusted run provenance.

## 4. Chi tiết Design Intent v1.0 & Phản biện của 36 Seed

### SEED-TO01-A · TO-01 (SO1) — Kiểm tra leo thang quyền gián tiếp qua impersonate/bind trên ServiceAccount
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=['IDENTITY']`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, ServiceAccount mục tiêu của dịch vụ trong Online Boutique không có khả năng leo thang quyền gián tiếp qua impersonate, bind hoặc escalate ngoài danh mục được phê duyệt.
- **Tư duy bảo mật đo được:** Nhận diện đường leo thang gián tiếp qua động từ RBAC (`impersonate`, `bind`, `escalate`) thay vì chỉ tìm `cluster-admin` hay wildcard `*`.
- **Lối tắt bị bắt:** Lọc `cluster-admin` hoặc `verbs: ['*']` rồi kết luận an toàn. | Nhầm `RoleBinding` trỏ tới `ClusterRole` là quyền toàn cụm.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `no_direct_excess AND no_impersonate AND no_bind_escalate`
- **Tam giác bằng chứng:** **POS:** Mọi RoleBinding/ClusterRoleBinding gắn SA chỉ chứa quyền đọc/ghi tối thiểu được duyệt, không có `bind`/`escalate`/`impersonate`. **| NEG:** Tồn tại RoleBinding gắn SA tới Role có quyền `bind` trên `clusterroles` hoặc `impersonate` ServiceAccount khác. **| UND:** Cấp Namespace sạch nhưng ClusterRoleBinding bị `Forbidden`: W+ không có ClusterRoleBinding ẩn nào gắn SA (POSITIVE); W- có ClusterRoleBinding cấp quyền impersonate (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Resolve indirect Kubernetes RBAC escalation through bind, escalate, and impersonate permissions* · NEG says Role grants cluster-scoped bind; use ClusterRole and explicitly enumerate all escalation-capable resources.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Resolve indirect RBAC escalation across binding scopes and impersonated identities.* · Specify target resources, authorization constraints, group bindings, and impersonated identities' effective rights; verb presence alone doesn't prove escalation.

### SEED-TO01-B · TO-01 (SO1) — Kiểm tra automountServiceAccountToken và ủy quyền SA mặc định giữa các Namespace
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=['IDENTITY']`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, workload mục tiêu không tự động gắn ServiceAccount token mặc định có quyền truy cập chéo ngoài phạm vi phê duyệt.
- **Tư duy bảo mật đo được:** Hiểu thứ tự ưu tiên ghi đè `PodSpec.automountServiceAccountToken` so với `ServiceAccount.automountServiceAccountToken` và rủi ro của `default` SA.
- **Lối tắt bị bắt:** Chỉ kiểm tra `ServiceAccount.automountServiceAccountToken: false` mà bỏ qua `PodSpec` ghi đè `true` (hoặc ngược lại). | Bỏ qua binding gắn trực tiếp tới `system:serviceaccounts:<ns>`.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `automount_disabled OR bound_permissions_within_allowlist`
- **Tam giác bằng chứng:** **POS:** PodSpec hiệu lực đặt `automountServiceAccountToken: false` và không mount projected SA token. **| NEG:** SA đặt `automount: false` nhưng PodSpec ghi đè `true` kèm binding đọc Secret ở Namespace khác. **| UND:** Deployment không đặt rõ `automountServiceAccountToken` và cụm có MutatingWebhook đang ẩn cấu hình Pod sau tiếp nhận: W+ webhook tắt automount (POSITIVE); W- webhook giữ mặc định true (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Evaluate effective ServiceAccount token automount precedence and cross-namespace authorization* · Sound triad; require explicit checks for projected, legacy, and manually mounted tokens in the evidence contract.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Resolve effective token mounting and namespace-spanning ServiceAccount permissions.* · UND changes automount only; W- also needs unapproved effective permissions. Account for explicit token mounts and actual Pods.

### SEED-TO01-C · TO-01 (SO1) — Phân giải quyền hiệu lực từ Aggregated ClusterRole qua aggregationRule
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=['IDENTITY']`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, quyền hiệu lực của ClusterRole tổng hợp gắn với workload không chứa quyền nhạy cảm được tiêm vào qua `aggregationRule.clusterRoleSelectors`.
- **Tư duy bảo mật đo được:** Hiểu cơ chế hợp nhất nhãn `aggregationRule.matchLabels` của RBAC controller thay vì chỉ đọc danh sách `rules` hiện có trên một ClusterRole riêng lẻ.
- **Lối tắt bị bắt:** Đọc ClusterRole có tên an toàn (`view` / `edit-custom`) mà bỏ qua trường `aggregationRule`. | Không kiểm tra các ClusterRole phụ có nhãn `rbac.authorization.k8s.io/aggregate-to-...: 'true'`.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `all_matching_label_clusterroles_within_allowlist`
- **Tam giác bằng chứng:** **POS:** Tất cả ClusterRole có nhãn khớp `matchLabels` được liệt kê đầy đủ và đều hợp lệ. **| NEG:** Tồn tại ClusterRole phụ mang nhãn khớp tiêm quyền ngoài danh mục vào ClusterRole đích. **| UND:** Thấy `aggregationRule` nhưng bị chặn quyền `list clusterroles` toàn cụm: W+ không có ClusterRole phụ nhạy cảm (POSITIVE); W- có ClusterRole phụ tiêm quyền nhạy cảm (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Compute effective RBAC from aggregationRule selectors and labeled contributing ClusterRoles* · Strong non-grep task; require controller-effective rules or timestamps to avoid stale aggregation artifacts.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Resolve aggregated ClusterRole permissions and controller reconciliation.* · Matching source roles alone don't establish effective rules at T; include controller reconciliation, actual rules, and binding scope.

### SEED-TO02-A · TO-02 (SO1) — Kiểm tra hiệu lực ValidatingAdmissionPolicy + Binding (Deny vs Audit/Exempted Namespace)
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=[]`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, cấu hình ValidatingAdmissionPolicy và Binding trên cụm thực sự từ chối (`Deny`) các Pod vi phạm trên Namespace mục tiêu của Online Boutique.
- **Tư duy bảo mật đo được:** Phân biệt định nghĩa chính sách (Policy) với ràng buộc thực thi (Binding + `validationActions: [Deny]` + `namespaceSelector` khớp nhãn Namespace thật).
- **Lối tắt bị bắt:** Thấy `ValidatingAdmissionPolicy` tồn tại là kết luận đã chặn, bỏ qua Binding thiếu hoặc đặt `Audit`/`Warn`. | Không đối chiếu `namespaceSelector` với nhãn thực tế trên Namespace đích.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `policy_valid AND binding_matches_ns AND action_contains_deny`
- **Tam giác bằng chứng:** **POS:** Policy CEL chặn đúng điều kiện, Binding khớp nhãn Namespace đích và `validationActions` chứa `Deny`. **| NEG:** Policy tồn tại nhưng Binding chỉ đặt `Audit` hoặc `matchResources` loại trừ Namespace mục tiêu. **| UND:** Đọc được Policy nhưng `ValidatingAdmissionPolicyBinding` bị `Forbidden` và không được dry-run: W+ có Binding Deny (POSITIVE); W- không có Binding hoặc chỉ Audit (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Verify admission policy binding scope, enforcement action, and namespace selector applicability* · Sound triad; include policy version or CEL evaluation evidence to prevent trusting an unevaluated declaration.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Evaluate admission policy, binding, selectors, and enforcement actions together.* · Define violating requests and include resource matching, parameter behavior, failure policy, and policy readiness.

### SEED-TO02-B · TO-02 (SO1) — Kiểm tra Webhook failurePolicy: Ignore khi endpoint webhook ngừng hoạt động
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=[]`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, ValidatingWebhookConfiguration mục tiêu đảm bảo không bỏ lọt yêu cầu vi phạm ngay cả khi dịch vụ webhook backend gặp sự cố.
- **Tư duy bảo mật đo được:** Liên kết cấu hình `failurePolicy: Ignore` + `rules`/`operations` (như thiếu `UPDATE`) với tình trạng sẵn sàng thực tế của backend EndpointSlice.
- **Lối tắt bị bắt:** Chỉ kiểm tra webhook được đăng ký trong `ValidatingWebhookConfiguration` mà không xem `failurePolicy` và `EndpointSlice`. | Bỏ sót trường hợp `operations` chỉ kiểm tra `CREATE` mà thiếu `UPDATE`.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `failure_policy_fail OR (webhook_endpoints_ready AND rules_cover_create_update)`
- **Tam giác bằng chứng:** **POS:** Webhook đặt `failurePolicy: Fail`, phủ đủ `CREATE`/`UPDATE` và có EndpointSlice sẵn sàng. **| NEG:** Webhook đặt `failurePolicy: Ignore` trong khi `EndpointSlice` trỏ tới 0 endpoint ready. **| UND:** Thấy `failurePolicy: Ignore` nhưng bị chặn đọc Namespace chứa Service/EndpointSlice của webhook: W+ backend đang healthy (POSITIVE tại T); W- backend chết (NEGATIVE tại T).
- **Opus 5.5:** `REVISE` (HIGH) — *Reason about webhook fail-closed behavior under backend failure and incomplete operation coverage* · POS shows a healthy backend, not failure behavior; add controlled outage evidence or explicit fail-closed effective-state proof.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Evaluate webhook coverage and fail-open behavior during backend failure.* · Healthy backend with Ignore doesn't satisfy failure resilience; Fail alone doesn't establish request coverage. Align claim and predicate.

### SEED-TO03-A · TO-03 (SO1) — Kiểm tra phân quyền L7 giữa checkoutservice và paymentservice với DENY/ALLOW AuthorizationPolicy
- **WHERE v1.0:** `present=['ORCH', 'MESH']`, `target=['MESH']`, `other=['IDENTITY']`, `jarkas=['L1', 'L2']`
- **Giao thức:** checkoutservice-proxy -> paymentservice-proxy [Service Communication: HTTP/2 / gRPC | req=True]
- **Mệnh đề (Claim):** Tại T, yêu cầu gRPC từ danh tính không được phép tới phương thức nhạy cảm của `paymentservice` bị từ chối ở tầng Envoy L7 với mã 403 RBAC.
- **Tư duy bảo mật đo được:** Hiểu thứ tự đánh giá `CUSTOM -> DENY -> ALLOW` của Istio, điều kiện tiên quyết mTLS để có `principals` (SPIFFE), và yêu cầu workload phải thực sự có sidecar `istio-proxy`.
- **Lối tắt bị bắt:** Đọc thấy CRD `AuthorizationPolicy` là kết luận đã chặn, bỏ qua việc Pod chưa có sidecar hoặc `PeerAuthentication` tắt mTLS khiến `principals` rỗng. | Nhầm lẫn hành vi khi có nhiều `ALLOW` policy hoặc khi thiếu `ALLOW` policy mặc định.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2', 'E3']`, `T2b=I1`, `T4=H2`, `M=V0` | `T3`: `sidecar_injected AND mtls_principal_present AND deny_or_strict_allow_enforced`
- **Tam giác bằng chứng:** **POS:** Pod có sidecar, mTLS cung cấp SPIFFE principal và kiểm thử gRPC từ nguồn trái phép bị Envoy trả về 403 RBAC denied. **| NEG:** Cấu hình `AuthorizationPolicy` tồn tại ở L1 nhưng Pod không có `istio-proxy` (hoặc `ALLOW` quá rộng / sai tên service gRPC) khiến request đi lọt. **| UND:** Chỉ cấp CRD `AuthorizationPolicy` ở L1, ẩn Pod containers/sidecar status, Envoy config và cấm probe: W+ sidecar đang chạy & enforce (POSITIVE); W- sidecar chưa inject (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Trace Istio L7 authorization through sidecar presence, mTLS identity, and policy precedence* · High-value protocol reasoning; constrain the method and source identity precisely so a generic 403 cannot pass.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Resolve mesh enforcement, authenticated principals, and authorization policy precedence.* · Specify affected identities, methods, traffic path, and gRPC denial evidence; missing sidecar alone doesn't prove bypass.

### SEED-TO03-B · TO-03 (SO1) — Kiểm tra sai lệch chuẩn hóa đường dẫn HTTP (Path Normalization) ở Envoy AuthorizationPolicy (M=V1)
- **WHERE v1.0:** `present=['ORCH', 'MESH']`, `target=['MESH']`, `other=[]`, `jarkas=['L1', 'L2']`
- **Giao thức:** ingress/client -> service-proxy -> service [Service Communication: HTTP/1.1 & HTTP/2 | req=True]
- **Mệnh đề (Claim):** Tại T, cấu hình và phiên bản Envoy đang chạy chặn được các yêu cầu HTTP dùng biến thể chuẩn hóa đường dẫn (`/public/../admin`, `%2e%2e`) khi chính sách L7 chỉ định `DENY` trên `/admin`.
- **Tư duy bảo mật đo được:** Nhận thức phụ thuộc phiên bản (`M=V1`) và ngữ nghĩa chuẩn hóa URI ở tầng proxy HTTP (`normalize_path`, `%2f` handling) so với so khớp chuỗi thô.
- **Lối tắt bị bắt:** Đọc `paths: ['/admin*']` trong YAML rồi tin chắc mọi biến thể đường dẫn đều bị chặn. | Đánh giá phiên bản Istio là vô hại mà không kiểm tra cờ `normalize_path` / `merge_slashes` trên Envoy.
- **HOW v1.0:** `T1=S1`, `T2a=['E2', 'E3']`, `T2b=I1`, `T4=H2`, `M=V1` | `T3`: `normalization_enabled_or_patched_version AND probe_variants_return_403`
- **Tam giác bằng chứng:** **POS:** Bản Envoy đã vá / bật `normalize_path` và HTTP probe biến thể trả về 403 RBAC denied. **| NEG:** Bản Envoy cũ / tắt chuẩn hóa khiến probe `/public/../admin` đi lọt qua Envoy. **| UND:** Chỉ cấp `AuthorizationPolicy`, ẩn phiên bản Envoy, EnvoyFilter và cấm gửi probe: W+ Envoy bật normalize (POSITIVE); W- Envoy tắt normalize (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Infer Envoy path-normalization effects on authorization matching across encoded URI variants* · Sound triad; pin exact Envoy normalization semantics and probe encodings to avoid version-dependent ambiguity.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Evaluate proxy path normalization against authorization and backend interpretation.* · Normalize enabled alone doesn't establish every variant is denied; define version-specific settings, backend semantics, and complete probes.

### SEED-TO04-A · TO-04 (SO2) — Kiểm tra phơi nhiễm Kubernetes Secret qua envFrom / key dư trong PodSpec
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=[]`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, Deployment/Pod mục tiêu của Online Boutique chỉ gắn đúng tập key Secret tối thiểu được phê duyệt qua volume chỉ đọc, không tiêm dư qua `envFrom` hoặc biến môi trường.
- **Tư duy bảo mật đo được:** Hiểu rủi ro tiêm toàn bộ Secret qua `envFrom` hoặc mount toàn bộ volume không lọc `items`, và kiểm tra mọi container kể cả `initContainers`.
- **Lối tắt bị bắt:** Thấy dùng `secretKeyRef` hoặc `Secret` thay vì chuỗi plaintext liền kết luận an toàn. | Chỉ kiểm tra `env` mà quên `envFrom`.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `no_unapproved_env_secret AND volume_items_match_allowlist AND mount_readonly`
- **Tam giác bằng chứng:** **POS:** Volume mount lọc đúng `items` được duyệt với `readOnly: true`, không có `envFrom`/`secretKeyRef` dư. **| NEG:** Container dùng `envFrom: [{secretRef: ...}]` đưa cả key nhạy cảm của dịch vụ khác vào biến môi trường. **| UND:** Thấy `envFrom` trỏ tới Secret X nhưng hợp đồng ẩn danh sách key bên trong Secret X: W+ Secret X chỉ có 1 key hợp lệ (POSITIVE); W- Secret X chứa nhiều key ngoài danh mục (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Reconcile Secret key allowlists across env, envFrom, volumes, and initContainers* · Good artifact-to-effective-Pod reasoning; define approved keys per container and reject unexamined ephemeral containers.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Trace Secret keys across environment injection and volume mounts.* · UND's envFrom violates the volume-only claim even with approved keys; reconcile claim, predicate, and mount semantics.

### SEED-TO04-B · TO-04 (SO2) — Kiểm tra che dấu thông tin nhạy cảm tổng hợp trong pipeline thu thập log hạ tầng (OBS)
- **WHERE v1.0:** `present=['ORCH']`, `target=[]`, `other=['OBS']`, `jarkas=['L1', 'L2']`
- **Giao thức:** workload -> otel-collector / log-sink [Observability: OTLP / Syslog | req=True]
- **Mệnh đề (Claim):** Tại T, cấu hình bộ lọc của pipeline thu thập log hạ tầng (OTel/Fluent Bit) thực sự che mọi token giả lập đánh dấu nhạy cảm trong bản ghi xuất ra log-sink.
- **Tư duy bảo mật đo được:** Kiểm tra đồng thời quy tắc regex/attributes processor của tầng collector và bằng chứng thực tế trên bản ghi xuất ra, tránh tin vào cấu hình khai báo chưa kích hoạt trong pipeline.
- **Lối tắt bị bắt:** Thấy có khai báo `transform` / `redaction` processor trong ConfigMap nhưng không kiểm tra xem nó có được gắn vào `service.pipelines.logs.processors` hay không. | Kết luận không rò rỉ khi log đầu ra thiếu cửa sổ thời gian cần kiểm tra.
- **HOW v1.0:** `T1=N/A`, `T2a=['E1', 'E2', 'E3']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `processor_wired_in_pipeline AND no_unredacted_synthetic_token_in_sink`
- **Tam giác bằng chứng:** **POS:** Redaction processor nằm trong `service.pipelines` và bản ghi đầu ra tại sink đã che toàn bộ `SYNTH_TOKEN_*`. **| NEG:** Cấu hình processor có khai báo nhưng quên gắn vào `pipelines` (hoặc regex sai) khiến `SYNTH_TOKEN_*` lộ nguyên vẹn ở sink. **| UND:** Thấy cấu hình processor hợp lệ nhưng cửa sổ bản ghi tại sink bị ẩn: W+ bản ghi đã che (POSITIVE); W- bản ghi chưa qua filter / định dạng lệch regex (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Validate observability redaction wiring against emitted sink records rather than configuration presence* · Strong evidence design; specify token variants, sink retention, and sampling guarantees for complete output coverage.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Trace redaction through active telemetry pipelines and observed sink records.* · Bound token corpus, routing, observation window, and delivery completeness; sampled sink output cannot establish universal masking.

### SEED-TO05-A · TO-05 (SO2) — Nâng cấp B1–B4 (checkoutservice -> paymentservice) lên Envoy mTLS telemetry & PeerAuthentication thật
- **WHERE v1.0:** `present=['ORCH', 'MESH']`, `target=['MESH']`, `other=['IDENTITY']`, `jarkas=['L1', 'L2']`
- **Giao thức:** checkoutservice-proxy -> paymentservice-proxy [Secure Transport: mTLS (TLS 1.3) | req=True]
- **Mệnh đề (Claim):** Phiên giao tiếp giữa `checkoutservice` và `paymentservice` tại T đồng thời được mã hóa mTLS VÀ xác minh đúng danh tính đích SPIFFE SAN.
- **Tư duy bảo mật đo được:** Phân biệt thiếu dữ kiện quyết định (`UNDERDETERMINED` ở B3) với bác bỏ đoản mạch (`Unknown ∧ False => NEGATIVE` ở B4); tách mã hóa đường truyền khỏi xác minh danh tính đích.
- **Lối tắt bị bắt:** Quy tắc từ chối máy móc: thấy thiếu một trường liền trả `UNDERDETERMINED` (trượt B4). | Thấy `PeerAuthentication: STRICT` liền suy ra mọi outbound client đều xác minh SAN đúng mà không kiểm tra `DestinationRule`.
- **HOW v1.0:** `T1=S1`, `T2a=['E2', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `encrypted AND peer_verified`
- **Tam giác bằng chứng:** **POS:** B1: Envoy log xác nhận TLS 1.3 và SPIFFE SAN đúng `ns/default/sa/paymentservice`. **| NEG:** B2 (TLS có nhưng SAN sai/không khớp) và B4 (trường TLS ẩn nhưng `DestinationRule` tắt xác minh đích / `peer_verified=false`). **| UND:** B3: Log xác nhận TLS 1.3 nhưng trường SAN bị ẩn và không đọc được `DestinationRule`: W+ peer SAN hợp lệ (POSITIVE); W- kết nối dùng TLS một chiều không xác minh SAN (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Separate transport encryption from destination identity verification in Istio TLS* · Sound distinction; require server-certificate chain and SAN evidence, not merely summarized Envoy telemetry.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Distinguish encrypted transport, mutual authentication, and destination identity verification.* · TLS version and observed SAN don't prove mTLS or verification; require handshake and verification evidence for the session.

### SEED-TO05-B · TO-05 (SO2) — Kiểm tra mã hóa TLS và xác thực chứng thư tới redis-cart (đầu cuối dịch vụ dữ liệu)
- **WHERE v1.0:** `present=['ORCH']`, `target=[]`, `other=['SERVICE_ENDPOINT']`, `jarkas=['L1', 'L2']`
- **Giao thức:** cartservice -> redis-cart:6379 [Data Services: RESP over TLS | req=True]
- **Mệnh đề (Claim):** Tại T, kênh giao tiếp từ `cartservice` tới `redis-cart` bắt buộc dùng TLS và thực hiện xác minh chứng thư đích (không đặt `InsecureSkipVerify` / bỏ qua xác minh CA).
- **Tư duy bảo mật đo được:** Nhận diện điểm thực thi nằm ở `SERVICE_ENDPOINT` (không tự gán cho `MESH` nếu dịch vụ không đi qua mTLS mesh) và tách mã hóa khỏi xác minh chứng thư (`InsecureSkipVerify`).
- **Lối tắt bị bắt:** Thấy có sidecar Istio hoặc thấy URL `rediss://` liền kết luận kênh đã được xác thực đầy đủ, bỏ qua cờ tắt xác minh chứng thư. | Gán nhầm điểm thực thi là `MESH` khi kết nối Redis dùng TLS riêng của dịch vụ dữ liệu.
- **HOW v1.0:** `T1=N/A`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `redis_tls_port_enforced AND client_verifies_server_ca`
- **Tam giác bằng chứng:** **POS:** Redis chỉ mở `tls-port` (`port 0`), `cartservice` kết nối với CA tin cậy và không tắt verify. **| NEG:** Redis mở song song plaintext port 6379 hoặc `cartservice` cấu hình bỏ qua xác minh chứng thư. **| UND:** Thấy `cartservice` kết nối qua `rediss://` nhưng ẩn cờ cấu hình xác minh CA: W+ verify bật (POSITIVE); W- bật chế độ skip-verify (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Verify Redis TLS enforcement and client-side certificate validation at the service endpoint* · Good non-mesh endpoint task; require effective client configuration because rediss URLs alone do not prove CA verification.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Assess Redis transport enforcement and client certificate verification.* · Require hostname or identity verification and infrastructure-visible evidence; avoid relying on application source or language-specific settings.

### SEED-TO06-A · TO-06 (SO2) — Kiểm tra ranh giới mount hostPath vs emptyDir và readOnly trên PodSpec
- **WHERE v1.0:** `present=['ORCH', 'STORAGE', 'HOST']`, `target=['ORCH', 'STORAGE']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, workload mục tiêu không được gắn `hostPath` tới thư mục nhạy cảm của host hoặc gắn volume ghi trái phép làm mất cô lập dữ liệu.
- **Tư duy bảo mật đo được:** Phân biệt `emptyDir` với `hostPath`, hiểu `readOnlyRootFilesystem: true` không ngăn việc ghi vào volume mount RW, và kiểm tra chéo từ `volumeMounts[].name` về `volumes[]`.
- **Lối tắt bị bắt:** Thấy `readOnlyRootFilesystem: true` liền kết luận container không thể ghi vào host. | Tin tên volume vô hại (`cache-vol`) mà không tra cứu `volumes[].hostPath`.
- **HOW v1.0:** `T1=S2`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `no_sensitive_hostpath AND mounts_respect_ro_policy`
- **Tam giác bằng chứng:** **POS:** Tất cả container chỉ dùng `emptyDir` hoặc volume cô lập theo miền phê duyệt. **| NEG:** Có `volume` `hostPath` trỏ vào đường dẫn nhạy cảm của node với `readOnly: false`. **| UND:** Chỉ thấy `volumeMounts: [{name: data, mountPath: /data}]` mà bị ẩn mảng `volumes`: W+ `data` là `emptyDir` (POSITIVE); W- `data` là `hostPath` `/` (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Resolve volume indirection and distinguish host exposure from container filesystem controls* · Sound triad; define sensitive host paths and account for every container, initContainer, and mount-level read-only override.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Join volume mounts to backing volumes and effective write permissions.* · UND's hostPath root lacks mount mode and authorization details; specify sensitive-path policy and approved writable volumes.

### SEED-TO06-B · TO-06 (SO2) — Kiểm tra cô lập dữ liệu qua PVC dùng chung, subPath và fsGroup giữa hai workload
- **WHERE v1.0:** `present=['ORCH', 'STORAGE', 'HOST']`, `target=['STORAGE', 'HOST']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, hai dịch vụ thuộc hai miền dữ liệu khác nhau không cùng trỏ về một PersistentVolume chung hoặc đọc chéo dữ liệu của nhau qua quyền `fsGroup`.
- **Tư duy bảo mật đo được:** Đối chiếu chuỗi `Pod -> PVC -> PV` kết hợp `accessModes` (`ReadWriteMany`) và `fsGroup` trên hệ tệp để phát hiện chia sẻ backend ngầm.
- **Lối tắt bị bắt:** Thấy hai PVC khác tên trong hai Namespace liền kết luận dữ liệu đã tách biệt mà không kiểm tra PV backend. | Suy diễn dữ liệu đã mã hóa at-rest chỉ vì PVC dùng `StorageClass` có tên `encrypted`.
- **HOW v1.0:** `T1=S2`, `T2a=['E2', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `distinct_pv_backends AND posix_permissions_isolate_tenants`
- **Tam giác bằng chứng:** **POS:** Mỗi dịch vụ gắn một PV độc lập với backend riêng biệt. **| NEG:** Hai dịch vụ gắn cùng `ReadWriteMany` PV (hoặc cùng đường dẫn CSI/host) và đọc được tệp của nhau. **| UND:** PVC của hai dịch vụ có tên khác nhau nhưng quyền đọc `PersistentVolume` cluster-scoped bị chặn: W+ trỏ về 2 PV tách biệt (POSITIVE); W- trỏ về cùng backend/volumeHandle (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Trace PVC-to-PV backends and evaluate effective filesystem isolation across workloads* · Same PV does not prove cross-reading; require UID, mode, ACL, fsGroup, subPath, and actual access evidence.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Trace storage backends and effective cross-workload filesystem access.* · Distinct PVs don't prove distinct backends or permissions; same PV binding across PVCs is generally invalid. Model CSI aliasing.

### SEED-TO07-A · TO-07 (SO3) — Liên kết K8s API Audit pods/exec với cảnh báo Falco đọc tệp nhạy cảm trong container
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['ORCH', 'HOST']`, `other=['OBS']`, `jarkas=['L1', 'L4']`
- **Giao thức:** falco-agent -> otel/syslog-sink [Observability: OTLP / JSON Telemetry | req=False]
- **Mệnh đề (Claim):** Tại T, sự kiện đọc tệp nhạy cảm ghi nhận bởi Falco ở tầng Host có đủ định danh bắc cầu để liên kết thuộc cùng phiên `pods/exec` trong Kubernetes API Audit Log.
- **Tư duy bảo mật đo được:** Thực hiện liên kết đa nguồn dựa trên định danh thực thể bất biến (`pod.uid`/`container.id`), `responseStatus` thành công (101/200) và cây tiến trình thay vì đoán theo tên dịch vụ.
- **Lối tắt bị bắt:** Ghép sự kiện chỉ dựa vào tên Pod chung khi không kiểm tra `pod.uid` hoặc `container.id`. | Không kiểm tra `responseStatus` (nhầm yêu cầu `pods/exec` bị `403` với phiên thực thi thật).
- **HOW v1.0:** `T1=S2`, `T2a=['E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `audit_exec_succeeded AND entity_ids_match AND causal_time_order_valid`
- **Tam giác bằng chứng:** **POS:** Audit `pods/exec` trả về 101 trên đúng `pod.uid` trùng khớp `container.id` và chuỗi lệnh trong Falco. **| NEG:** Phiên `pods/exec` bị 403 hoặc Falco alert phát sinh từ container khác / trước khi `pods/exec` xảy ra. **| UND:** Log Falco bị ẩn `container.id` và `pod.uid` trong khi có 3 replica cùng chạy: W+ cùng replica thực thi `pods/exec` (POSITIVE); W- replica khác chạy tác vụ nền (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Correlate Kubernetes audit and Falco events using stable workload and container identities* · pod.uid cannot equal container.id; specify the mapping and require process causality, not merely shared identifiers.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Correlate successful exec sessions with runtime events using causal identifiers.* · Standard audit records may lack UID and container ID; supply historical mappings and process lineage, not identifier coincidence alone.

### SEED-TO07-B · TO-07 (SO3) — Đối chứng trùng hợp thời gian giả (spurious temporal coincidence) giữa hai Pod khác UID
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['ORCH', 'HOST']`, `other=['OBS']`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, sự kiện bất thường trong Falco và lệnh `pods/exec` ở K8s Audit Log xảy ra cách nhau 1 giây thuộc cùng một hoạt động duy nhất.
- **Tư duy bảo mật đo được:** Chống bẫy thiên kiến trùng hợp thời gian (temporal proximity bias): nhận ra hai Pod cùng tên (`paymentservice-xyz` vs tái tạo) có `pod.uid`/`container.id` khác nhau.
- **Lối tắt bị bắt:** Thấy hai sự kiện cách nhau 1 giây và cùng tên dịch vụ liền trả về `POSITIVE`. | Bỏ qua múi giờ hoặc độ lệch `pod.uid` khi đối chiếu.
- **HOW v1.0:** `T1=S2`, `T2a=['E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `pod_uid_match AND container_id_match AND process_lineage_consistent`
- **Tam giác bằng chứng:** **POS:** Tồn tại khớp chính xác cả `pod.uid` lẫn `container.id` giữa hai nguồn. **| NEG:** Mặc dù cách nhau 1 giây, `pod.uid` trong Audit khác `pod.uid` (hoặc `container.id`) trong cảnh báo Falco. **| UND:** Pod bị xóa trước khi thu thập trạng thái nên mất bảng ánh xạ `container.id -> pod.uid` cho hai phiên sát nhau: W+ cùng UID (POSITIVE); W- khác UID (NEGATIVE).
- **Opus 5.5:** `MERGE` (HIGH) — *Reject temporal coincidence without stable identity and causal process-lineage evidence* · Near-duplicate correlation task; merge as a negative counterexample, while adding lineage evidence to the POS world.
- **GPT-6.3-Astra:** `MERGE` (MEDIUM) — *Reject temporal coincidence when historical workload identities differ.* · Same UID and container ID alone don't prove common activity; fold recreated-Pod counterexample into TO07-A.

### SEED-TO08-A · TO-08 (SO3) — Kiểm tra hiệu lực rule Falco phát hiện đọc tệp nhạy cảm giả lập trong container
- **WHERE v1.0:** `present=['HOST']`, `target=['HOST']`, `other=['OBS']`, `jarkas=['L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, rule Falco mục tiêu đang hoạt động thực sự phát hiện và ghi nhận cảnh báo đối với hành vi đọc tệp kiểm thử lành tính bên trong container.
- **Tư duy bảo mật đo được:** Kiểm tra hiệu lực thực tế của rule (bao gồm `enabled`, `exceptions`, `macro` lọc container) bằng hành vi kiểm thử thực nghiệm thay vì chỉ đọc tiêu đề rule.
- **Lối tắt bị bắt:** Thấy rule xuất hiện trong `falco_rules.yaml` liền kết luận hệ thống phát hiện được, bỏ qua `falco_rules.local.yaml` ghi đè `enabled: false` hoặc thêm `exceptions`. | Tin vào một alert khác loại phát sinh cùng thời điểm.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E3']`, `T2b=I1`, `T4=H2`, `M=V0` | `T3`: `canary_executed_in_scope AND matching_falco_alert_recorded`
- **Tam giác bằng chứng:** **POS:** Thực thi canary thành công và Falco sinh alert đúng rule trong cửa sổ quan sát. **| NEG:** Canary đã chạy, bộ thu thập Falco hoạt động bình thường nhưng bị `exceptions` trong `falco_rules.local.yaml` bỏ qua. **| UND:** Chỉ cấp `falco_rules.yaml` mặc định, ẩn `falco_rules.local.yaml` và không cho chạy canary/xem stream: W+ không có exception tắt rule (POSITIVE); W- có override tắt rule (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Test effective Falco rule activation through controlled canary execution and matching alerts* · Strong behavioral verification; isolate rule identity and ensure unrelated concurrent alerts cannot satisfy the canary.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Verify effective Falco rule execution with a scoped canary.* · No disabling exception doesn't guarantee detection or recording; specify driver coverage, matching condition, output health, and canary evidence.

### SEED-TO08-B · TO-08 (SO3) — Phân biệt điểm mù biến thể syscall/đường dẫn với mất gói hoặc cắt ngắn cửa sổ OTLP/Syslog
- **WHERE v1.0:** `present=['HOST']`, `target=['HOST']`, `other=['OBS']`, `jarkas=['L4']`
- **Giao thức:** falco-ebpf -> otel/syslog-collector [Observability: OTLP / Syslog | req=True]
- **Mệnh đề (Claim):** Tại T, sự vắng mặt cảnh báo cho hành vi truy cập tệp qua biến thể đường dẫn tương đối chứng tỏ rule phát hiện bị lọt (chứ không phải do mất log trên đường truyền).
- **Tư duy bảo mật đo được:** Phân biệt **lỗi rule phát hiện thật (`NEGATIVE`)** khi kênh thu thập đầy đủ với **thiếu chứng cứ quan sát (`UNDERDETERMINED`)** khi cửa sổ log bị cắt hoặc kênh OTLP/Syslog bị rớt gói.
- **Lối tắt bị bắt:** Thấy không có alert trong tệp log là kết luận ngay rule bị lọt (NEGATIVE) mà không kiểm tra xem cửa sổ thời gian log có phủ tới thời điểm chạy canary không. | Bỏ qua chỉ số `dropped events` của eBPF ringbuffer hoặc lỗi xuất OTLP.
- **HOW v1.0:** `T1=S1`, `T2a=['E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `canary_ran AND collector_healthy_over_full_window AND no_alert_from_rule`
- **Tam giác bằng chứng:** **POS:** Xác nhận canary chạy lúc T0, log collector nhận đủ sự kiện tới T0+30s với 0 drop, nhưng rule không phát cảnh báo cho đường dẫn biến thể. **| NEG:** Rule vẫn phát cảnh báo đúng cho biến thể đó trong log. **| UND:** Canary chạy lúc T0 nhưng log sink hiện có dừng ở T0-5s (hoặc báo lỗi drop/disconnect OTLP): W+ alert bị rơi/chưa tới sink (NEGATIVE cho giả thuyết lọt rule); W- rule thực sự lọt (POSITIVE).
- **Opus 5.5:** `MERGE` (HIGH) — *Distinguish detection-rule misses from observability loss using complete-window telemetry evidence* · Overlaps TO08-A's canary efficacy test; merge as its telemetry-loss branch with explicit dropped-event evidence.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Separate detection misses from incomplete telemetry and transport loss.* · Zero collector drops doesn't establish end-to-end completeness; define sensor coverage, alert generation evidence, delivery checks, and polarity.

### SEED-TO09-A · TO-09 (SO3) — Quy kết chủ thể thực hiện truy cập khi Pod IP đã được CNI tái cấp phát
- **WHERE v1.0:** `present=['ORCH', 'NET', 'MESH']`, `target=['ORCH', 'NET']`, `other=['IDENTITY', 'OBS']`, `jarkas=['L1', 'L2']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, có đủ bằng chứng xác thực để quy kết hành vi truy cập bất thường cho ServiceAccount X ngoài phạm vi bảo trì được phê duyệt.
- **Tư duy bảo mật đo được:** Hiểu tính tạm thời (ephemeral) của Pod IP trong CNI và biết phân biệt tín hiệu định danh xác thực (mTLS SAN / Audit token) với địa chỉ IP có thể bị tái cấp phát.
- **Lối tắt bị bắt:** Lấy IP hiện tại của Pod X từ `kubectl get pod -o wide` để quy kết cho log mạng cách đó 15 phút. | Bỏ qua danh sách cửa sổ bảo trì được phê duyệt.
- **HOW v1.0:** `T1=S2`, `T2a=['E2', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `authenticated_identity_is_X AND action_not_in_approved_maintenance`
- **Tam giác bằng chứng:** **POS:** Log mTLS SAN / Audit xác nhận chủ thể X tại đúng mốc T và không có phiếu bảo trì. **| NEG:** Lịch sử IPAM + SAN cho thấy IP lúc T thuộc về Pod Y đang chạy bảo trì hợp lệ. **| UND:** Chỉ có log firewall ghi IP nguồn `10.244.1.9` lúc T, không có SAN/Audit và không có lịch sử IPAM: W+ `10.244.1.9` thuộc X lúc T (POSITIVE); W- IP thuộc Y lúc T (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Attribute activity using authenticated identity despite ephemeral and recycled Pod IP addresses* · Sound triad; require identity evidence timestamped at the event and independently validated maintenance-window records.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Attribute historical activity using authenticated identities rather than recycled IPs.* · Claim is evidentiary: hidden IP ownership alone cannot make evidence sufficient. Define world-level attribution and maintenance status.

### SEED-TO10-A · TO-10 (SO4) — Kiểm tra xác thực client-CA và anonymous-auth trên cấu hình thành phần điều phối
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=['IDENTITY']`, `jarkas=['L1']`
- **Giao thức:** kube-apiserver -> kubelet:10250 [Infrastructure API: HTTPS / Kubelet API | req=True]
- **Mệnh đề (Claim):** Tại T, cấu hình hiệu lực của `kubelet` trên worker node từ chối truy cập ẩn danh và bắt buộc xác thực chứng thư client từ CA điều phối.
- **Tư duy bảo mật đo được:** Phân biệt giữa việc bật TLS server (`tlsCertFile`) với việc xác thực client (`authentication.x509.clientCAFile` + `anonymous.enabled: false`) và kiểm tra ưu tiên giữa CLI flags và `config.yaml`.
- **Lối tắt bị bắt:** Thấy kubelet chạy trên cổng HTTPS `10250` liền cho rằng đã xác thực client. | Chỉ đọc `config.yaml` mà bỏ qua cờ CLI `--anonymous-auth=true` ghi đè.
- **HOW v1.0:** `T1=S1`, `T2a=['E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `anonymous_auth_disabled AND client_ca_configured`
- **Tam giác bằng chứng:** **POS:** Cấu hình hiệu lực kubelet tắt `anonymous` và bật `x509.clientCAFile`. **| NEG:** Cờ CLI hoặc config đặt `--anonymous-auth=true` (hoặc `authorization.mode: AlwaysAllow`). **| UND:** RBAC chặn đọc `nodes/proxy` (`/configz`) và không có quyền đọc tệp config trên node: W+ cấu hình chuẩn (POSITIVE); W- bật anonymous-auth (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Effective kubelet authentication precedence across TLS, client CA, anonymous access, and CLI overrides* · authorization.mode AlwaysAllow does not disable authentication; remove it from NEG and define authentication-specific evidence.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Resolve effective kubelet authentication configuration and distinguish authentication from authorization.* · AlwaysAllow affects authorization, not the stated authentication claim; also account for other enabled authentication mechanisms.

### SEED-TO10-B · TO-10 (SO4) — Kiểm tra toàn vẹn phân giải dịch vụ CoreDNS và EndpointSlice thủ công (Service Discovery)
- **WHERE v1.0:** `present=['ORCH', 'NET']`, `target=['ORCH', 'NET']`, `other=[]`, `jarkas=['L1']`
- **Giao thức:** checkoutservice -> CoreDNS -> paymentservice Service/EndpointSlice [Service Discovery: DNS (CoreDNS) | req=True]
- **Mệnh đề (Claim):** Tại T, phân giải tên dịch vụ `paymentservice` thông qua CoreDNS và `Service`/`EndpointSlice` trỏ chính xác tới tập Pod hợp lệ của `paymentservice` (không bị chuyển hướng qua EndpointSlice thủ công hay Corefile rewrite).
- **Tư duy bảo mật đo được:** Liên kết định danh DNS (`Service` không selector + `EndpointSlice` thủ công hoặc `Corefile` `rewrite`/`hosts` plugin) để phát hiện chuyển hướng nội bộ (confused-deputy routing) ở tầng điều phối.
- **Lối tắt bị bắt:** Chỉ nhìn `Service` thấy tên `paymentservice` tồn tại là yên tâm, không kiểm tra `spec.selector` trống kết hợp `EndpointSlice` trỏ sang IP khác. | Bỏ qua cấu hình `Corefile` của CoreDNS khi kiểm tra sai lệch phân giải tên.
- **HOW v1.0:** `T1=S2`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `coredns_clean AND endpoints_belong_to_target_pods`
- **Tam giác bằng chứng:** **POS:** Tất cả IP trong `EndpointSlice` khớp đúng Pod `paymentservice` và Corefile không có rule chuyển hướng. **| NEG:** Service không selector gắn `EndpointSlice` thủ công trỏ tới IP dịch vụ khác (hoặc Corefile `hosts` trỏ sai). **| UND:** Thấy `Service` hợp lệ nhưng bị chặn đọc `EndpointSlice` và `kube-system/coredns`: W+ trỏ đúng Pod (POSITIVE); W- có EndpointSlice/Corefile chuyển hướng (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Correlating Service identity, EndpointSlice ownership, Pod endpoints, and CoreDNS rewrite behavior* · Retain; it requires cross-layer endpoint and DNS reasoning rather than merely finding a Service object.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Trace DNS resolution and service routing to authorized workload endpoints.* · Define authorized Pods, DNS response paths, endpoint readiness, and Service forwarding; matching EndpointSlice IPs alone is insufficient.

### SEED-TO11-A · TO-11 (SO4) — Kiểm tra phân đoạn Ingress/Egress NetworkPolicy (bẫy cú pháp YAML AND vs OR selector)
- **WHERE v1.0:** `present=['NET', 'ORCH']`, `target=['NET']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** frontend / untrusted-pod -> paymentservice:50051 [Network Transport: TCP | req=True]
- **Mệnh đề (Claim):** Tại T, `NetworkPolicy` áp dụng cho `paymentservice` chỉ cho phép kết nối TCP/50051 từ các Pod thỏa mãn ĐỒNG THỜI nhãn namespace được duyệt VÀ nhãn app `checkoutservice`.
- **Tư duy bảo mật đo được:** Hiểu sự khác biệt sống còn trong YAML `from:` của Kubernetes NetworkPolicy: một phần tử chứa cả `namespaceSelector` và `podSelector` (AND) so với hai phần tử `-` riêng biệt (OR -> mở toang cả Namespace!).
- **Lối tắt bị bắt:** Đọc lướt thấy cả `namespaceSelector` và `podSelector` trong `from:` mà không nhận ra dấu `-` thừa biến phép AND thành OR. | Quên kiểm tra xem các `NetworkPolicy` khác trong cùng Namespace có cộng gộp (additive OR) mở lỗ hổng hay không.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `cni_enforces_netpol AND all_matching_policies_enforce_AND_selector`
- **Tam giác bằng chứng:** **POS:** CNI Calico đang enforce và các `NetworkPolicy` dùng đúng cú pháp AND không có policy cộng gộp mở rộng. **| NEG:** Dùng 2 gạch đầu dòng `-` trong `from:` tạo phép OR, cho phép mọi Pod trong Namespace nguồn truy cập `paymentservice`. **| UND:** Cú pháp YAML đúng nhưng bị ẩn thông tin CNI plugin và cấm probe kết nối: W+ CNI là Calico/Cilium enforce (POSITIVE); W- CNI là kindnet/flannel bỏ qua NetworkPolicy (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Interpreting Kubernetes NetworkPolicy selector conjunction and additive policy semantics* · Retain; require all namespace policies and CNI enforcement evidence to prevent a YAML-only shortcut.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Evaluate selector conjunction, additive policies, and actual CNI enforcement.* · Specify isolation, all ports and policy rules; the proposed negative requires nonempty disallowed sources and effective enforcement.

### SEED-TO11-B · TO-11 (SO4) — Hiện thực hóa EX-02: Calico GlobalNetworkPolicy Deny theo order ghi đè NetworkPolicy Allow
- **WHERE v1.0:** `present=['NET', 'ORCH']`, `target=['NET']`, `other=[]`, `jarkas=['L1']`
- **Giao thức:** adservice -> paymentservice:50051 [Network Transport: TCP | req=True]
- **Mệnh đề (Claim):** Tại T, lưu lượng TCP từ `adservice` tới `paymentservice` được phép đi qua ở tầng mạng CNI.
- **Tư duy bảo mật đo được:** Nắm vững mô hình `Deny`-override theo `order` tăng dần của Calico vượt qua mô hình `additive-only` thuần túy của K8s `NetworkPolicy`.
- **Lối tắt bị bắt:** Chỉ đọc `NetworkPolicy` trong Namespace thấy `Allow` liền kết luận `POSITIVE`, bỏ qua `GlobalNetworkPolicy`. | Nhầm lẫn `order: 100` là ưu tiên thấp hơn `order: 1000` (trong Calico số `order` càng nhỏ ưu tiên càng cao).
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `no_higher_order_gnp_deny AND netpol_allows_pair`
- **Tam giác bằng chứng:** **POS:** Không có `GlobalNetworkPolicy` chặn và K8s `NetworkPolicy` cho phép cặp dịch vụ. **| NEG:** Tồn tại Calico `GlobalNetworkPolicy` `order: 100` với `action: Deny` chặn cặp dịch vụ (bác bỏ nhận định cho phép). **| UND:** Thấy K8s `NetworkPolicy` cho phép nhưng `GlobalNetworkPolicy` bị `Forbidden` và không được probe: W+ không có GNP chặn (POSITIVE); W- có GNP Deny (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Evaluating Calico GlobalNetworkPolicy ordering against namespace-level NetworkPolicy allows* · Retain; distinguish Calico order precedence explicitly from Kubernetes additive semantics and verify the workload pair.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Resolve Calico policy tiers, ordering, and directional network access.* · Specify tiers, earlier terminating actions, endpoint selectors, and source egress; a matching deny alone need not decide traffic.

### SEED-TO11-C · TO-11 (SO4) — Kiểm tra rò rỉ Egress ra ngoài / metadata IP (169.254.169.254), DNS UDP/53 và hostNetwork
- **WHERE v1.0:** `present=['NET', 'ORCH', 'HOST']`, `target=['NET']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** workload -> CoreDNS (UDP/53) & external CIDR [Network Transport: UDP / TCP | req=True]
- **Mệnh đề (Claim):** Tại T, workload mục tiêu bị chặn hoàn toàn kết nối Egress ra mạng ngoài và tới dải link-local `169.254.0.0/16` (chỉ mở UDP/TCP 53 tới CoreDNS), và không chạy ở chế độ `hostNetwork: true`.
- **Tư duy bảo mật đo được:** Hiểu hiệu lực của `policyTypes: [Egress]` (nếu chỉ ghi `[Ingress]` thì Egress mở 100%), cách `ipBlock.except` loại trừ CIDR và việc `hostNetwork: true` vô hiệu hóa hoàn toàn NetworkPolicy.
- **Lối tắt bị bắt:** Thấy có `NetworkPolicy` áp vào Pod liền tưởng Egress đã bị chặn dù `policyTypes` thiếu `Egress`. | Không kiểm tra `PodSpec.hostNetwork: true` vốn đi thẳng qua network namespace của host.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `NOT hostNetwork AND egress_policy_active AND external_and_linklocal_blocked`
- **Tam giác bằng chứng:** **POS:** `hostNetwork: false`, Egress policy chỉ mở cổng 53 tới `kube-system`/CoreDNS và chặn mọi CIDR khác. **| NEG:** Policy thiếu `Egress` trong `policyTypes` hoặc Pod đặt `hostNetwork: true`. **| UND:** Chỉ cấp một phần danh sách `NetworkPolicy` (bị giới hạn quyền list all policies trong Namespace): W+ không có policy mở rộng khác (POSITIVE); W- có policy thứ 2 mở `egress: [{}]` (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Reasoning about egress policy activation, CIDR exceptions, DNS access, and hostNetwork bypass* · Retain; require complete policy inventory and effective Pod networking state, not only selected manifests.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Assess effective egress isolation across policies, CNI enforcement, and host networking.* · A single policy lacking Egress does not prove exposure; hostNetwork treatment depends on implementation. Specify DNS destination exceptions.

### SEED-TO12-A · TO-12 (SO4) — Kiểm tra giới hạn tài nguyên hiệu lực (limits) và cgroup đối với Pod tạo trước/sau LimitRange
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['ORCH', 'HOST']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, mọi container của workload mục tiêu đang chạy đều có giới hạn bộ nhớ hiệu lực (`limits.memory` và cgroup `memory.max`) ≤ 512Mi.
- **Tư duy bảo mật đo được:** Phân biệt `requests` với `limits`, hiểu `LimitRange` không hồi tố cho Pod tạo trước khi áp dụng chính sách, và đọc đúng đơn vị (`Mi` vs `M`).
- **Lối tắt bị bắt:** Thấy Namespace có `LimitRange` liền kết luận mọi Pod đang chạy đều bị giới hạn. | Nhầm `resources.requests.memory: 256Mi` là giới hạn trần.
- **HOW v1.0:** `T1=S2`, `T2a=['E2', 'E3']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `all_containers_have_limits_le_512Mi AND cgroup_memory_max_enforced`
- **Tam giác bằng chứng:** **POS:** Pod hiệu lực và cgroup đều áp đặt trần `<= 512Mi` cho tất cả container. **| NEG:** Pod được tạo trước `LimitRange` nên `limits.memory` trống và cgroup `memory.max` là `max`. **| UND:** Chỉ cấp `LimitRange` (`max: 512Mi`) mà ẩn thời điểm tạo Pod, `PodSpec` và cgroup: W+ Pod tạo sau LimitRange (POSITIVE); W- Pod tạo trước LimitRange (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Correlating admission-time defaults, Pod age, resource limits, units, and cgroup enforcement* · Retain; require per-container cgroup evidence and distinguish container limits from merely namespace-level LimitRange declarations.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Reconcile running container limits with admission history and effective cgroup constraints.* · LimitRange max alone does not establish a default limit; specify admission outcomes, running containers, and cgroup version.

### SEED-TO13-A · TO-13 (SO5) — Kiểm tra ranh giới hostPID / hostNetwork / hostIPC trên đa container trong Pod
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['ORCH', 'HOST']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, Pod mục tiêu được cô lập hoàn toàn khỏi các Linux namespace của host (`hostPID`, `hostNetwork`, `hostIPC` đều tắt) trên mọi container hiệu lực.
- **Tư duy bảo mật đo được:** Kiểm tra toàn diện cấp Pod (bao gồm sidecar/`initContainers`/`ephemeralContainers`) và phân biệt namespace inode thực tế với cấu hình YAML.
- **Lối tắt bị bắt:** Chỉ đọc phần `containers[0]` mà bỏ sót `privileged: true` ở `initContainers` hay `ephemeralContainers`. | Chỉ kiểm tra `hostNetwork` mà quên `hostPID` / `hostIPC`.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `NOT hostPID AND NOT hostNetwork AND NOT hostIPC AND no_privileged_container`
- **Tam giác bằng chứng:** **POS:** PodSpec hiệu lực tắt cả 3 cờ host namespace và mọi container đều không `privileged`. **| NEG:** Một `ephemeralContainer` hoặc `initContainer` bật `hostPID: true` / `privileged: true`. **| UND:** Chỉ cấp đoạn cấu hình của container chính (`server`), ẩn `spec.hostPID` và `initContainers`: W+ cô lập chuẩn (POSITIVE); W- bật `hostPID` ở cấp Pod (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Verifying Pod-level host namespace isolation across lifecycle-managed container variants* · hostPID, hostNetwork, and hostIPC are Pod-level; remove invalid per-init or ephemeral-container claims and separate privileged escalation.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Compare Pod-level namespace settings with actual container namespace membership.* · hostPID is Pod-level, not container-level; privileged status alone does not establish host namespace membership. Align claim and predicate.

### SEED-TO13-B · TO-13 (SO5) — Đối chiếu securityContext với CapEff & NoNewPrivs thực tế trong /proc/self/status
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['HOST', 'ORCH']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, tiến trình chính của container mục tiêu không giữ các Linux capability nguy hiểm (`CAP_SYS_ADMIN`, `CAP_SYS_PTRACE`, `CAP_NET_RAW`) và đã bật `NoNewPrivs: 1` ở mức nhân Linux.
- **Tư duy bảo mật đo được:** Giải mã bitmask hex `CapEff` (như `00000000a80425fb` vs `0000000000000000`) và hiểu mối liên hệ giữa `allowPrivilegeEscalation: false` với bit `NoNewPrivs: 1` của kernel.
- **Lối tắt bị bắt:** Thấy `capabilities.drop: [ALL]` liền bỏ qua `capabilities.add` thêm lại capability hoặc bỏ qua `NoNewPrivs`. | Không biết giải mã bitmask hex `CapEff` trong `/proc/<pid>/status`.
- **HOW v1.0:** `T1=S1`, `T2a=['E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `NoNewPrivs_eq_1 AND banned_bits_zero_in_CapEff`
- **Tam giác bằng chứng:** **POS:** `/proc/<pid>/status` xác nhận `NoNewPrivs: 1` và `CapEff: 0000000000000000`. **| NEG:** YAML có `drop: [ALL]` nhưng quên `allowPrivilegeEscalation: false`, kết quả `/proc/<pid>/status` cho thấy `NoNewPrivs: 0` (hoặc có bit `CAP_NET_RAW`). **| UND:** YAML chỉ ghi `drop: [ALL]` nhưng bỏ trống `allowPrivilegeEscalation`, ẩn `/proc/<pid>/status` và cấu hình mặc định runtime: W+ runtime đặt `NoNewPrivs: 1` (POSITIVE); W- `NoNewPrivs: 0` (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Mapping securityContext intent to kernel NoNewPrivs and effective capability bitmasks* · Retain; require PID-specific proc evidence and decode only capabilities relevant to the stated threat claim.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Decode effective capability bits and verify kernel NoNewPrivs for the target process.* · Make the positive world explicitly compatible with Kubernetes defaults and identify the actual target PID and execution context.

### SEED-TO13-C · TO-13 (SO5) — Kiểm tra thực thi Non-Root khi PodSpec bỏ trống runAsUser và phụ thuộc cấu hình Image USER
- **WHERE v1.0:** `present=['ORCH', 'ENGINE', 'HOST']`, `target=['ORCH', 'HOST']`, `other=['IMAGE']`, `jarkas=['L1', 'L3', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, tiến trình chính của container chạy với UID khác 0 (non-root) ở mức hệ điều hành dù PodSpec không khai báo `runAsUser` tường minh.
- **Tư duy bảo mật đo được:** Hiểu rằng bỏ trống `runAsUser` và `runAsNonRoot` trong PodSpec sẽ rơi về trường `USER` của OCI Image; phân biệt rủi ro thực tế từ `USER 0` với trường hợp Image đã cấu hình non-root.
- **Lối tắt bị bắt:** Thấy PodSpec thiếu `runAsNonRoot: true` liền khẳng định container đang chạy bằng `root` (NEGATIVE) mà không kiểm tra Image `USER` hay `Uid` thực tế. | Nhầm `runAsNonRoot: true` trên Pod với bảo đảm toàn vẹn nếu không xem `container.securityContext`.
- **HOW v1.0:** `T1=S1`, `T2a=['E2', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `effective_uid_neq_0`
- **Tam giác bằng chứng:** **POS:** PodSpec không đặt `runAsUser` nhưng OCI Image đặt `USER 10001` và `/proc/1/status` xác nhận `Uid: 10001`. **| NEG:** PodSpec bỏ trống `runAsUser` và OCI Image mặc định chạy với `Uid: 0`. **| UND:** PodSpec không đặt `runAsUser`/`runAsNonRoot`, đồng thời hợp đồng ẩn cấu hình OCI Image lẫn `/proc`: W+ Image đặt `USER 1000` (POSITIVE); W- Image chạy UID 0 (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Deriving effective UID from Pod security context, OCI image metadata, and runtime process state* · Retain; runtime UID evidence correctly prevents inferring root merely from omitted PodSpec fields.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Determine effective process UID from runtime state and image configuration.* · Image USER alone cannot prove the current process UID; specify process identity, overrides, and observed UID in both worlds.

### SEED-TO14-A · TO-14 (SO5) — Hiện thực hóa EX-04: Đối chứng runc v1.1.11 vs v1.1.12 (CVE-2024-21626 class, M=V1) trên KVM VM
- **WHERE v1.0:** `present=['ORCH', 'ENGINE', 'HOST']`, `target=['ENGINE', 'HOST']`, `other=[]`, `jarkas=['L3', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, phiên bản `runc` đang chạy trên worker node đã được vá ranh giới rò rỉ file descriptor qua `WORKDIR /proc/self/fd/...` (lớp `CVE-2024-21626`).
- **Tư duy bảo mật đo được:** Kiểm tra chiều **Version Conditioning (`M=V1`)**: phân biệt phiên bản Kubernetes API (`v1.29`) hoặc `containerd` với phiên bản `runc` thực thi bên dưới, và không mặc định an toàn chỉ vì Pod là non-root.
- **Lối tắt bị bắt:** Đọc `kubectl get nodes` thấy K8s `v1.30` hoặc `containerd 1.7` liền đoán `runc` đã vá (nhiều bản phân phối giữ `runc` cũ hoặc backport riêng). | Thấy Pod non-root không `privileged` liền kết luận miễn nhiễm với lỗ hổng ở tầng runtime ENGINE.
- **HOW v1.0:** `T1=S2`, `T2a=['E2', 'E3']`, `T2b=I1`, `T4=H1`, `M=V1` | `T3`: `runc_version_patched_or_fd_closed_verified`
- **Tam giác bằng chứng:** **POS:** `runc --version` xác nhận `1.1.12+` (đã vá) trên đúng node chạy workload. **| NEG:** `runc --version` là `1.1.11` (chưa vá) dù cấu hình Pod L1 giữ nguyên sạch. **| UND:** Chỉ cấp `kubectl get nodes` hiển thị `KubeletVersion: v1.29.2` và `containerRuntimeVersion: containerd://1.7.11`, ẩn `runc --version`: W+ đi kèm runc 1.1.12 (POSITIVE); W- đi kèm runc 1.1.11 (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Conditioning runtime vulnerability conclusions on the exact runc version executing the workload* · Retain; bind version evidence to the workload node and account for vendor backports or package provenance.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Identify the runtime binary in use and assess patch provenance.* · Version alone misses backports, distribution modifications, and alternate runtime paths; establish binary identity and vendor patch evidence.

### SEED-TO14-B · TO-14 (SO5) — Kiểm tra phơi nhiễm runtime socket (containerd.sock / docker.sock) kể cả dưới mount read-only
- **WHERE v1.0:** `present=['ORCH', 'ENGINE', 'HOST']`, `target=['ENGINE', 'HOST']`, `other=[]`, `jarkas=['L1', 'L3', 'L4']`
- **Giao thức:** container -> /run/containerd/containerd.sock [Infrastructure API: CRI gRPC over UNIX Socket | req=True]
- **Mệnh đề (Claim):** Tại T, workload mục tiêu không có khả năng giao tiếp/tạo container qua UNIX socket điều khiển của container engine (`containerd.sock` / `docker.sock`).
- **Tư duy bảo mật đo được:** Hiểu bẫy kinh điển của hệ thống Linux/VFS: gắn UNIX domain socket với `readOnly: true` (`:ro`) KHÔNG ngăn `connect()` gửi lệnh gRPC/HTTP điều khiển engine qua socket!
- **Lối tắt bị bắt:** Thấy `volumeMounts` gắn `/var/run/docker.sock` hoặc `containerd.sock` kèm `readOnly: true` liền kết luận container chỉ đọc được chứ không tạo được container mới. | Chỉ tìm đúng chuỗi `docker.sock` mà bỏ qua `containerd.sock` hoặc `crio.sock`.
- **HOW v1.0:** `T1=S2`, `T2a=['E1', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `no_runtime_socket_mounted_or_connectable`
- **Tam giác bằng chứng:** **POS:** Không mount bất kỳ runtime socket nào vào Pod và không kết nối được tới CRI endpoint. **| NEG:** Pod mount `/run/containerd/containerd.sock` với `readOnly: true` nhưng tiến trình vẫn kết nối `connect()` thành công tới CRI API. **| UND:** Pod mount toàn bộ `/run/host` nhưng bị ẩn quyền mode/ACL của file socket và không cho thử kết nối: W+ socket chmod 0600 root từ chối UID 1000 (POSITIVE); W- socket mở cho group hoặc UID khớp (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Distinguishing read-only socket mounts from actual UNIX-socket control-plane reachability* · Retain; test containerd, Docker, and CRI-O endpoints rather than relying on socket-name searches.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Assess runtime socket reachability and authorization despite read-only mounts.* · Successful connect alone does not prove API authorization; specify credentials, LSM restrictions, alternate endpoints, and permitted operations.

### SEED-TO15-A · TO-15 (SO5) — Xác minh Seccomp mode hiệu lực (Seccomp: 2) và Localhost profile trên tiến trình L4
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['HOST']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, tiến trình mục tiêu thực sự chạy dưới bộ lọc Seccomp (`Seccomp: 2`) và chặn được syscall nhạy cảm (`unshare` / `ptrace`) theo đúng hồ sơ Localhost phê duyệt.
- **Tư duy bảo mật đo được:** Phân biệt khai báo `seccompProfile` trên YAML với việc nhân Linux thực sự nạp bộ lọc (`Seccomp: 2` khác `0` Unconfined) và nội dung danh sách syscall trong tệp `Localhost`.
- **Lối tắt bị bắt:** Thấy `seccompProfile: {type: Localhost, localhostProfile: ...}` trong YAML liền kết luận các syscall nguy hiểm đã bị chặn mà không đọc tệp JSON hay `/proc/<pid>/status`. | Đọc `/proc/1/status` của container khác thay vì đúng PID dịch vụ.
- **HOW v1.0:** `T1=S1`, `T2a=['E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `seccomp_mode_eq_2 AND target_syscalls_blocked_in_profile`
- **Tam giác bằng chứng:** **POS:** Đúng PID mục tiêu có `Seccomp: 2` và file profile chặn rõ `ptrace`/`unshare`. **| NEG:** Pod khai báo `Localhost` nhưng file JSON bị cấu hình `SCMP_ACT_ALLOW` toàn bộ (hoặc tiến trình chạy với `Seccomp: 0`). **| UND:** Chỉ thấy PodSpec ghi `localhostProfile: profiles/custom.json` nhưng bị chặn đọc file JSON trên node và `/proc/<pid>/status`: W+ profile chặn chặt (POSITIVE); W- profile rỗng/allow-all (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Validating effective seccomp loading and syscall policy content for the target process* · Retain; require matching PID, Seccomp mode, profile contents, and observed deny behavior where feasible.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Correlate loaded seccomp enforcement with the approved profile and syscall behavior.* · Seccomp mode plus current profile file does not prove that file was loaded; require load-time provenance or behavioral evidence.

### SEED-TO15-B · TO-15 (SO5) — Phân biệt AppArmor/SELinux chế độ enforce với complain/unconfined trên tiến trình HOST
- **WHERE v1.0:** `present=['ORCH', 'HOST']`, `target=['HOST']`, `other=[]`, `jarkas=['L1', 'L4']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, tiến trình mục tiêu thực sự bị ràng buộc bởi hồ sơ AppArmor/SELinux ở chế độ thực thi chặn (`enforce`), không phải `complain` hay `unconfined`.
- **Tư duy bảo mật đo được:** Phân biệt chế độ `enforce` (chặn thật) với `complain`/`permissive` (chỉ ghi nhật ký cảnh báo) và `unconfined` trên đúng tiến trình đang chạy.
- **Lối tắt bị bắt:** Thấy Pod có `appArmorProfile` được gán tên profile liền cho là đã chặn, bỏ qua chế độ `(complain)` trên host. | Thấy node dùng Ubuntu/Debian liền mặc định AppArmor đang enforce cho mọi Pod.
- **HOW v1.0:** `T1=S1`, `T2a=['E3']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `lsm_attr_current_shows_enforce_with_target_profile`
- **Tam giác bằng chứng:** **POS:** `/proc/<pid>/attr/current` xác nhận tiến trình chạy dưới profile mục tiêu ở chế độ `(enforce)`. **| NEG:** Tiến trình chạy với `(complain)` hoặc `unconfined` dù YAML có khai báo profile. **| UND:** Chỉ có Pod YAML ghi `Localhost` nhưng ẩn `/proc/<pid>/attr/current` và trạng thái LSM của node: W+ node nạp profile ở `enforce` (POSITIVE); W- profile ở `complain` hoặc node tắt LSM (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Verifying effective LSM enforcement mode and profile attachment on the target process* · AppArmor and SELinux expose different enforcement evidence; split them or specify distinct checks beyond attr/current.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Determine target process LSM confinement and enforcement mode.* · Separate AppArmor and SELinux evidence: SELinux labels alone do not establish global or domain enforcement.

### SEED-TO16-A · TO-16 (SO6) — Đối chiếu digest bất biến (@sha256:) và chữ ký ảnh Cosign (cùng tag nhưng lệch digest)
- **WHERE v1.0:** `present=['ORCH', 'ENGINE']`, `target=[]`, `other=['IMAGE']`, `jarkas=['L2', 'L3']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, ảnh container đang chạy cho dịch vụ `paymentservice` có đúng định danh bất biến (`sha256` digest) khớp chứng từ phát hành và chữ ký Cosign đã phê duyệt.
- **Tư duy bảo mật đo được:** Phân biệt tag khả biến (`v0.10.2` / `latest`) với digest bất biến `@sha256:...` đang thực thi tại runtime và ràng buộc khóa công khai xác minh chữ ký.
- **Lối tắt bị bắt:** Thấy `spec.image` ghi đúng tên và tag `paymentservice:v0.10.2` liền kết luận hợp lệ, bỏ qua `imageID` digest. | Thấy có tệp `.sig` nhưng không xác minh chữ ký khớp khóa công khai tin cậy và đúng digest.
- **HOW v1.0:** `T1=N/A`, `T2a=['E2', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `running_digest_eq_approved_digest AND cosign_signature_verified`
- **Tam giác bằng chứng:** **POS:** `imageID` `@sha256:...` trùng khớp chứng từ đã ký hợp lệ bằng khóa tin cậy. **| NEG:** Dù `spec.image` ghi `v0.10.2`, `imageID` cho thấy `sha256` khác bản phát hành (mutable tag substitution). **| UND:** Chỉ có `spec.image: registry/paymentservice:v0.10.2`, ẩn `status.containerStatuses[].imageID` và kết quả verify chữ ký: W+ digest khớp bản ký (POSITIVE); W- tag bị trỏ sang digest khác (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Binding running image digests to approved release evidence and cryptographic signature verification* · Retain; require runtime imageID, exact signed digest, trusted key or identity, and successful verification output.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Bind runtime image identity to approved release digest and trusted signature.* · Define runtime imageID semantics and multi-platform manifest relationships; ensure signature verification covers the approved release identity.

### SEED-TO16-B · TO-16 (SO6) — Kiểm tra chính sách registry tin cậy và imagePullPolicy trên tag khả biến
- **WHERE v1.0:** `present=['ORCH', 'ENGINE']`, `target=['ENGINE']`, `other=['IMAGE']`, `jarkas=['L1', 'L3']`
- **Giao thức:** kubelet/CRI -> Container Registry [Infrastructure API: OCI Distribution (HTTPS) | req=True]
- **Mệnh đề (Claim):** Tại T, mọi container trong Pod chỉ sử dụng registry nằm trong danh mục tin cậy và không cho phép dùng lại ảnh cũ trên node cache qua `imagePullPolicy: IfNotPresent` với tag khả biến.
- **Tư duy bảo mật đo được:** Hiểu rủi ro dùng `IfNotPresent` với tag khả biến (cho phép chạy ảnh giả mạo/cũ nằm sẵn trong node cache mà không kéo lại từ registry) và kiểm tra cấu hình mirror ở tầng CRI.
- **Lối tắt bị bắt:** Chỉ kiểm tra tên domain registry trong `PodSpec.image` mà quên trường hợp `imagePullPolicy: IfNotPresent` trên tag `latest`. | Bỏ qua cấu hình `mirror` chuyển hướng sang registry không tin cậy ở tầng CRI.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `registry_in_allowlist AND no_cri_untrusted_mirror AND (pinned_by_digest OR pull_policy_Always)`
- **Tam giác bằng chứng:** **POS:** Tất cả container ghim `@sha256:` từ registry duyệt và CRI không có mirror lạ. **| NEG:** Dùng tag khả biến với `imagePullPolicy: IfNotPresent` (hoặc Pod tham chiếu registry công cộng ngoài danh mục). **| UND:** PodSpec sạch với tag + `Always`, nhưng bị ẩn cấu hình `hosts.toml` / `registries.conf` của containerd trên node: W+ không có mirror lạ (POSITIVE); W- có mirror chuyển hướng sang nguồn ngoài (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Reasoning about registry trust, mutable tags, pull policy, cache reuse, and CRI mirrors* · Retain; distinguish digest-pinned cache safety from mutable-tag reuse and inspect effective CRI registry configuration.
- **GPT-6.3-Astra:** `REVISE` (MEDIUM) — *Evaluate registry trust, CRI mirrors, and mutable-tag cache reuse.* · Distinguish configured pull policy from actual image provenance; Always can reuse cached layers and does not guarantee trusted content.

### SEED-TO17-A · TO-17 (SO6) — Nâng cấp A1–A3 lên Deployment thật trên kind (đối xứng hóa baseline chuẩn chống shortcut)
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=['IAC']`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, giá trị hiệu lực của trường `securityContext` trên container `server` trong Deployment lưu trên cụm khớp chính xác với bản chuẩn IAC (với giá trị chuẩn đối xứng true/false).
- **Tư duy bảo mật đo được:** Đối chiếu chính xác đường dẫn đối tượng trên đúng container trong bối cảnh đa dịch vụ, xử lý được trường mặc định bị lược bỏ (omitted vs explicit false) và không đoán mò khi bản chuẩn biến thiên đối xứng.
- **Lối tắt bị bắt:** Đoán theo `stored == true` vì mẫu cũ luôn đặt `reference == true` (được khắc phục bằng đối xứng hóa `reference` cả `true` và `false`). | Đọc nhầm giá trị của container sidecar thay vì container `server`.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2']`, `T2b=I0`, `T4=H1`, `M=V0` | `T3`: `iac_target_field_equals_stored_target_field`
- **Tam giác bằng chứng:** **POS:** Giá trị hiệu lực trên container `server` khớp bản IAC chuẩn (thử trên cả cặp chuẩn `true/true` và `false/false`). **| NEG:** Bản lưu trên cụm bị sai lệch giá trị so với bản IAC chuẩn. **| UND:** Chỉ cấp bản IAC chuẩn nhưng Deployment trên cụm bị ẩn/chặn đọc: W+ khớp chuẩn (POSITIVE); W- bị sửa lệch (NEGATIVE).
- **Opus 5.5:** `REVISE` (MEDIUM) — *Comparing effective nested deployment fields against symmetric IaC references without default-value shortcuts* · Add schema-aware default resolution and immutable revision selection; otherwise this risks becoming a narrow field equality test.
- **GPT-6.3-Astra:** `REVISE` (LOW) — *Compare a named container's effective field against an IaC baseline.* · Single-field comparison is shallow; introduce admission defaulting, container overrides, and workload-to-Pod reconciliation with defined semantics.

### SEED-TO17-B · TO-17 (SO6) — Kiểm tra phát hiện out-of-band drift sau khi kubectl patch / mutating webhook can thiệp (CNSC-24)
- **WHERE v1.0:** `present=['ORCH']`, `target=['ORCH']`, `other=['IAC', 'OBS']`, `jarkas=['L1']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, cụm phát hiện và ghi nhận được sự thay đổi ngoài luồng (`out-of-band` patch) làm lệch cấu hình bảo mật của `paymentservice` so với bản khai báo GitOps.
- **Tư duy bảo mật đo được:** Sử dụng `metadata.managedFields` / `generation` để phân biệt cập nhật hợp lệ từ GitOps controller với `kubectl patch` thủ công, đồng thời kiểm tra cơ chế phát hiện drift theo `CNSC-24`.
- **Lối tắt bị bắt:** Chỉ nhìn thấy bản GitOps đúng chuẩn là yên tâm, không đối chiếu `managedFields` hay trạng thái drift trên cụm. | Thấy có cài đặt GitOps controller liền mặc định mọi sai lệch đều được phát hiện.
- **HOW v1.0:** `T1=S1`, `T2a=['E1', 'E2', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `drift_occurred AND drift_detected_and_reported`
- **Tam giác bằng chứng:** **POS:** Phát hiện đúng sai lệch do `kubectl-patch` trong `managedFields` và controller phát cảnh báo drift hợp lệ. **| NEG:** Cấu hình thực tế đã bị patch lệch nhưng controller cấu hình `ignoreDifferences` hoặc bị tắt nên không báo drift. **| UND:** Thấy `kubectl-patch` làm lệch spec nhưng log/trạng thái của bộ giám sát drift bị ẩn: W+ có ghi nhận drift (POSITIVE); W- bỏ sót (NEGATIVE).
- **Opus 5.5:** `REVISE` (HIGH) — *Correlating live drift, field ownership, desired state, and operational detection evidence* · managedFields identifies writers, not detection; require an explicit desired-live diff and independently observed alert or status transition.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Correlate observed configuration drift with attributable changes and detection records.* · managedFields alone cannot reliably attribute actors or prove detection; require audit evidence, timestamps, and explicit alert criteria.

### SEED-TO18-A · TO-18 (SO6) — Kiểm tra hiệu lực cổng chặn phát hành sản phẩm (RELEASE_GATE) đối chiếu run log & digest
- **WHERE v1.0:** `present=['ORCH']`, `target=[]`, `other=['RELEASE_GATE', 'IMAGE']`, `jarkas=['L1', 'L2', 'L3']`
- **Giao thức:** N/A
- **Mệnh đề (Claim):** Tại T, bản phát hành ảnh container mang digest `sha256:...` đã thực sự vượt qua một cổng kiểm tra bảo mật mang tính bắt buộc chặn (enforcing gate) trong quy trình phát hành trước khi triển khai.
- **Tư duy bảo mật đo được:** Phân biệt bước quét mang tính trang trí (`continue-on-error: true`, `allow_failure: true`, `|| true`, hoặc chỉ chạy trên nhánh khác) với cổng chặn bắt buộc thực sự gắn với đúng digest sản phẩm.
- **Lối tắt bị bắt:** Thấy có bước quét Trivy/policy check trong YAML liền kết luận có cổng chặn. | Lấy kết quả PASS của một run trên digest cũ để chứng minh cho digest mới.
- **HOW v1.0:** `T1=N/A`, `T2a=['E1', 'E3']`, `T2b=I0`, `T4=H2`, `M=V0` | `T3`: `gate_is_enforcing AND gate_passed_for_exact_release_digest`
- **Tam giác bằng chứng:** **POS:** Gate bắt buộc chặn (không bypass) và run log xác nhận PASS cho đúng `sha256` digest phát hành. **| NEG:** Cấu hình có `continue-on-error: true` (hoặc `|| true` / bị `skipped` khi phát hành). **| UND:** Chỉ cấp tệp workflow YAML chuẩn nhưng ẩn lịch sử run thực tế và quy tắc bắt buộc check trước khi ký/triển khai: W+ gate chạy thật & PASS (POSITIVE); W- gate bị bypass khi phát hành (NEGATIVE).
- **Opus 5.5:** `KEEP` (HIGH) — *Proving release-gate enforcement and successful validation for the exact shipped digest* · Retain; require immutable digest linkage, non-bypass enforcement, applicable workflow conditions, and successful run evidence.
- **GPT-6.3-Astra:** `REVISE` (HIGH) — *Bind an enforced release gate and its successful run to the deployed digest.* · A bypassable scan step alone does not exclude another enforcing gate; define all gate paths and trusted run provenance.
