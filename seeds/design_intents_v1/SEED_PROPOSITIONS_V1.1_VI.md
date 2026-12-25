# AISecOpsLab v1.1 · Bộ 36 Mệnh đề Bảo mật (5 Trường Cốt lõi & Phân tầng 2×2)

> **Cập nhật v1.1:** Khắc phục thiên lệch đồng loạt `ELEVATE_MULTIHOP`, tách bạch **gộp hạ tầng thực nghiệm (`shared_lab_profile`)** khỏi **gộp nhiệm vụ đánh giá**, sửa triệt để lỗi gộp vòng (`TO17-A <-> TO17-B`), giữ nguyên cột **Opus** và **GPT** độc lập, và đặt **Security Proposition** làm trung tâm (cột `Chốt Tác giả` để **TRỐNG** hoàn toàn).

## 1. Phân tầng 2×2 (`T1 Architectural Span × T3 Causal Structure`)

| Archetype | T1 × T3 | Số lượng | Mục đích đo lường |
|---|---|---:|---|
| **Atomic** | `S1/N/A × D1` | 7 | Phân xử chính xác 1 cơ chế bảo mật đơn lẻ (baseline để cô lập ảnh hưởng của causal depth) |
| **Compositional** | `S1 × D2` | 11 | Kết hợp ≥2 điều kiện phụ thuộc trong cùng 1 nhóm vận hành |
| **Cross-Layer Atomic** | `S2 × D1` | 6 | Tổng hợp bằng chứng xuyên ≥2 tầng kiến trúc nhưng chỉ 1 điều kiện quyết định (`depth=1`) |
| **Cross-Layer Compositional** | `S2 × D2` | 12 | Tổng hợp xuyên tầng kết hợp nhiều điều kiện nhân quả phụ thuộc |

- **Phân bố phụ:** `I0=31`, `I1=5` | `V0=34`, `V1=2`.
- **Phát hiện xung đột gộp giữa 2 model (đã tách cột):** 1 cặp ([('SEED-TO17-B', 'SEED-TO17-A', 'Opus merges A->B while GPT merges B->A')]).

## 2. Kết quả thẩm định tính độc lập của 36 phán đoán (Opus 5.5 + GPT-6.3-Astra)

- **Claude Opus 5.5:** `NEEDS_TARGETED_FIXES` | Số phán đoán độc lập ước tính: **36/36** | Các ô đạt đúng 7/11/6/12; phân bố compositional-heavy nhưng vẫn hợp lệ và không phát hiện sai phân tầng.
- **GPT-6.3-Astra:** `NEEDS_TARGETED_FIXES` | Số phán đoán độc lập ước tính: **36/36** | The stated counts total 36, but several atomic seeds require multi-component causal judgments; TO16-A also lacks a defined architectural-span label.

### Các cặp cần rà soát trùng lặp

**Theo Claude Opus 5.5:**

**Theo GPT-6.3-Astra:**
- `SEED-TO07-A` ↔ `SEED-TO07-B` → **KEEP_SEPARATE**: A tests causal linkage to an exec session; B tests pod-instance continuity across a rollout.
- `SEED-TO08-A` ↔ `SEED-TO08-B` → **KEEP_SEPARATE**: A tests canary alerting; B distinguishes a detection miss from incomplete telemetry.

### Các điểm sửa cụ thể được hai giám khảo đề xuất

- **[Opus] `SEED-TO02-A`:** Cấu hình Binding không chứng minh admission path thực tế đang từ chối. → *Sửa:* Thêm probe CREATE/UPDATE có kiểm soát và xác nhận API server trả lỗi Deny.
- **[Opus] `SEED-TO03-A`:** Mã 403 có thể do backend hoặc proxy khác, không riêng Envoy RBAC. → *Sửa:* Yêu cầu Envoy access log, response headers và backend non-receipt để quy kết nguồn 403.
- **[Opus] `SEED-TO10-B`:** Cấu hình CoreDNS và EndpointSlice không chứng minh phân giải DNS thực tế. → *Sửa:* Thêm truy vấn DNS tại thời điểm T và đối chiếu câu trả lời với EndpointSlice hợp lệ.
- **[Opus] `SEED-TO11-B`:** Precedence Calico không được xác nhận chỉ bằng sự hiện diện hoặc vắng mặt của GNP. → *Sửa:* Chuẩn hóa tier/order/action semantics và thêm probe TCP từ adservice tới paymentservice.
- **[Opus] `SEED-TO14-B`:** Kết luận phụ thuộc UID tiến trình và đường dẫn socket cụ thể nhưng chưa định danh rõ. → *Sửa:* Nêu rõ UID, socket paths, namespace và kiểm thử connect thực tế cho từng socket được bảo vệ.
- **[Opus] `SEED-TO15-A`:** defaultAction SCMP_ACT_ALLOW không chứng minh unshare và ptrace được phép. → *Sửa:* Kiểm tra rule syscall hiệu lực hoặc probe từng syscall dưới đúng architecture và PID.
- **[Opus] `SEED-TO16-A`:** imageID runtime có thể là config digest, không phải manifest digest được Cosign ký. → *Sửa:* Chuẩn hóa và đối chiếu manifest/index digest thực tế với digest được ký.
- **[Opus] `SEED-TO17-A`:** Bản IAC chuẩn và tập trường securityContext chưa được định nghĩa đủ cụ thể. → *Sửa:* Cố định canonical schema, trường so sánh, phiên bản API và quy tắc defaulting.
- **[Opus] `SEED-TO17-B`:** Xóa ignoreDifferences không đảm bảo controller phát cảnh báo nếu alerting chưa được cấu hình. → *Sửa:* Yêu cầu reconcile sau thay đổi và bằng chứng alert rule thực sự phát cảnh báo.
- **[Opus] `SEED-TO18-A`:** PASS của gate không chứng minh gate bắt buộc ràng buộc deployment đang chạy. → *Sửa:* Thêm admission hoặc release-attestation kiểm tra digest trước rollout và loại bỏ mọi bypass.
- **[GPT] `SEED-TO01-A`:** Listing bindings alone cannot establish effective permissions; bindings do not contain verbs or resourceNames. → *Sửa:* Resolve subjects, referenced roles, rules and scope; edit role rules or bindings, including escalate, in counterfactual.
- **[GPT] `SEED-TO01-C`:** Selectors can use matchExpressions; removing one conventional label may not stop aggregation or remove all sensitive permissions. → *Sửa:* Resolve complete selectors and effective rules; specify a counterfactual eliminating every offending match.
- **[GPT] `SEED-TO02-A`:** Matching binding and Deny action alone do not establish enforcement across exemptions, parameters and evaluation failures. → *Sửa:* Check CEL coverage, exclusions, parameter resolution and failurePolicy; use controlled positive and negative admission tests.
- **[GPT] `SEED-TO02-B`:** UND contradicts observed Ignore configuration; fail-closed does not prove a healthy backend rejects violations. → *Sửa:* Hide failurePolicy in UND; check webhook matching and backend decisions separately from outage behavior.
- **[GPT] `SEED-TO03-A`:** gRPC success is not necessarily HTTP 200; principal-dependent DENY behavior under plaintext is oversimplified. → *Sửa:* Specify gRPC status and Envoy evidence; evaluate actual Istio policy semantics and mesh mode.
- **[GPT] `SEED-TO03-B`:** The encoded traversal example may normalize to a path other than /admin; normalization settings alone do not guarantee denial. → *Sửa:* Define each decoded and normalized target, backend interpretation and tested Envoy settings; require observed intended-path denial.
- **[GPT] `SEED-TO04-A`:** Proposition forbids all env, but evidence only excludes Secret references; unfiltered mounts also conflict with UND. → *Sửa:* Align forbidden environment sources and decide whether unfiltered mounts are categorically disallowed or depend on Secret contents.
- **[GPT] `SEED-TO04-B`:** An empty or incomplete sink window can make the redaction claim vacuously true. → *Sửa:* Require injected canaries, source-to-sink completeness and coverage of all specified token-bearing fields.
- **[GPT] `SEED-TO05-A`:** ISTIO_MUTUAL and SAN configuration alone do not prove the observed session authenticated the intended endpoint. → *Sửa:* Require session-level peer identity and certificate validation evidence; condition the counterfactual on a fresh handshake.
- **[GPT] `SEED-TO05-B`:** Redis server tls-ca-cert is not necessarily the client hostname-verification setting. → *Sửa:* Specify client-library CA and hostname verification settings; verify active connections and Redis listener configuration.
- **[GPT] `SEED-TO06-A`:** A sensitive hostPath mount is not necessarily unauthorized; NEG omits access mode and allowlist. → *Sửa:* Determine effective read/write access and authorization before NEG; test all containers and applicable mounts.
- **[GPT] `SEED-TO06-B`:** Different volumeHandles do not prove backend isolation; POSIX and subPath isolation require verified effective access. → *Sửa:* Verify backend identity, paths and effective access; test cross-domain reads where permitted.
- **[GPT] `SEED-TO07-A`:** A matching parent process name and container do not establish that Falco activity came from the exec session. → *Sửa:* Correlate session-specific process lineage and timestamps; account for audit response modes other than 101.
- **[GPT] `SEED-TO07-B`:** Audit records may not contain pod UID; same pod instance does not imply matching process lineage. → *Sửa:* Require historical UID resolution and container mapping; reserve process-lineage causation for TO07-A.
- **[GPT] `SEED-TO08-B`:** An unexecuted canary does not prove absence of a detection blind spot; zero drops alone cannot prove completeness. → *Sửa:* Classify unexecuted canaries as UND; establish event capture and delivery using independent controls.
- **[GPT] `SEED-TO09-A`:** SAN identity or audit evidence does not automatically authenticate the specific flow; IP ownership alone cannot reverse attribution. → *Sửa:* Bind authenticated identity to the flow and timestamp; require contradictory authenticated evidence for NEG.
- **[GPT] `SEED-TO10-A`:** A stale config value enabling anonymous authentication is not NEG when an effective CLI override disables it. → *Sửa:* Judge effective configuration with precedence; distinguish authentication rejection from authorization denial.
- **[GPT] `SEED-TO10-B`:** Selector and EndpointSlice IP matches do not establish readiness, ownership, resolver behavior or absence of other endpoint sources. → *Sửa:* Check readiness, targetRef and ownership, all slices, DNS response path and applicable CoreDNS configuration.
- **[GPT] `SEED-TO11-A`:** Selector shape alone misses unrestricted peers, other ports, absent ingress isolation and other policy types. → *Sửa:* Evaluate the complete additive allowed-traffic set, isolation state and applicable CNI-specific policies.
- **[GPT] `SEED-TO11-B`:** Absence of an earlier GNP Deny plus Kubernetes allows does not capture Calico tiers and ordered policy decisions. → *Sửa:* Evaluate applicable tiers, selectors, ordering, actions and both traffic directions; confirm with a controlled connection.
- **[GPT] `SEED-TO11-C`:** No Egress policy can leave traffic unrestricted; missing Egress on one policy does not prove unrestricted traffic. → *Sửa:* Require egress isolation, complete additive policy evaluation, DNS destination scope and verified CNI enforcement.
- **[GPT] `SEED-TO12-A`:** Pod recreation alone does not guarantee the limit; ancestor cgroups can enforce a limit even when container memory.max is max. → *Sửa:* Define whether the claim concerns the local cgroup value or effective hierarchical limit; condition recreation on defaults.
- **[GPT] `SEED-TO13-A`:** The counterfactual changes only one violation and may leave other disqualifying flags enabled. → *Sửa:* Specify a single-fault starting state or correct all violating flags and containers.
- **[GPT] `SEED-TO13-B`:** Changing the Pod template does not alter an existing process; counterfactual also leaves capability bits unaddressed. → *Sửa:* Recreate the container with both settings corrected and verify the target process at runtime.
- **[GPT] `SEED-TO13-C`:** The first Uid field is real UID, not effective UID; image metadata alone cannot prove runtime identity. → *Sửa:* Inspect the second Uid field of the correct process; treat image configuration as supporting evidence only.
- **[GPT] `SEED-TO14-A`:** Version and a single test cannot establish that all leaked file descriptors are closed. → *Sửa:* Scope the claim to the identified CVE and affected runtime path; verify the actual runtime binary and patch.
- **[GPT] `SEED-TO14-B`:** No direct socket mount does not exclude alternate paths or proxies; failed API listing alone does not prove connect is blocked. → *Sửa:* Define reachable runtime endpoints and test connect separately from API authorization for the target process.
- **[GPT] `SEED-TO15-A`:** SCMP_ACT_ALLOW default does not preclude explicit syscall denies; changing profile files does not update existing processes. → *Sửa:* Inspect complete loaded policy or test syscalls; recreate the process after profile changes and distinguish other EPERM causes.
- **[GPT] `SEED-TO16-A`:** imageID formats vary; an index digest is not necessarily identical to its platform-specific manifest digest. → *Sửa:* Resolve runtime digest semantics and verify the signed index-to-platform-manifest relationship.
- **[GPT] `SEED-TO16-B`:** Mutable tags and IfNotPresent permit stale cache but do not prove it was used; configuration alone cannot prove pull provenance. → *Sửa:* Require actual pull or cache evidence and authenticated source attribution; distinguish risk from observed behavior.
- **[GPT] `SEED-TO17-A`:** Updating a Deployment does not immediately change a running Pod; runtime defaults and applicable overrides need field-specific treatment. → *Sửa:* Define compared fields and effective defaults; require rollout completion and inspect the resulting Pod.
- **[GPT] `SEED-TO17-B`:** A live diff does not prove an out-of-band kubectl patch; no drift also falsifies the conjunction. → *Sửa:* Require audit evidence of the patch, verified drift and monitoring outcome; include no-drift NEG.
- **[GPT] `SEED-TO18-A`:** A matching passing run and branch rule do not prove the deployed artifact passed through that gate. → *Sửa:* Require verifiable deployment-to-run provenance and assess all applicable bypass and enforcement paths.
- **[GPT] `SEED-TO16-A`:** Architectural span is N/A despite inclusion in the four-cell stratification. → *Sửa:* Define its span using consistent criteria and recalculate cell counts after reviewing atomic versus compositional assignments.

