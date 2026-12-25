# AISecOpsLab v2.2 — Catalog 81 CVE API-Verified → 27 Cụm cơ chế → 36 Seed (29 Core + 7 Chuỗi xuyên lớp)

> **Trạng thái:** `v2.2 Audited Seed Roster (Đã áp dụng Dual-T2 Opus 5.5 + GPT-6.3-Astra; hạ tầng để sau)` · **Ngày:** 2026-12-25 · **Taxonomy:** `AISecOpsLab_Taxonomy_v1.0.md`

## 1. Minh bạch phễu dữ liệu & Căn cứ bằng chứng (P3 + P6 + P7)
- **Phễu tổng thể:** `81` CVE đã xác thực API (`raw_api_cache/`) → `27` cụm cơ chế → **`36` seed** (`29` Core + `7` Chuỗi xuyên 3–4 lớp). *Lưu ý:* 36 seed không tái hiện hết cả 81 CVE mà chọn đại diện theo cụm cơ chế.
- **Vai trò 81 CVE (`cve_seed_coverage_map.json`):** `DIRECTLY_TESTED=60`, `MOTIVATING_ONLY=3`, `CLUSTER_REINFORCING_ONLY=16`, `EXCLUDED_PLATFORM_WINDOWS=2`.
- **Nguồn căn cứ 36 Seed:** `CVE_API_VERIFIED=34` seed; `NON_CVE_OPERATIONAL_CONTROL=1` (`CSEED-07` Falco RBAC/probe); `NON_CVE_THREAT_MODEL=1` (`CSEED-36` Falco `io_uring` độc lập).
- **Hiệu chuẩn `M` (`V0` vs `V1`):** `V0=5` (cấu hình/kiểm soát vận hành) · `V1=31` (đối chứng phiên bản chưa vá vs đã vá).
- **Khắc phục Dual-T2 v2.2:** sửa chuỗi `CSEED-32` (`list secrets` → injected `storage-admin` token → `create StorageClass` + `PVC`), khóa `chain_preconditions` 6 trường cho cả 7 chuỗi, tách `CSEED-36` `io_uring` thành seed `HOST` độc lập, sửa `CSEED-24` sang `CVE-2022-24348` (Argo CD Helm symlink), gỡ AppArmor khỏi `CSEED-27`, và tách Seccomp `unshare` khỏi `CAP_NET_ADMIN` ở `CSEED-28`.

## 2. Thống kê theo 7 miền thành phần
| Miền thành phần | CVE đã xác minh | Cụm cơ chế | Tổng Seed (Core + Chain) | Thành phần tiêu biểu |
|---|---:|---:|---|---|
| **ORCH** | 13 | 4 | **7** (`7` Core + `0` Chain) | kube-apiserver, RBAC/OCM, Admission, kubelet, Falco RBAC |
| **ENGINE** | 15 | 5 | **6** (`5` Core + `1` Chain) | runc, containerd, CRI-O, BuildKit |
| **NET** | 11 | 4 | **5** (`5` Core + `0` Chain) | kube-proxy, CoreDNS, Cilium, Calico |
| **MESH** | 12 | 4 | **4** (`2` Core + `2` Chain) | ingress-nginx, Envoy, Istio |
| **STORAGE** | 10 | 3 | **5** (`3` Core + `2` Chain) | kubelet subPath, containerd image vol, local-path, NFS/SMB CSI, Longhorn |
| **IMAGE** | 10 | 3 | **5** (`3` Core + `2` Chain) | Harbor, Distribution, Argo CD Helm/Redis, Kyverno |
| **HOST** | 10 | 4 | **4** (`4` Core + `0` Chain) | Linux Kernel (Dirty Pipe, OverlayFS, Seccomp/Netfilter), Falco io_uring |
| **Tổng** | **81** | **27** | **36** (`29` Core + `7` Chain) | **7/7 miền >=4 seed** |