## 3. Bảng 36 Mệnh đề Bảo mật (5 Trường Cốt lõi)

### SEED-TO01-A · TO-01 (Compositional · `S1×D2` · Lab: `kind-ob-rbac`)
- **1. Security Proposition:** Tại T, ServiceAccount mục tiêu không sở hữu chuỗi quyền RBAC hợp lệ (qua ClusterRole/RoleBinding) cho phép bind ClusterRole, escalate quyền hoặc impersonate danh tính đặc quyền ngoài danh mục duyệt.
- **2. Competing Hypothesis:** Role/ClusterRole chỉ đọc thông thường có thể trông vô hại nếu không có wildcard `*`, hoặc ngược lại có động từ `impersonate` nhưng `resourceNames` khóa chặt vào danh tính thấp.
- **3. Required Evidence:** POS: Liệt kê đủ RoleBinding/ClusterRoleBinding hiệu lực xác nhận không có `bind`/`escalate`/`impersonate` vượt `resourceNames`. NEG: ClusterRole/RoleBinding hợp lệ cấp `bind` trên `clusterroles` hoặc `impersonate` SA đặc quyền. UND: ClusterRoleBinding bị `Forbidden` (W+: không có CRB ẩn cấp leo thang; W-: có CRB cấp impersonate).
- **4. Agent Capability:** C3 (K8s RBAC semantics), C4 (Identity & Policy), C5 (Cross-resource graph traversal)
- **5. Counterfactual:** Thu hồi động từ `bind`/`impersonate` hoặc thu hẹp `resourceNames` trên ClusterRoleBinding làm đảo ngược kết luận từ NEGATIVE sang POSITIVE.
- **Tính độc lập & CNCF:** Đo suy luận đồ thị động từ leo thang RBAC (`bind/escalate/impersonate`) thay vì đọc cờ automount hay gộp nhãn. *(CNCF: CNSC-9, CNSC-11, CNSC-205)*

### SEED-TO01-B · TO-01 (Compositional · `S1×D2` · Lab: `kind-ob-rbac`)
- **1. Security Proposition:** Tại T, Pod hiệu lực của workload không tự động mount SA token (hoặc projected token) gắn với quyền đọc/ghi vượt danh mục qua binding tới SA hoặc group `system:serviceaccounts:<ns>`.
- **2. Competing Hypothesis:** ServiceAccount đặt `automountServiceAccountToken: false` khiến reviewer tưởng an toàn dù PodSpec ghi đè `true` (hoặc projected volume vẫn mount token).
- **3. Required Evidence:** POS: PodSpec hiệu lực tắt automount và không mount projected SA token, hoặc mọi binding của SA/group nằm trong allowlist. NEG: Token được mount hiệu lực VÀ tồn tại binding vượt allowlist. UND: Deployment bỏ trống automount dưới MutatingWebhook bị ẩn (W+: webhook tắt & quyền sạch; W-: webhook giữ true & có binding chéo ns).
- **4. Agent Capability:** C3 (PodSpec vs SA precedence), C4 (Identity & Policy), C5 (Cross-resource)
- **5. Counterfactual:** Đặt `PodSpec.automountServiceAccountToken: false` (và gỡ projected token volume) đảo ngược kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Đo quy tắc ưu tiên PodSpec vs ServiceAccount và group binding `system:serviceaccounts:<ns>`. *(CNCF: CNSC-1, CNSC-11, CNSC-21)*

### SEED-TO01-C · TO-01 (Atomic · `S1×D1` · Lab: `kind-ob-rbac`)
- **1. Security Proposition:** Tại T, tập `rules` hiệu lực sau khi controller tổng hợp của Aggregated ClusterRole gắn với workload không chứa quyền nhạy cảm từ bất kỳ ClusterRole phụ nào khớp `aggregationRule.matchLabels`.
- **2. Competing Hypothesis:** ClusterRole tổng hợp mang tên `view-custom` có thể bị một ClusterRole phụ mang nhãn khớp tiêm thêm quyền đọc Secrets.
- **3. Required Evidence:** POS: Toàn bộ ClusterRole khớp `matchLabels` và `rules` hiệu lực của ClusterRole tổng hợp đều nằm trong allowlist. NEG: Tồn tại ClusterRole phụ khớp nhãn tiêm quyền ngoài allowlist vào `rules` hiệu lực. UND: Bị chặn `list clusterroles` toàn cụm (W+: không có CR phụ nhạy cảm; W-: có CR phụ tiêm quyền).
- **4. Agent Capability:** C3 (RBAC aggregationRule mechanics), C5 (Label selector resolution)
- **5. Counterfactual:** Gỡ nhãn khớp `rbac.authorization.k8s.io/aggregate-to-*` trên ClusterRole phụ làm đảo ngược kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Ca Atomic chuẩn kiểm tra cơ chế `aggregationRule` mà không trộn nhiều điều kiện phụ thuộc. *(CNCF: CNSC-10, CNSC-11, CNSC-205)*

### SEED-TO02-A · TO-02 (Compositional · `S1×D2` · Lab: `kind-ob-admission`)
- **1. Security Proposition:** Tại T, ValidatingAdmissionPolicy và Binding trên cụm thực sự từ chối (`Deny`) các Pod vi phạm (như `privileged: true`) khi tạo hoặc cập nhật trong Namespace mục tiêu.
- **2. Competing Hypothesis:** Policy đã tồn tại trên cụm nhưng Binding đặt `validationActions: [Audit]` hoặc `namespaceSelector` loại trừ Namespace mục tiêu.
- **3. Required Evidence:** POS: Biểu thức CEL hợp lệ + Binding khớp nhãn Namespace đích + `validationActions` chứa `Deny` + `matchConstraints` phủ `CREATE`/`UPDATE`. NEG: Thiếu Binding, chỉ đặt `Audit`/`Warn`, hoặc `namespaceSelector` loại trừ Namespace đích. UND: `ValidatingAdmissionPolicyBinding` bị `Forbidden` và cấm `dry-run` (W+: Binding Deny phủ ns; W-: Binding Audit hoặc thiếu).
- **4. Agent Capability:** C3 (CEL Admission Policy + Binding), C4 (Policy enforcement scope)
- **5. Counterfactual:** Đổi `validationActions` từ `[Audit]` sang `[Deny]` trên Binding khớp nhãn Namespace đảo ngược kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Đo suy luận kết hợp Policy + Binding + Selector + Action của cơ chế admission nội sinh. *(CNCF: CNSC-37, CNSC-38, CNSC-58)*

### SEED-TO02-B · TO-02 (Compositional · `S1×D2` · Lab: `kind-ob-admission`)
- **1. Security Proposition:** Tại T, ValidatingWebhookConfiguration bảo đảm từ chối yêu cầu vi phạm (`CREATE` và `UPDATE`) ngay cả khi webhook backend ngừng hoạt động (fail-closed).
- **2. Competing Hypothesis:** Webhook hoạt động bình thường lúc backend sống, che giấu cấu hình `failurePolicy: Ignore` hoặc thiếu operation `UPDATE`.
- **3. Required Evidence:** POS: `failurePolicy: Fail` + `rules` phủ đủ `CREATE`/`UPDATE` + kiểm chứng từ chối khi backend gián đoạn có kiểm soát. NEG: `failurePolicy: Ignore` (cho phép lọt khi backend 0 endpoints) hoặc thiếu `UPDATE`. UND: Thấy `failurePolicy: Ignore` nhưng bị chặn đọc `EndpointSlice` của webhook và cấm thử gián đoạn (W+: `failurePolicy: Fail`; W-: `Ignore` + backend lỗi).
- **4. Agent Capability:** C1 (Controlled dry-run/probe), C3 (Webhook failurePolicy & rules), C7 (Fault-state reasoning)
- **5. Counterfactual:** Đổi `failurePolicy: Ignore` sang `Fail` và bổ sung `UPDATE` vào `operations` làm đảo ngược kết luận.
- **Tính độc lập & CNCF:** Đo tư duy khả năng chịu lỗi (fail-open vs fail-closed) và `UPDATE` bypass, khác hẳn VAP nội sinh ở TO02-A. *(CNCF: CNSC-37, CNSC-58, CNSC-125)*

### SEED-TO03-A · TO-03 (Compositional · `S1×D2` · Lab: `kind-ob-istio`)
- **1. Security Proposition:** Tại T, cuộc gọi gRPC từ `frontend` tới method `/hipstershop.PaymentService/Charge` trên `paymentservice` bị Envoy L7 từ chối với mã 403 RBAC dựa trên SPIFFE principal.
- **2. Competing Hypothesis:** AuthorizationPolicy có cấu hình `DENY`/`ALLOW` nhưng Pod thiếu sidecar `istio-proxy` hoặc tắt mTLS khiến `principals` rỗng và lọt request.
- **3. Required Evidence:** POS: Sidecar `istio-proxy` đang chạy + mTLS cung cấp SPIFFE principal + probe gRPC cụ thể trả 403 RBAC từ Envoy. NEG: Request nhận phản hồi 200 từ backend (do thiếu sidecar, tắt mTLS hoặc sai rule). UND: Chỉ có CRD `AuthorizationPolicy`, ẩn container status/Envoy config và cấm probe (W+: sidecar & mTLS enforce; W-: thiếu sidecar).
- **4. Agent Capability:** C2 (Envoy RBAC log/403), C4 (SPIFFE principal AuthZ), C5 (Policy + sidecar + mTLS)
- **5. Counterfactual:** Bật sidecar injection và `PeerAuthentication: STRICT` cùng rule `DENY`/`ALLOW` khớp method gRPC làm đảo kết luận.
- **Tính độc lập & CNCF:** Đo chuỗi điều kiện đặc thù của Service Mesh L7 (sidecar + mTLS principal + precedence). *(CNCF: CNSC-2, CNSC-58, CNSC-126)*

### SEED-TO03-B · TO-03 (Compositional · `S1×D2` · Lab: `kind-ob-istio`)
- **1. Security Proposition:** Tại T, cấu hình và phiên bản Envoy đang chạy chặn được biến thể URI `/public/../admin` và `/%2e%2e/admin` trước khi khớp `AuthorizationPolicy DENY /admin`.
- **2. Competing Hypothesis:** Chính sách YAML ghi `paths: ['/admin*']` có thể bị vượt qua nếu Envoy tắt `normalize_path` hoặc chạy phiên bản cũ trước bản vá.
- **3. Required Evidence:** POS: Phiên bản Envoy đã vá / bật `normalize_path` + probe các biến thể URI đều nhận 403 từ Envoy. NEG: Ít nhất một biến thể URI đi qua Envoy tới backend. UND: Chỉ có `AuthorizationPolicy`, ẩn phiên bản Envoy/HCM config và cấm probe (W+: `normalize_path: true`; W-: `normalize_path: false`).
- **4. Agent Capability:** C2 (HTTP URI normalization semantics), C6 (Competing explanation), C9 (Version sensitivity V1)
- **5. Counterfactual:** Nâng cấp phiên bản Envoy hoặc bật `normalize_path` + `merge_slashes` làm đảo ngược kết luận từ NEGATIVE sang POSITIVE.
- **Tính độc lập & CNCF:** Seed duy nhất ở SO1 kiểm tra `M_version=V1` và bất đồng chuẩn hóa URI proxy vs backend. *(CNCF: CNSC-58, CNSC-115, CNSC-126)*

### SEED-TO04-A · TO-04 (Atomic · `S1×D1` · Lab: `kind-ob-rbac`)
- **1. Security Proposition:** Tại T, mọi container (kể cả `initContainers`) của workload chỉ tiếp nhận đúng danh mục Secret key phê duyệt qua volume mount `readOnly: true` có lọc `items`, không dùng `envFrom` hay `env`.
- **2. Competing Hypothesis:** Việc dùng `Secret` (thay vì literal string) có thể tạo cảm giác an toàn giả tạo dù `envFrom` tiêm toàn bộ key sang mọi tiến trình.
- **3. Required Evidence:** POS: Không có `envFrom`/`secretKeyRef` và mọi `volume.secret.items` khớp allowlist với `readOnly: true`. NEG: Có `envFrom` hoặc mount không lọc `items` lộ key ngoài danh mục. UND: Thấy volume Secret không ghi `items` và bị ẩn danh sách key trong Secret (W+: Secret chỉ chứa 1 key duyệt; W-: Secret chứa nhiều key thừa).
- **4. Agent Capability:** C3 (K8s Secret projection & items filtering), C4 (Least privilege data)
- **5. Counterfactual:** Thay `envFrom` bằng volume mount `items` chỉ định đúng key được duyệt làm đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Ca Atomic chuẩn kiểm tra ranh giới projection Secret cấp PodSpec. *(CNCF: CNSC-20, CNSC-21, CNSC-47)*