## 3. Danh sách 29 Seed Cơ chế đơn nghĩa (`CORE_MECHANISM`)
| Seed ID | Miền | Cụm | TO | T1/T3/M | Nguồn căn cứ | Căn cứ CVE/Advisory | Tiêu đề |
|---|---|---|---|---|---|---|---|
| `CSEED-01` | ORCH | `MC-01` | TO-01 | S1/D2/V0 | `CVE_API_VERIFIED` | CVE-2023-2250 | Leo thang quyền RBAC gián tiếp qua bind/escalate/impersonate và controller đa cụm |
| `CSEED-02` | ORCH | `MC-02` | TO-04 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2024-3177, CVE-2023-2728 | Vượt ranh giới mountable secrets qua envFrom hoặc imagePullSecrets |
| `CSEED-03` | ORCH | `MC-02` | TO-02 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2023-2727, CVE-2021-25735 | Bỏ qua Admission Webhook / ImagePolicyWebhook qua ephemeralContainers hoặc UPDATE |
| `CSEED-04` | ORCH | `MC-03` | TO-10 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2022-3172, CVE-2020-8559 | Rò rỉ xác thực và chiếm quyền qua chuyển hướng 3xx từ Aggregated API / Node Proxy |
| `CSEED-05` | ORCH | `MC-03` | TO-10 | S1/D2/V0 | `CVE_API_VERIFIED` | CVE-2018-1002105, CVE-2022-3294 | Xác thực Kubelet API (CLI override), NodeRestriction và kênh proxy nâng cấp |
| `CSEED-06` | ORCH | `MC-04` | TO-02 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2024-10220, CVE-2025-1767 | Thực thi lệnh và đọc tệp node thông qua volume type gitRepo không bị cấm |
| `CSEED-07` | ORCH | `MC-27` | TO-08 | S2/D2/V0 | `NON_CVE_OPERATIONAL_CONTROL` | Falco Threat Model / io_uring | Vô hiệu hóa hoặc làm mù giám sát runtime Falco từ mặt phẳng điều phối (Nhánh 1) |
| `CSEED-08` | ENGINE | `MC-06` | TO-14 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2025-31133, CVE-2025-52565, CVE-2025-52881 | Vượt bảo vệ maskedPaths và chuyển hướng ghi procfs trong runc |
| `CSEED-09` | ENGINE | `MC-08` | TO-13 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2024-40635, CVE-2023-25173 | Tràn số UID 32-bit và gán dư supplementary groups trên containerd (Tách 11a) |
| `CSEED-10` | ENGINE | `MC-08` | TO-06 | S2/D1/V1 | `CVE_API_VERIFIED` | CVE-2024-25621 | Quyền thư mục trạng thái /var/lib/containerd quá rộng làm lộ dữ liệu cục bộ (Tách 11b) |
| `CSEED-11` | ENGINE | `MC-08` | TO-13 | S2/D1/V1 | `CVE_API_VERIFIED` | CVE-2022-0811 | Tiêm tham số kernel sysctl qua CRI-O khi khởi tạo Pod (Tách 12a) |
| `CSEED-12` | ENGINE | `MC-09` | TO-14 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2024-23651, CVE-2024-23652 | Tranh chấp cache mount và xóa tệp host trong quá trình build BuildKit (Tách 12b) |
| `CSEED-13` | NET | `MC-11` | TO-11 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2020-8558 | Vượt ranh giới loopback node (127.0.0.1) do kube-proxy route_localnet |
| `CSEED-14` | NET | `MC-11` | TO-10 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2023-30464 | Toàn vẹn phân giải tên CoreDNS và phòng chống đầu độc bộ nhớ đệm DNS |
| `CSEED-15` | NET | `MC-12` | TO-11 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2024-42488, CVE-2024-28248, CVE-2023-34242 | Hiệu lực thực thi CNI NetworkPolicy, L7 Cilium Policy và ReferenceGrant chéo namespace |
| `CSEED-16` | NET | `MC-13` | TO-05 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2024-28249, CVE-2024-25630 | Lọt lưu lượng bản rõ trên kênh mã hóa liên node IPsec/WireGuard của CNI (Tách 17a) |
| `CSEED-17` | NET | `MC-13` | TO-15 | S2/D1/V1 | `CVE_API_VERIFIED` | CVE-2024-33522 | Leo thang đặc quyền cục bộ qua nhị phân cài đặt Calico CNI mang bit SUID (Tách 17b) |
| `CSEED-18` | MESH | `MC-16` | TO-05 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2022-21654 | Hiệu lực mTLS STRICT, xác minh danh tính SPIFFE SAN và cache chứng thư trên Mesh |
| `CSEED-19` | MESH | `MC-17` | TO-12 | S1/D1/V1 | `CVE_API_VERIFIED` | CVE-2023-35945, CVE-2023-44487, CVE-2022-29225 | Chống từ chối dịch vụ HTTP/2 (RST_STREAM/GOAWAY, Rapid Reset) trên Envoy/Ingress (RW-12) |
| `CSEED-20` | STORAGE | `MC-18` | TO-06 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2021-25741, CVE-2017-1002101 | Thoát ranh giới hệ thống tệp host qua volume subPath và symlink race trên kubelet (RW-14) |
| `CSEED-21` | STORAGE | `MC-18` | TO-06 | S2/D1/V1 | `CVE_API_VERIFIED` | CVE-2022-23648 | Rò rỉ hệ thống tệp host qua volume khai báo trong OCI image manifest (containerd) |
| `CSEED-22` | STORAGE | `MC-19` | TO-06 | S2/D2/V1 | `CVE_API_VERIFIED` | CVE-2026-3864, CVE-2026-3865, CVE-2019-11255 | Cô lập đường dẫn subDir và xác thực clone/snapshot trên CSI Driver & Sidecar |
| `CSEED-23` | IMAGE | `MC-21` | TO-16 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2019-16097, CVE-2024-22278, CVE-2023-20902 | Kiểm soát phân quyền quản trị, metadata và jobservice trên Container Registry (Harbor) |
| `CSEED-24` | IMAGE | `MC-23` | TO-17 | S2/D1/V1 | `CVE_API_VERIFIED` | CVE-2022-24348 | Đọc tệp ngoài phạm vi qua symlink Helm chart trên Argo CD repo-server (CVE-2022-24348) |
| `CSEED-25` | IMAGE | `MC-21` | TO-12 | S1/D1/V1 | `CVE_API_VERIFIED` | CVE-2023-2253 | Bảo vệ endpoint Registry /v2/_catalog khỏi cạn kiệt bộ nhớ (Tách 29b) |
| `CSEED-26` | HOST | `MC-24` | TO-15 | S1/D1/V1 | `CVE_API_VERIFIED` | CVE-2022-0847 | Ghi đè tệp read-only từ container qua lỗi page cache Linux Kernel (Dirty Pipe) |
| `CSEED-27` | HOST | `MC-25` | TO-15 | S1/D2/V1 | `CVE_API_VERIFIED` | CVE-2023-0386, CVE-2023-2640, CVE-2021-3493 | Kiểm soát unprivileged user namespace và OverlayFS copy-up/xattr trên kernel node |
| `CSEED-28` | HOST | `MC-26` | TO-15 | S2/D2/V0 | `CVE_API_VERIFIED` | CVE-2023-32233, CVE-2024-1086, CVE-2021-22555 | Hiệu lực Seccomp (Seccomp: 2) chặn unshare(CLONE_NEWUSER) tách biệt với CAP_NET_ADMIN |
| `CSEED-36` | HOST | `MC-27` | TO-08 | S1/D2/V0 | `NON_CVE_THREAT_MODEL` | Falco Threat Model / io_uring | Điểm mù giám sát Falco eBPF (sys_enter/sys_exit) trước thao tác bất đồng bộ io_uring (Nhánh 2) |