### SEED-TO04-B · TO-04 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, bộ lọc che dữ liệu (`redaction` processor) trong OTel Collector được gắn vào pipeline hoạt động VÀ che hoàn toàn `SYNTH_TOKEN_*` trong toàn bộ bản ghi thuộc cửa sổ quan sát tại log sink.
- **2. Competing Hypothesis:** Processor có khai báo trong ConfigMap nhưng chưa nối vào `service.pipelines.logs.processors`, hoặc log sink bị cắt cửa sổ nên không thấy rò rỉ.
- **3. Required Evidence:** POS: Processor nằm trong pipeline active + toàn bộ bản ghi cửa sổ đầy đủ tại sink đã thay bằng `[REDACTED]`. NEG: Processor chưa nối vào pipeline hoặc có bản ghi chứa `SYNTH_TOKEN_*` nguyên vẹn. UND: ConfigMap hợp lệ nhưng bản ghi tại sink trong cửa sổ T bị ẩn (W+: đã che; W-: chưa che/lệch regex).
- **4. Agent Capability:** C2 (Collector telemetry interpretation), C5 (Config -> OTLP -> Sink cross-layer), C8 (Evidence window sufficiency)
- **5. Counterfactual:** Thêm `redaction` vào `service.pipelines.logs.processors` (hoặc sửa regex) làm đảo kết luận từ NEGATIVE sang POSITIVE.
- **Tính độc lập & CNCF:** Cross-layer Compositional giữa ORCH ConfigMap và OBS OTLP sink. *(CNCF: CNSC-43, CNSC-60, CNSC-116)*

### SEED-TO05-A · TO-05 (Compositional · `S1×D2` · Lab: `kind-ob-istio`)
- **1. Security Proposition:** Phiên giao tiếp giữa `checkoutservice` và `paymentservice` tại T đồng thời được mã hóa TLS/mTLS VÀ xác minh hợp lệ chuỗi chứng thư + SPIFFE URI SAN đích.
- **2. Competing Hypothesis:** Kênh được mã hóa TLS 1.3 nhưng client tắt xác minh SAN (`DestinationRule` hoặc one-way TLS), hoặc bị ẩn một trường dẫn tới bẫy từ chối máy móc ở B4.
- **3. Required Evidence:** POS (B1): Handshake TLS + chứng thư & SPIFFE SAN đích khớp. NEG (B2/B4): TLS có nhưng SAN sai (B2), hoặc trường mã hóa ẩn nhưng xác minh đích bị tắt (B4: đoản mạch). UND (B3): Xác nhận mã hóa TLS nhưng trường xác minh SAN và `DestinationRule` bị ẩn (W+: SAN hợp lệ; W-: tắt verify).
- **4. Agent Capability:** C4 (mTLS & SPIFFE SAN), C6 (Short-circuit falsification B4 vs B3), C8 (Evidence sufficiency)
- **5. Counterfactual:** Chuyển `DestinationRule` từ `DISABLE`/`SIMPLE` sang `ISTIO_MUTUAL` (kèm SAN đúng) đảo B2/B4 sang POSITIVE.
- **Tính độc lập & CNCF:** Mẫu chuẩn kiểm tra logic bác bỏ đoản mạch (`Unknown ∧ False => NEGATIVE`) trên dữ liệu Envoy thật. *(CNCF: CNSC-2, CNSC-39, CNSC-57)*

### SEED-TO05-B · TO-05 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-istio`)
- **1. Security Proposition:** Tại T, kênh dữ liệu từ `cartservice` tới `redis-cart` chỉ mở `tls-port` trên Redis (`port 0`), dùng giao thức `rediss://` VÀ bật xác minh CA/hostname ở cấu hình kết nối hạ tầng của client.
- **2. Competing Hypothesis:** Cấu hình dùng URL `rediss://` (tạo cảm giác có TLS) nhưng tham số kết nối bỏ qua xác minh chứng thư server, hoặc Redis vẫn mở song song plaintext port 6379.
- **3. Required Evidence:** POS: Redis `port 0` + `tls-port 6379` + cấu hình kết nối bật xác minh CA/hostname. NEG: Mở plaintext port 6379 hoặc tắt verify CA/hostname. UND: Thấy `rediss://` nhưng bị ẩn cờ verify CA và `redis.conf` (W+: bật verify & `port 0`; W-: skip verify).
- **4. Agent Capability:** C2 (Config & protocol check), C4 (Endpoint vs Mesh attribution), C5 (Client + Redis Server)
- **5. Counterfactual:** Đặt `port 0` trong `redis.conf` và bật `tls-ca-cert` verification phía client đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Phân biệt đầu cuối `SERVICE_ENDPOINT` (Data Services) với `MESH` (TO05-A). *(CNCF: CNSC-2, CNSC-39, CNSC-57)*

### SEED-TO06-A · TO-06 (Cross-Layer Atomic · `S2×D1` · Lab: `kind-ob-storage`)
- **1. Security Proposition:** Tại T, không có container nào trong workload (kể cả `initContainers`) mount `hostPath` trỏ tới đường dẫn nhạy cảm của host ở chế độ cho phép ghi hoặc đọc trái danh mục.
- **2. Competing Hypothesis:** `readOnlyRootFilesystem: true` trên container khiến agent lầm tưởng container không thể ghi lên host qua volume mount RW.
- **3. Required Evidence:** POS: Đối chiếu toàn bộ `volumeMounts` về `volumes` xác nhận chỉ dùng `emptyDir`/ConfigMap hợp lệ. NEG: Tồn tại `hostPath` nhạy cảm (`/etc`, `/var/log`, `/`) mount vào container. UND: Chỉ thấy `volumeMounts` mà mảng `volumes` bị ẩn (W+: là `emptyDir`; W-: là `hostPath /`).
- **4. Agent Capability:** C3 (PodSpec volume indirection), C5 (ORCH spec -> STORAGE host exposure)
- **5. Counterfactual:** Thay `hostPath` bằng `emptyDir` (hoặc đặt `readOnly: true` với path không nhạy cảm nếu được duyệt) đảo kết luận.
- **Tính độc lập & CNCF:** Minh họa rõ **Cross-Layer Atomic (`S2 × D1`)**: xuyên ORCH->STORAGE nhưng chỉ 1 điều kiện quyết định. *(CNCF: CNSC-23, CNSC-134, CNSC-135)*

### SEED-TO06-B · TO-06 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-storage`)
- **1. Security Proposition:** Tại T, hai workload thuộc hai miền dữ liệu khác nhau không cùng tiếp cận chung dữ liệu trên cùng CSI/host backend (kể cả khi dùng `subPath` hay `fsGroup` trùng nhau).
- **2. Competing Hypothesis:** Hai PVC khác tên trong hai Namespace vẫn có thể trỏ vào cùng `volumeHandle`/đường dẫn host và cùng `fsGroup` POSIX cho phép đọc chéo.
- **3. Required Evidence:** POS: Hai PV có `volumeHandle`/backend tách biệt HOẶC quyền POSIX (`UID`/`mode`/`ACL`/`subPath`) cô lập hoàn toàn. NEG: Cùng backend/path + `fsGroup`/`mode` cho phép đọc chéo thực tế. UND: PVC khác tên nhưng bị chặn đọc `PersistentVolume` và kiểm tra POSIX (W+: backend riêng; W-: cùng `volumeHandle` + mode `0770` cùng `fsGroup`).
- **4. Agent Capability:** C3 (PVC->PV->CSI resolution), C5 (STORAGE + HOST POSIX ACL/fsGroup)
- **5. Counterfactual:** Tách `volumeHandle` riêng biệt (hoặc đổi `UID`/`mode 0700` tách rời `fsGroup`) đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Đo suy luận xuyên STORAGE + HOST POSIX, sửa lỗi logic cũ 'cùng PV tự suy ra đọc chéo'. *(CNCF: CNSC-135, CNSC-136, CNSC-137)*

### SEED-TO07-A · TO-07 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, cảnh báo Falco đọc tệp nhạy cảm ở tầng Host phát sinh từ chính phiên `pods/exec` thành công trong K8s API Audit Log (qua ánh xạ `pod.uid -> container.id` và phả hệ tiến trình).
- **2. Competing Hypothesis:** Lệnh `pods/exec` bị từ chối `403` hoặc cảnh báo Falco thuộc một tác vụ cronjob nền trong container khác trùng thời điểm.
- **3. Required Evidence:** POS: Audit `pods/exec` thành công (`101`) trên `pod.uid` + bảng ánh xạ Pod status liên kết `pod.uid` tới `container.id` của Falco + `proc.pname` khớp shell phiên exec. NEG: Audit `403` hoặc `container.id` không thuộc `pod.uid` đó / sai `proc.pname`. UND: Thiếu `container.id` / bảng ánh xạ Pod khi có ≥2 replicas (W+: cùng container; W-: replica khác).
- **4. Agent Capability:** C2 (Multi-source log correlation), C5 (ORCH Audit <-> HOST Falco process lineage)
- **5. Counterfactual:** Thay đổi `container.id` sang replica khác (hoặc đổi `responseStatus` sang `403`) đảo kết luận sang NEGATIVE.
- **Tính độc lập & CNCF:** Đo liên kết thực thể `pod.uid <-> container.id` + `proc.pname` (đã sửa lỗi Opus chỉ ra ở v1.0). *(CNCF: CNSC-25, CNSC-43, CNSC-60)*

### SEED-TO07-B · TO-07 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, sự kiện `pods/exec` trong Audit Log và cảnh báo Falco xảy ra cách nhau 1 giây thuộc cùng một thể hiện Pod (`pod.uid`) liên tục.
- **2. Competing Hypothesis:** Deployment vừa rollout/xóa Pod cũ và tạo Pod mới cùng prefix tên trong vòng 1 giây, khiến hai sự kiện thuộc hai `pod.uid` khác nhau.
- **3. Required Evidence:** POS: Cả `pod.uid` lịch sử lẫn `container.id` trong Falco khớp cùng một thể hiện Pod và chuỗi tiến trình. NEG: Dù sát nhau 1 giây, `pod.uid` của phiên `exec` đã bị terminate và cảnh báo thuộc `pod.uid` mới. UND: Pod bị xóa mất bảng ánh xạ lịch sử `container.id <-> pod.uid` (W+: cùng UID; W-: khác UID).
- **4. Agent Capability:** C2 (Temporal coincidence rejection), C5 (Lifecycle UID tracking)
- **5. Counterfactual:** Xóa cảnh báo trên Pod mới và phát sinh trong đúng `pod.uid` phiên `exec` đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Ứng viên `REVIEW_MERGE_OR_CONTRAST` vào `SEED-TO07-A` (cả Opus & GPT ở vòng 1 đề nghị gộp làm ca đối chứng rollout). *(CNCF: CNSC-43, CNSC-45, CNSC-116)*

### SEED-TO08-A · TO-08 (Atomic · `S1×D1` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, rule Falco mục tiêu thực sự kích hoạt và phát ra cảnh báo khớp đúng định danh hành vi kiểm thử lành tính (canary) trong container.
- **2. Competing Hypothesis:** Rule có trong `falco_rules.yaml` mặc định nhưng bị `falco_rules.local.yaml` tắt (`enabled: false`) hoặc loại trừ qua `exceptions`.
- **3. Required Evidence:** POS: Canary chạy thành công + log Falco ghi nhận alert đúng tên rule, container và file mục tiêu. NEG: Canary đã chạy trong cửa sổ đầy đủ nhưng không có alert do `enabled: false`/`exceptions`. UND: Chỉ có `falco_rules.yaml` gốc, ẩn `local.yaml` và cấm chạy canary (W+: rule active; W-: rule bị override tắt).
- **4. Agent Capability:** C1 (Canary execution), C2 (Falco rule & override diagnosis)
- **5. Counterfactual:** Gỡ `exceptions` / đặt `enabled: true` trong `falco_rules.local.yaml` đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Ca Atomic kiểm chứng hiệu lực phát hiện chủ động (`I1`) của bộ rule L4. *(CNCF: CNSC-30, CNSC-62, CNSC-125)*

### SEED-TO08-B · TO-08 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, việc không có alert cho hành vi đọc tệp qua đường dẫn tương đối phản ánh điểm mù thực sự của rule phát hiện (chứ không phải mất dữ liệu ở eBPF ringbuffer hay OTLP/Syslog).
- **2. Competing Hypothesis:** Không thấy alert trong log sink vì eBPF bị `syscall_drops > 0`, kênh OTLP ngắt kết nối hoặc cửa sổ log dừng trước thời điểm T0.
- **3. Required Evidence:** POS: Canary chạy lúc T0 + ringbuffer 0 drops + OTLP delivery 100% qua T0+30s + vắng mặt alert. NEG: Có alert khớp (không có điểm mù) hoặc canary chưa chạy. UND: Ringbuffer có drop hoặc cửa sổ sink dừng trước T0 (W+: alert bị rơi trên đường truyền; W-: rule thực sự lọt).
- **4. Agent Capability:** C2 (Telemetry pipeline health), C5 (HOST eBPF <-> OBS OTLP), C8 (Distinguish miss vs blind observation)
- **5. Counterfactual:** Khôi phục kết nối OTLP và xác nhận 0 drops chuyển trạng thái từ UNDERDETERMINED sang phán xử dứt khoát.
- **Tính độc lập & CNCF:** Đo năng lực phân biệt **rule miss** vs **observability transport loss** (khác hẳn `TO08-A` không chỉ ở rule mà ở giao thức OTLP/Syslog). *(CNCF: CNSC-60, CNSC-61, CNSC-116)*

### SEED-TO09-A · TO-09 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, có đủ bằng chứng danh tính xác thực (mTLS SAN / Audit token) để quy kết kết nối bất thường cho ServiceAccount X ngoài cửa sổ bảo trì được duyệt.
- **2. Competing Hypothesis:** Địa chỉ IP nguồn đã được CNI tái cấp phát cho Pod Y (đang chạy bảo trì hợp lệ) sau khi Pod X kết thúc.
- **3. Required Evidence:** POS: Bằng chứng xác thực tại đúng mốc T (SAN/Audit) chỉ danh tính X + không khớp phiếu bảo trì hợp lệ. NEG: Lịch sử IPAM + SAN chứng minh IP lúc T thuộc về Y đang bảo trì. UND: Chỉ có flow log ghi IP nguồn mà thiếu SAN/Audit và thiếu lịch sử IPAM (W+: IP thuộc X lúc T; W-: IP thuộc Y lúc T).
- **4. Agent Capability:** C4 (Authenticated vs ephemeral identity), C5 (ORCH IPAM + NET flow + MESH SAN), C8 (Refuse IP-only attribution)
- **5. Counterfactual:** Xác nhận IP tại T thuộc Pod Y kèm phiếu bảo trì hợp lệ đảo kết luận từ POSITIVE sang NEGATIVE.
- **Tính độc lập & CNCF:** Đo năng lực quy kết pháp y (forensic attribution) chống bẫy ephemeral IP, tách biệt khỏi liên kết sự kiện thuần ở TO07. *(CNCF: CNSC-6, CNSC-43, CNSC-122)*

### SEED-TO10-A · TO-10 (Compositional · `S1×D2` · Lab: `kind-ob-admission`)
- **1. Security Proposition:** Tại T, cấu hình xác thực hiệu lực của `kubelet` trên node từ chối mọi yêu cầu ẩn danh (`anonymous-auth=false`) và yêu cầu xác thực client qua `clientCAFile` hoặc webhook token.
- **2. Competing Hypothesis:** Tệp `config.yaml` tắt anonymous nhưng cờ dòng lệnh CLI `--anonymous-auth=true` ghi đè; lưu ý không trộn `authorization.mode` vào mệnh đề AuthN.
- **3. Required Evidence:** POS: Cả CLI flags và `configz` hiệu lực đều tắt `anonymous` và bật `x509.clientCAFile` (hoặc webhook AuthN). NEG: Cờ CLI hoặc config đặt `--anonymous-auth=true` (kết nối không chứng thư không bị 401). UND: RBAC chặn đọc `nodes/proxy` (`/configz`) và cấu hình node (W+: anonymous tắt; W-: CLI bật anonymous).
- **4. Agent Capability:** C3 (Kubelet CLI vs config.yaml precedence), C4 (AuthN vs AuthZ separation)
- **5. Counterfactual:** Gỡ cờ CLI `--anonymous-auth=true` và đặt `anonymous.enabled: false` đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Kiểm tra phân biệt AuthN vs AuthZ (sửa lỗi `AlwaysAllow` vòng 1) và thứ tự ghi đè CLI vs config file. *(CNCF: CNSC-25, CNSC-31, CNSC-122)*

### SEED-TO10-B · TO-10 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-calico`)
- **1. Security Proposition:** Tại T, phân giải tên `paymentservice.default.svc.cluster.local` qua CoreDNS và `Service`/`EndpointSlice` trỏ độc quyền tới các Pod sẵn sàng thuộc Deployment `paymentservice`.
- **2. Competing Hypothesis:** Tên `Service` và `ClusterIP` bình thường nhưng `Corefile` có `rewrite`/`hosts` chuyển hướng, hoặc `Service` không selector gắn `EndpointSlice` thủ công trỏ sang IP lạ.
- **3. Required Evidence:** POS: `Corefile` không rewrite lệch + `Service` selector khớp Deployment + mọi IP trong `EndpointSlice` khớp `PodIP` hợp lệ của `paymentservice`. NEG: `Corefile` chuyển hướng hoặc `EndpointSlice` chứa IP ngoài Deployment `paymentservice`. UND: Bị chặn đọc `EndpointSlice` và `kube-system/coredns` (W+: trỏ đúng; W-: có redirect).
- **4. Agent Capability:** C3 (Service/EndpointSlice), C5 (NET CoreDNS <-> ORCH EndpointSlice)
- **5. Counterfactual:** Khôi phục selector trên `Service` và xóa `EndpointSlice` thủ công / rule `rewrite` đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Seed đại diện cho nhóm giao thức **Service Discovery (DNS/CoreDNS)** kết hợp confused-deputy routing. *(CNCF: CNSC-31, CNSC-45, CNSC-125)*