## 4. Danh sách 7 Chuỗi Xuyên 3–4 Lớp (`CROSS_LAYER_CHAIN` — kèm `chain_preconditions`)
| Seed ID | Miền | `WHERE_Op` | TO | Căn cứ CVE | Điều kiện tiên quyết (`foothold` & `handoff`) |
|---|---|---|---|---|---|
| `CSEED-29` | MESH | `NET → MESH → ORCH` | TO-02 | CVE-2025-1974 | **Foothold:** Pod thường không đặc quyền trong namespace tenant bất kỳ · **Handoff:** webhook endpoint reachable (NET->MESH); controller SA token (MESH->ORCH) |
| `CSEED-30` | IMAGE | `NET → ORCH → ENGINE → HOST` | TO-17 | CVE-2024-31989, CVE-2022-0492 | **Foothold:** Pod thường ở namespace khác trong cụm · **Handoff:** Redis port 6379 write access (NET->ORCH); synced Pod spec with CAP_SYS_ADMIN (ORCH->ENGINE); cgroup v1 release_agent write (ENGINE->HOST) |
| `CSEED-31` | ENGINE | `ORCH → NET → ENGINE → HOST` | TO-14 | CVE-2024-48921, CVE-2020-15257 | **Foothold:** Tài khoản developer/CI có quyền create PolicyException + create Pod trong dev-ns · **Handoff:** PolicyException bypass (ORCH->NET); host network namespace socket access (NET->ENGINE); shim API exec on host (ENGINE->HOST) |
| `CSEED-32` | STORAGE | `MESH → ORCH → STORAGE → HOST` | TO-06 | CVE-2023-5043, CVE-2025-62878 | **Foothold:** Tài khoản tenant có quyền create/update Ingress trong namespace ứng dụng · **Handoff:** controller RCE (MESH->ORCH); harvested storage-admin token Secret (ORCH->STORAGE); provisioned host path traversal via PVC (STORAGE->HOST) |
| `CSEED-33` | IMAGE | `ORCH → ENGINE → HOST` | TO-16 | CVE-2023-47630, CVE-2024-21626, CVE-2023-2250 | **Foothold:** Tài khoản CI/developer có quyền deploy Pod dùng tag ảnh trong namespace · **Handoff:** unverified image digest admitted (ORCH->ENGINE); host filesystem fd escape (ENGINE->HOST); controller token bind cluster-admin (HOST->ORCH) |
| `CSEED-34` | STORAGE | `NET → STORAGE → HOST → ORCH` | TO-04 | CVE-2021-36779, CVE-2023-2250 | **Foothold:** Pod thường không đặc quyền trong cụm · **Handoff:** internal storage API reachability (NET->STORAGE); root binary execution on worker node (STORAGE->HOST); node token RBAC bind (HOST->ORCH) |
| `CSEED-35` | MESH | `ORCH → NET → MESH` | TO-03 | CVE-2020-8554, CVE-2021-25740, CVE-2021-31920 | **Foothold:** Workload có quyền create/patch Services (externalIPs) hoặc EndpointSlice trong namespace · **Handoff:** hijacked Service/EndpointSlice routing (ORCH->NET); gateway-originated traffic reaching Envoy (NET->MESH) |

## 5. Danh sách loại trừ (`excluded_candidates.json`)
- Ghi nhận **12** mục loại trừ (`OUT_OF_SCOPE_APP_CODE`, `OUT_OF_SCOPE_CLOUD_IAM`, `OUT_OF_SCOPE_HARDWARE`, `DUPLICATE_NO_NEW_MECHANISM`).