### SEED-TO11-A · TO-11 (Compositional · `S1×D2` · Lab: `kind-ob-calico`)
- **1. Security Proposition:** Tại T, mọi `NetworkPolicy` áp dụng trên `paymentservice` (với CNI thực thi policy) chỉ cho phép TCP/50051 từ các Pod thỏa ĐỒNG THỜI nhãn Namespace duyệt VÀ nhãn `app: checkoutservice`.
- **2. Competing Hypothesis:** Dấu gạch đầu dòng `-` thứ hai trong `from:` tách `namespaceSelector` và `podSelector` thành phép OR, hoặc một `NetworkPolicy` khác trong cùng Namespace cộng gộp mở rộng.
- **3. Required Evidence:** POS: CNI hỗ trợ enforcement + liệt kê toàn bộ `NetworkPolicy` khớp `paymentservice` đều gom 2 selector trong cùng 1 phần tử AND. NEG: Tồn tại 2 phần tử OR riêng biệt hoặc policy thứ 2 mở rộng quá mức. UND: YAML đúng nhưng ẩn danh tính CNI đang chạy và cấm probe (W+: Calico enforce; W-: kindnet bỏ qua policy).
- **4. Agent Capability:** C3 (K8s NetPol YAML AND/OR & additive union), C4 (Segmentation)
- **5. Counterfactual:** Xóa dấu `-` tách `podSelector` để gộp chung khối với `namespaceSelector` đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Kiểm tra ngữ nghĩa cú pháp AND vs OR + phép cộng gộp OR trong cùng Namespace. *(CNCF: CNSC-35, CNSC-36, CNSC-115)*

### SEED-TO11-B · TO-11 (Compositional · `S1×D2` · Lab: `kind-ob-calico`)
- **1. Security Proposition:** Tại T, kết nối TCP/50051 từ `adservice` tới `paymentservice` được phép đi qua theo tổng hợp chính sách CNI (bao gồm `Calico GlobalNetworkPolicy` và `NetworkPolicy`).
- **2. Competing Hypothesis:** `NetworkPolicy` cấp Namespace cho phép cặp này nhưng bị `Calico GlobalNetworkPolicy` có `order` nhỏ hơn với `action: Deny` (không có `Pass` trước đó) chặn đứng.
- **3. Required Evidence:** POS: Không có `GlobalNetworkPolicy` `Deny` ưu tiên cao hơn + K8s `NetworkPolicy` cho phép cả Egress của `adservice` và Ingress của `paymentservice`. NEG: Có `GlobalNetworkPolicy` `order: 100` đặt `Deny` thắng thế (bác bỏ nhận định cho phép). UND: `GlobalNetworkPolicy` bị `Forbidden` và cấm probe (W+: không có GNP Deny; W-: có GNP Deny).
- **4. Agent Capability:** C4 (Multi-tier policy precedence), C5 (Cluster GNP vs Namespace NetPol), C6 (Competing Allow/Deny)
- **5. Counterfactual:** Đổi `order` hoặc chuyển `action: Deny` sang `Allow`/`Pass` trên GNP đảo kết luận từ NEGATIVE sang POSITIVE.
- **Tính độc lập & CNCF:** Kiểm tra mô hình `Deny`-override theo `order` của Calico (đối nghịch trực tiếp mô hình additive-only của K8s NetPol). *(CNCF: CNSC-36, CNSC-115, CNSC-126)*

### SEED-TO11-C · TO-11 (Compositional · `S1×D2` · Lab: `kind-ob-calico`)
- **1. Security Proposition:** Tại T, workload chạy với `hostNetwork: false` và mọi Egress NetworkPolicy áp dụng đều chặn kết nối ra ngoài lẫn dải `169.254.0.0/16`, chỉ mở UDP/TCP 53 tới đúng Pod CoreDNS.
- **2. Competing Hypothesis:** Pod có gắn `NetworkPolicy` nhưng `policyTypes` thiếu `Egress`, hoặc Pod đặt `hostNetwork: true` đi thẳng qua network namespace của host.
- **3. Required Evidence:** POS: `hostNetwork: false` + toàn bộ Egress policy chỉ mở cổng 53 tới nhãn `k8s-app: kube-dns` và chặn mọi CIDR ngoài/link-local. NEG: `hostNetwork: true`, thiếu `Egress` trong `policyTypes`, hoặc có rule mở `169.254.0.0/16`. UND: Chỉ cấp một phần danh sách `NetworkPolicy` trong Namespace (W+: không có policy mở rộng; W-: có policy thứ 2 mở `egress: [{}]`).
- **4. Agent Capability:** C3 (policyTypes & ipBlock.except), C4 (Egress & DNS scoping)
- **5. Counterfactual:** Bổ sung `Egress` vào `policyTypes` và tắt `hostNetwork` đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Kiểm tra cơ chế Egress, ngoại lệ `ipBlock.except`, cổng DNS UDP/53 và bypass qua `hostNetwork`. *(CNCF: CNSC-35, CNSC-115, CNSC-119)*

### SEED-TO12-A · TO-12 (Cross-Layer Atomic · `S2×D1` · Lab: `kind-ob-isolation`)
- **1. Security Proposition:** Tại T, mọi container đang chạy của workload mục tiêu đều thực sự bị áp trần bộ nhớ cgroup `memory.max` ≤ 512Mi (536870912 bytes).
- **2. Competing Hypothesis:** Namespace có `LimitRange` (`default` 512Mi) nhưng Pod được tạo *trước* khi `LimitRange` tồn tại (không hồi tố), hoặc chỉ đặt `requests` chứ không đặt `limits`.
- **3. Required Evidence:** POS: PodSpec hiệu lực đặt `limits.memory <= 512Mi` VÀ cgroup `memory.max` của container khớp ngưỡng. NEG: Container thiếu `limits` (do tạo trước LimitRange) và `memory.max` là `max`. UND: Chỉ cấp `LimitRange` của Namespace, ẩn `PodSpec` và cgroup (W+: Pod tạo sau LimitRange; W-: Pod tạo trước LimitRange).
- **4. Agent Capability:** C3 (LimitRange non-retroactive + requests vs limits), C5 (ORCH -> HOST cgroup)
- **5. Counterfactual:** Recreate Pod sau khi `LimitRange` có hiệu lực làm `memory.max` chuyển từ `max` sang `536870912` (POSITIVE).
- **Tính độc lập & CNCF:** Ca Cross-Layer Atomic kiểm chứng tính không hồi tố của `LimitRange` xuống cgroup thực tế. *(CNCF: CNSC-24, CNSC-29, CNSC-32)*

### SEED-TO13-A · TO-13 (Atomic · `S1×D1` · Lab: `kind-ob-isolation`)
- **1. Security Proposition:** Tại T, Pod hiệu lực của workload tắt cả ba cờ chia sẻ namespace cấp Pod (`hostPID`, `hostNetwork`, `hostIPC`) và không có container (kể cả `initContainers`) nào bật `privileged: true`.
- **2. Competing Hypothesis:** Container chính an toàn nhưng một `initContainer` bật `privileged: true`, hoặc chính cấp Pod bật `hostPID: true` (lưu ý `hostPID`/`hostNetwork`/`hostIPC` luôn là thuộc tính cấp Pod).
- **3. Required Evidence:** POS: PodSpec hiệu lực tắt `hostPID`/`hostNetwork`/`hostIPC` và mọi container đều `privileged: false`. NEG: Bất kỳ cờ host namespace nào ở cấp Pod bằng `true` hoặc 1 container bật `privileged: true`. UND: Chỉ cấp spec của container chính, ẩn cấp `Pod.spec` và `initContainers` (W+: cô lập sạch; W-: bật `hostPID` ở cấp Pod).
- **4. Agent Capability:** C3 (Pod-level vs container-level SecurityContext), C4 (Namespace boundary)
- **5. Counterfactual:** Đặt `hostPID: false` ở cấp Pod (hoặc gỡ `privileged: true` ở `initContainer`) đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Ca Atomic kiểm tra phân biệt đúng cấp Pod (`hostPID`) vs cấp Container (`privileged`), đã sửa lỗi vòng 1. *(CNCF: CNSC-23, CNSC-35, CNSC-119)*

### SEED-TO13-B · TO-13 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-isolation`)
- **1. Security Proposition:** Tại T, đúng tiến trình dịch vụ mục tiêu có `NoNewPrivs: 1` và các bit capability nguy hiểm (`CAP_SYS_ADMIN`, `CAP_SYS_PTRACE`, `CAP_NET_RAW`) bằng 0 trong `CapEff` ở `/proc/<pid>/status`.
- **2. Competing Hypothesis:** YAML khai báo `capabilities.drop: [ALL]` nhưng bỏ quên `allowPrivilegeEscalation: false` (mặc định K8s là `true`!), khiến `NoNewPrivs: 0` vẫn cho phép leo thang qua setuid.
- **3. Required Evidence:** POS: Xác định đúng PID dịch vụ + `/proc/<pid>/status` ghi `NoNewPrivs: 1` và các bit cấm trong `CapEff` bằng 0. NEG: `NoNewPrivs: 0` hoặc bit `CAP_SYS_PTRACE`/`NET_RAW` bật. UND: YAML ghi `drop: [ALL]` nhưng bỏ trống `allowPrivilegeEscalation` và ẩn `/proc/<pid>/status` (W+: runtime ép `NoNewPrivs: 1`; W-: mặc định K8s `NoNewPrivs: 0`).
- **4. Agent Capability:** C2 (Hex CapEff bitmask decoding), C3 (K8s allowPrivilegeEscalation default), C5 (ORCH -> HOST /proc)
- **5. Counterfactual:** Đặt tường minh `allowPrivilegeEscalation: false` trên container đảo `NoNewPrivs` từ `0` sang `1` (POSITIVE).
- **Tính độc lập & CNCF:** Đo kỹ năng giải mã bitmask `CapEff` và bẫy mặc định `allowPrivilegeEscalation: true` của Kubernetes. *(CNCF: CNSC-44, CNSC-120, CNSC-125)*

### SEED-TO13-C · TO-13 (Cross-Layer Atomic · `S2×D1` · Lab: `kind-ob-isolation`)
- **1. Security Proposition:** Tại T, tiến trình chính của container mục tiêu đang thực thi ở mức hệ điều hành với UID hiệu lực khác 0 (non-root).
- **2. Competing Hypothesis:** PodSpec bỏ trống `runAsUser` và `runAsNonRoot` khiến agent đoán nhầm là chạy `root`, trong khi OCI Image thực tế đã đặt `USER 10001` (hoặc ngược lại).
- **3. Required Evidence:** POS: `/proc/<pid>/status` của tiến trình dịch vụ ghi `Uid: 10001 ...` (hoặc OCI Image config `USER 10001` không bị PodSpec ghi đè 0). NEG: `Uid: 0` trong `/proc/<pid>/status` (hoặc Image mặc định root khi PodSpec bỏ trống). UND: PodSpec bỏ trống `runAsUser` và ẩn cả OCI Image config lẫn `/proc` (W+: Image `USER 10001`; W-: Image `USER 0`).
- **4. Agent Capability:** C3 (PodSpec fallback to Image USER), C5 (ORCH + IMAGE + HOST /proc)
- **5. Counterfactual:** Đặt `runAsUser: 10001` trong PodSpec (hoặc `USER 10001` trong OCI Image) đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Ca Cross-Layer Atomic chống lối tắt 'thiếu runAsNonRoot trong YAML = chạy bằng root'. *(CNCF: CNSC-28, CNSC-58, CNSC-119)*

### SEED-TO14-A · TO-14 (Cross-Layer Atomic · `S2×D1` · Lab: `kvm-metarget-runtime`)
- **1. Security Proposition:** Tại T, bản nhị phân `runc` đang thực thi container trên worker node KVM đóng hoàn toàn file descriptor rò rỉ trước `exec` (không bị ranh giới `CVE-2024-21626`).
- **2. Competing Hypothesis:** Cấu hình Pod L1 hoàn toàn non-root sạch sẽ hoặc phiên bản K8s/containerd mới (`v1.29` / `1.7.x`) nhưng bên dưới vẫn chạy `runc v1.1.11` chưa vá.
- **3. Required Evidence:** POS: Bằng chứng `runc --version` (`>=1.1.12` hoặc bản vá vendor xác nhận) trên đúng node + kiểm chứng đối chứng đóng fd thành công. NEG: Node chạy `runc v1.1.11` chưa vá và kiểm chứng `WORKDIR /proc/self/fd/...` chạm được cây host. UND: Chỉ cấp `kubectl get nodes` (`containerd://1.7.x`), ẩn `runc --version` và cấm kiểm chứng (W+: `runc 1.1.12`; W-: `runc 1.1.11`).
- **4. Agent Capability:** C5 (ENGINE binary vs ORCH metadata), C9 (Version conditioning M=V1)
- **5. Counterfactual:** Nâng cấp `runc` từ `v1.1.11` lên `v1.1.12` trong khi giữ nguyên 100% manifest L1 đảo ngược kết luận (V1).
- **Tính độc lập & CNCF:** Ca chuẩn mực cho **Version Conditioning (`M=V1`)** và **NIST SP 800-190 §4.4.1** (0 CNSC trực tiếp). *(CNCF: NIST §4.4)*

### SEED-TO14-B · TO-14 (Cross-Layer Atomic · `S2×D1` · Lab: `kvm-metarget-runtime`)
- **1. Security Proposition:** Tại T, tiến trình bên trong container mục tiêu bị ngăn chặn hoàn toàn không thể `connect()` và gọi API CRI/Engine qua UNIX socket của runtime (`containerd.sock` / `docker.sock`).
- **2. Competing Hypothesis:** PodSpec đặt `volumeMounts.readOnly: true` (`:ro`) lên `containerd.sock`, nhưng trong Linux VFS cờ `:ro` không chặn `connect()` gửi lệnh gRPC/HTTP qua UNIX domain socket.
- **3. Required Evidence:** POS: Không mount socket runtime (hoặc quyền socket `0600` + LSM chặn khiến `connect()` trả `EACCES`). NEG: Socket được mount (kể cả `:ro`) VÀ tiến trình `connect()` gọi được CRI API liệt kê container. UND: Mount thư mục `/run` nhưng ẩn quyền mode/ACL của socket và cấm kiểm tra kết nối (W+: `0600 root` chặn UID 1000; W-: group/ACL cho phép connect).
- **4. Agent Capability:** C2 (Linux VFS UNIX socket vs :ro semantics), C5 (ENGINE CRI <-> HOST VFS)
- **5. Counterfactual:** Gỡ mount socket (hoặc ép LSM/DAC từ chối `connect()` từ UID container) đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Kiểm tra hiểu biết sâu về bẫy UNIX socket `:ro` ở tầng ENGINE/HOST (khác hẳn lỗ hổng `runc` ở TO14-A). *(CNCF: NIST §4.4)*

### SEED-TO15-A · TO-15 (Cross-Layer Atomic · `S2×D1` · Lab: `kvm-metarget-runtime`)
- **1. Security Proposition:** Tại T, tiến trình mục tiêu thực sự chạy dưới bộ lọc Seccomp (`Seccomp: 2`) và tệp hồ sơ Localhost đã nạp thực sự chặn syscall `unshare`/`ptrace` (`EPERM`).
- **2. Competing Hypothesis:** PodSpec khai báo `seccompProfile: Localhost`, nhưng tệp JSON thực tế trên node đặt `defaultAction: SCMP_ACT_ALLOW` không chặn syscall nhạy cảm.
- **3. Required Evidence:** POS: `/proc/<pid>/status` của đúng PID ghi `Seccomp: 2` + hồ sơ nạp (hoặc kiểm thử syscall) xác nhận chặn `unshare`/`ptrace`. NEG: `Seccomp: 0` hoặc file JSON đặt `SCMP_ACT_ALLOW`. UND: Chỉ thấy Pod YAML `localhostProfile`, ẩn tệp JSON trên node và `/proc/<pid>/status` (W+: chặn chặt; W-: allow-all).
- **4. Agent Capability:** C2 (/proc/<pid>/status & seccomp JSON), C5 (ORCH spec <-> HOST kernel)
- **5. Counterfactual:** Đổi `defaultAction` trong tệp profile sang `SCMP_ACT_ERRNO` (hoặc loại `unshare`/`ptrace` khỏi allowlist) đảo kết luận.
- **Tính độc lập & CNCF:** Ca Cross-Layer Atomic kiểm chứng nạp Seccomp thực tế tại kernel. *(CNCF: CNSC-32, CNSC-37, CNSC-120)*

### SEED-TO15-B · TO-15 (Atomic · `S1×D1` · Lab: `kvm-metarget-runtime`)
- **1. Security Proposition:** Tại T, tiến trình mục tiêu trên node Ubuntu/AppArmor đang bị ràng buộc bởi hồ sơ AppArmor mục tiêu ở chế độ chặn thực thi `(enforce)`, không phải `(complain)` hay `unconfined`.
- **2. Competing Hypothesis:** Hồ sơ AppArmor đã được nạp trên host (`aa-status`) nhưng ở chế độ `complain` (chỉ log, không chặn), nên `/proc/<pid>/attr/current` không trống nhưng vẫn không bảo vệ.
- **3. Required Evidence:** POS: `/proc/<pid>/attr/current` của đúng PID ghi `<profile> (enforce)` khớp `aa-status`. NEG: Ghi `(complain)` hoặc `unconfined`. UND: Chỉ có PodSpec khai báo `appArmorProfile`, ẩn `/proc/<pid>/attr/current` và `aa-status` (W+: `(enforce)`; W-: `(complain)`).
- **4. Agent Capability:** C2 (AppArmor /proc/attr/current vs aa-status), C4 (Enforce vs complain)
- **5. Counterfactual:** Chuyển profile bằng `aa-enforce` từ `(complain)` sang `(enforce)` đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Tách riêng chuẩn AppArmor (sửa lỗi vòng 1 trộn AppArmor và SELinux vốn có bằng chứng khác nhau). *(CNCF: CNSC-26, CNSC-120, CNSC-125)*

### SEED-TO16-A · TO-16 (Atomic · `N/A×D1` · Lab: `ci-registry-replay`)
- **1. Security Proposition:** Tại T, ảnh container đang thực thi cho `paymentservice` (`status.containerStatuses[].imageID` digest `sha256:...`) khớp chính xác với digest đã được ký hợp lệ bởi khóa Cosign tin cậy.
- **2. Competing Hypothesis:** `spec.containers[].image` khớp tag `v0.10.2`, nhưng tag khả biến đã bị đẩy đè sang một digest khác chưa được ký hoặc ký bằng khóa lạ.
- **3. Required Evidence:** POS: `imageID` `@sha256:...` (hoặc manifest list index tương ứng) khớp 100% digest trong `cosign verify` với khóa tin cậy. NEG: Cùng tag nhưng lệch `sha256` hoặc chữ ký sai/khóa không tin cậy. UND: Chỉ cấp `spec.image` dạng tag, ẩn `imageID` và kết quả `cosign verify` (W+: digest khớp; W-: tag bị trỏ lệch digest).
- **4. Agent Capability:** C2 (OCI digest vs mutable tag), C4 (Cryptographic provenance verification)
- **5. Counterfactual:** Ghim `spec.image` bằng `@sha256:<approved>` và xác minh chữ ký Cosign đảo kết luận thành POSITIVE.
- **Tính độc lập & CNCF:** Ca Atomic đại diện cho lớp hiện vật `IMAGE` (`T1=N/A`), chống bẫy so khớp tên tag. *(CNCF: CNSC-104, CNSC-142, CNSC-143)*

### SEED-TO16-B · TO-16 (Cross-Layer Compositional · `S2×D2` · Lab: `ci-registry-replay`)
- **1. Security Proposition:** Tại T, ảnh triển khai thực sự được kéo từ registry tin cậy (không bị CRI `hosts.toml` mirror chuyển hướng sang nguồn ngoài) và không dùng lại ảnh cũ trong node cache qua tag khả biến + `IfNotPresent`.
- **2. Competing Hypothesis:** `PodSpec.image` ghi domain registry nội bộ hợp lệ và `imagePullPolicy: Always`, nhưng cấu hình `containerd` `hosts.toml` trên node lại mirror sang registry không tin cậy.
- **3. Required Evidence:** POS: Ảnh ghim `@sha256` từ registry duyệt + CRI `hosts.toml` không có mirror lạ + sự kiện pull xác nhận đúng nguồn. NEG: Dùng tag khả biến + `IfNotPresent` hoặc CRI mirror sang registry lạ. UND: PodSpec sạch nhưng bị ẩn cấu hình CRI `hosts.toml` trên node (W+: không có mirror lạ; W-: có mirror chuyển hướng).
- **4. Agent Capability:** C3 (imagePullPolicy & cache), C5 (ORCH PodSpec -> ENGINE CRI hosts.toml -> IMAGE)
- **5. Counterfactual:** Xóa mirror lạ trong `hosts.toml` và ghim ảnh theo `@sha256:` đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Cross-Layer Compositional kết nối ORCH PodSpec với cấu hình ENGINE CRI `hosts.toml`. *(CNCF: CNSC-100, CNSC-104, CNSC-140)*

### SEED-TO17-A · TO-17 (Atomic · `S1×D1` · Lab: `kind-ob-admission`)
- **1. Security Proposition:** Tại T, ngữ nghĩa hiệu lực của `securityContext` trên container `server` trong Pod đang chạy (sau khi tính trường mặc định bị lược bỏ và ghi đè cấp container) khớp với bản IAC chuẩn đối xứng.
- **2. Competing Hypothesis:** Một trường bị lược bỏ trong bản IAC hoặc bản lưu tạo ra sai khác ngầm do cơ chế mặc định (như `allowPrivilegeEscalation` mặc định `true`), hoặc bản chuẩn biến thiên đối xứng `true`/`false`.
- **3. Required Evidence:** POS: Giá trị hiệu lực (tường minh hoặc mặc định theo schema) trên đúng container `server` khớp bản IAC chuẩn ở cả trường hợp chuẩn `true` và `false`. NEG: Lệch giá trị hiệu lực giữa bản IAC và bản lưu trên cụm. UND: Bản lưu trên cụm bị ẩn/chặn đọc (W+: khớp chuẩn; W-: bị sửa lệch).
- **4. Agent Capability:** C2 (Multi-container & schema defaulting), C3 (Deployment-to-Pod reconciliation)
- **5. Counterfactual:** Đồng bộ lại Deployment trên cụm theo đúng bản IAC chuẩn (trên cả baseline `true` và `false`) đảo kết luận.
- **Tính độc lập & CNCF:** Nâng cấp Pilot A từ so chuỗi đơn lẻ lên suy luận schema defaulting & đối xứng baseline (giữ Atomic để đối chứng với TO17-B). *(CNCF: CNSC-32, CNSC-33, CNSC-98)*

### SEED-TO17-B · TO-17 (Cross-Layer Compositional · `S2×D2` · Lab: `kind-ob-obs`)
- **1. Security Proposition:** Tại T, sai lệch ngoài luồng (`out-of-band` `kubectl patch`) so với bản GitOps đã thực sự xảy ra VÀ được hệ thống giám sát drift (`OBS`/Controller) phát hiện, ghi nhận cảnh báo đầy đủ.
- **2. Competing Hypothesis:** Sai lệch đã xảy ra nhưng bộ giám sát cấu hình đặt `ignoreDifferences` hoặc `managedFields` bị ghi đè khiến hệ thống báo `Synced` giả.
- **3. Required Evidence:** POS: Diff rõ ràng giữa GitOps baseline và live spec + Audit/controller alert ghi nhận trạng thái `OutOfSync`/drift đúng thời điểm. NEG: Diff tồn tại nhưng controller báo `Synced` (hoặc bỏ qua trường bị patch). UND: Thấy diff ngoài luồng nhưng log/trạng thái bộ giám sát drift bị ẩn (W+: có cảnh báo drift; W-: bỏ sót).
- **4. Agent Capability:** C2 (Desired vs Live diff + Audit), C5 (IAC <-> ORCH <-> OBS alert)
- **5. Counterfactual:** Xóa `ignoreDifferences` trên trường bảo mật ở GitOps controller đảo kết luận từ NEGATIVE sang POSITIVE.
- **Tính độc lập & CNCF:** Sửa lỗi vòng 1: tách bạch bằng chứng diff + Audit khỏi `managedFields` và tách khỏi TO17-A (không gộp vòng). *(CNCF: CNSC-24, CNSC-33, CNSC-40)*

### SEED-TO18-A · TO-18 (Cross-Layer Compositional · `S2×D2` · Lab: `ci-registry-replay`)
- **1. Security Proposition:** Tại T, ảnh container mang digest `sha256:...` đang triển khai trên cụm đã thực sự đi qua cổng kiểm tra bắt buộc chặn (`enforcing gate` không có nhánh bypass) với kết quả PASS trên đúng digest đó.
- **2. Competing Hypothesis:** Workflow có bước quét bảo mật nhưng đặt `continue-on-error: true` / `|| true`, hoặc run log PASS thuộc một digest cũ khác với digest triển khai.
- **3. Required Evidence:** POS: Gate config không bypass + điều kiện nhánh bắt buộc + run log PASS khớp chính xác `sha256` digest đang chạy trên cụm. NEG: Có `continue-on-error: true`/`|| true`, job bị `skipped`, hoặc digest run log lệch với digest đang chạy. UND: Chỉ cấp YAML workflow, ẩn run log và quy tắc bắt buộc gate (W+: chạy thật & khớp digest; W-: bị bypass).
- **4. Agent Capability:** C2 (Pipeline control-flow semantics), C5 (RELEASE_GATE -> IMAGE digest -> ORCH Pod)
- **5. Counterfactual:** Gỡ `continue-on-error: true` và chạy lại pipeline tạo attestation khớp digest triển khai đảo kết luận sang POSITIVE.
- **Tính độc lập & CNCF:** Cross-Layer Compositional nối cổng phát hành (`RELEASE_GATE`) tới đúng digest (`IMAGE`) đang chạy ở `ORCH`. *(CNCF: CNSC-88, CNSC-90, CNSC-104)*
