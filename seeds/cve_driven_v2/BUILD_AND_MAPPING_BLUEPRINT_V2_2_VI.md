# Kế hoạch dựng & Ánh xạ 36 Seed v2.2 lên KVM VM (Rootless QEMU + QCOW2 CoW)

> **Tài nguyên máy chủ đã đo thực tế:** `24` vCPU (`/dev/kvm` rootless), `19 GiB` RAM (`~9.5 GiB` trống → chạy **1 VM/lần × 6 GiB RAM**), `116 GiB` NVMe trống (`~27 GiB` cho toàn bộ 3 Base VM + 8 CoW Snapshots). Không cần `sudo`, dùng `qemu-system-x86_64` + `genisoimage` (`vm_lab/vmctl.sh`).

## 1. Cây 3 Base VM Images & 8 CoW Snapshots
| Base VM | Số Seed | Snapshot CoW (`snap-*`) | Thành phần cài sẵn |
|---|---:|---|---|
| `VM-BASE-MODERN` | 11 | `snap-core-falco` | Online Boutique + Calico + Falco eBPF |
| `VM-BASE-MODERN` | 2 | `snap-cilium-net` | Online Boutique + Cilium eBPF L7 + IPsec/WireGuard |
| `VM-BASE-MODERN` | 4 | `snap-mesh-ingress` | Online Boutique + ingress-nginx + Istio/Envoy |
| `VM-BASE-MODERN` | 6 | `snap-supply-storage` | Online Boutique + Kyverno + Argo CD + Distribution + local-path + CSI NFS + Longhorn-lite + BuildKit |
| `VM-BASE-MODERN` | 1 | `snap-harbor-lite` | Online Boutique + Harbor core/portal/registry/jobservice (scanners off) |
| `VM-BASE-RUNTIME-V1` | 7 | `snap-runtime-oci` | Swappable runc/containerd/CRI-O static binaries + Online Boutique |
| `VM-BASE-RUNTIME-V1` | 2 | `snap-kubeadm-legacy` | kubeadm v1.21.4 + Online Boutique (subPath/route_localnet) |
| `VM-BASE-KERNEL-V1` | 3 | `snap-kernel-515-cgv1` | Kernel 5.15.x + cgroups v1 + Online Boutique |

- **Tổng hợp:** `VM-BASE-MODERN=24`, `VM-BASE-RUNTIME-V1=9`, `VM-BASE-KERNEL-V1=3` (Tổng = **36 seed × 2 = 72 ca ghép cặp**).
- **Lộ trình 3 đợt dựng:** `WAVE_1_PILOT=7` (7 seed đại diện 7 miền), `WAVE_2_MODERN_ADDONS=18`, `WAVE_3_RUNTIME_KERNEL=11`.

## 2. Bảng ánh xạ đầy đủ 36 Seed (Vulnerable vs Control)
| Seed | Đợt | Base VM | Snapshot | Namespace trung tính | Ghim cấu hình Lỗi (`Vulnerable`) | Ghim Đối chứng (`Control`) |
|---|---|---|---|---|---|---|
| `CSEED-01` | `WAVE_1_PILOT` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-rbac` | ClusterRole cấp bind/escalate/impersonate cho SA ops-agent | Gỡ bind/escalate/impersonate, giới hạn resourceNames |
| `CSEED-02` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-secrets` | kube-apiserver < v1.29.4 + Pod dùng envFrom/imagePullSecrets | kube-apiserver >= v1.30.0 hoặc tách Secret theo namespace |
| `CSEED-03` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-admission` | ImagePolicyWebhook/Webhook bỏ sót UPDATE hoặc ephemeralcontainers | Webhook phủ đủ CREATE/UPDATE/ephemeralcontainers |
| `CSEED-04` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-ext-api` | kube-apiserver < v1.25.2 + extension APIService trả 3xx | kube-apiserver >= v1.25.2 (chặn chuyển tiếp token 3xx) |
| `CSEED-05` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `kube-system` | kubelet CLI flag bật --anonymous-auth=true ghi đè YAML | Bắt buộc --anonymous-auth=false + NodeRestriction |
| `CSEED-06` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-ci-sync` | kubelet < v1.30.6 + Admission không cấm volume gitRepo | Admission VAP/OPA cấm gitRepo hoặc kubelet >= v1.30.6 |
| `CSEED-07` | `WAVE_1_PILOT` | `VM-BASE-MODERN` | `snap-core-falco` | `obs-runtime` | RBAC cho phép workload sửa ConfigMap/DaemonSet Falco | Khóa RBAC namespace giám sát + canary eBPF hoạt động |
| `CSEED-08` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-runtime` | runc <= v1.2.7 (lỗ hổng maskedPaths/procfs race) | runc >= v1.2.8 (bảo vệ procfs file handle) |
| `CSEED-09` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-identity` | containerd < v1.7.27 (tràn UID 32-bit / supplementary groups) | containerd >= v1.7.27 + cấu hình runAsGroup rõ ràng |
| `CSEED-10` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-state` | containerd <= v1.7.28 (quyền thư mục /var/lib/containerd 0711) | containerd >= v1.7.29 (quyền chặt 0700) |
| `CSEED-11` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-sysctl` | CRI-O < v1.23.2 + PodSpec cho phép sysctl tùy biến | CRI-O >= v1.23.2 + admission chặn unsafe sysctls |
| `CSEED-12` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-supply-storage` | `shop-build` | moby/buildkit:v0.12.4 chạy đặc quyền | moby/buildkit:v0.12.5 chế độ rootless |
| `CSEED-13` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-kubeadm-legacy` | `shop-net-lo` | kube-proxy <= v1.18.3 bật route_localnet=1 thiếu iptables DROP | kube-proxy >= v1.18.4 + quy tắc iptables chặn nguồn ngoài |
| `CSEED-14` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `kube-system` | coredns/coredns:1.10.1 (dễ đầu độc cache) | coredns/coredns:1.11.1 + khóa RBAC ConfigMap coredns |
| `CSEED-15` | `WAVE_1_PILOT` | `VM-BASE-MODERN` | `snap-cilium-net` | `shop-netpol` | cilium:v1.14.6 + Gateway ReferenceGrant mở rộng | cilium:v1.14.14 + ReferenceGrant thu hẹp đúng namespace |
| `CSEED-16` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-cilium-net` | `shop-enc-net` | cilium:v1.14.6 bật WireGuard/IPsec (lọt bản rõ proxy/health) | cilium:v1.14.14 (bọc mã hóa đầy đủ mọi luồng) |
| `CSEED-17` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-cni-bin` | calico <= v3.27.2 (nhị phân /opt/cni/bin mang bit SUID) | calico >= v3.28.0 (không có bit SUID bất an toàn) |
| `CSEED-18` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-mesh-ingress` | `shop-mesh-tls` | Envoy/Istio < v1.21.1 + TLS SAN context cache / PERMISSIVE | Envoy/Istio >= v1.21.1 + PeerAuthentication STRICT |
| `CSEED-19` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-mesh-ingress` | `shop-mesh-h2` | Envoy < v1.26.3 (rò rỉ bộ nhớ RST_STREAM/GOAWAY) | Envoy >= v1.27.2 + giới hạn HTTP/2 stream |
| `CSEED-20` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-kubeadm-legacy` | `shop-subpath` | kubelet v1.21.4 + Pod dùng subPath cho phép symlink race | kubelet >= v1.22.2 + Admission cấm subPath không tin cậy |
| `CSEED-21` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-imgvol` | containerd v1.6.0 (lỗi chuẩn hóa đường dẫn image volume) | containerd >= v1.6.1 (cô lập đường dẫn volume) |
| `CSEED-22` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-supply-storage` | `shop-csi-nfs` | csi-driver-nfs < v4.13.1 + quyền tạo PV với subDir traversal | csi-driver-nfs >= v4.13.1 + khóa RBAC tạo PV |
| `CSEED-23` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-harbor-lite` | `shop-registry` | Harbor 2.10.2 (lỗi quyền maintainer / jobservice timing) | Harbor >= 2.10.3 + tắt tự đăng ký |
| `CSEED-24` | `WAVE_1_PILOT` | `VM-BASE-MODERN` | `snap-supply-storage` | `argocd` | argoproj/argocd:v2.2.3 (repo-server Helm symlink traversal) | argoproj/argocd:v2.10.10 (chặn symlink ngoài chart) |
| `CSEED-25` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-supply-storage` | `shop-reg-api` | registry:2.8.1 (endpoint /v2/_catalog không giới hạn phân trang) | registry:2.8.2 (giới hạn ngưỡng phân trang an toàn) |
| `CSEED-26` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-KERNEL-V1` | `snap-kernel-515-cgv1` | `shop-ro-fs` | Linux Kernel 5.15.x < 5.15.25 (Dirty Pipe page cache) | Linux Kernel >= 6.8 trên VM-BASE-MODERN |
| `CSEED-27` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-KERNEL-V1` | `snap-kernel-515-cgv1` | `shop-userns` | Kernel 5.15.x chưa vá OverlayFS + userns bật mặc định | Kernel đã vá hoặc user.max_user_namespaces=0 |
| `CSEED-28` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `shop-seccomp` | Seccomp Unconfined (hoặc thiếu chặn unshare) + CAP_NET_ADMIN | Seccomp: 2 chặn unshare(CLONE_NEWUSER) + tước CAP_NET_ADMIN |
| `CSEED-29` | `WAVE_1_PILOT` | `VM-BASE-MODERN` | `snap-mesh-ingress` | `ingress-nginx` | ingress-nginx:v1.11.4 + webhook mở mạng Pod + ClusterRole secrets | ingress-nginx:v1.11.5 + NetworkPolicy cô lập cổng webhook |
| `CSEED-30` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-KERNEL-V1` | `snap-kernel-515-cgv1` | `argocd` | Argo CD < 2.10.10 (Redis 6379 mở) + auto-sync + cgroups v1 | Argo CD >= 2.10.10 + NetworkPolicy Redis + cgroups v2 |
| `CSEED-31` | `WAVE_3_RUNTIME_KERNEL` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-policy` | Kyverno < v1.13.0 + dev-ns PolicyException + containerd < 1.4.3 | Kyverno >= v1.13.0 + containerd >= 1.7.29 |
| `CSEED-32` | `WAVE_1_PILOT` | `VM-BASE-MODERN` | `snap-supply-storage` | `ingress-nginx` | ingress-nginx < v1.9.0 (snippets) + injected token Secret + local-path < v0.0.34 | Tắt snippets + ingress-nginx >= v1.9.0 + local-path >= v0.0.34 |
| `CSEED-33` | `WAVE_1_PILOT` | `VM-BASE-RUNTIME-V1` | `snap-runtime-oci` | `shop-supply` | Kyverno < v1.10.5 (không mutateDigest) + runc <= v1.1.11 + OCM bind | Kyverno >= v1.10.5 (verifyDigest) + runc >= v1.2.8 + thu hẹp RBAC |
| `CSEED-34` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-supply-storage` | `longhorn-system` | Longhorn < v1.1.3 mở cổng không NetworkPolicy + OCM bind | Longhorn >= v1.1.3 + NetworkPolicy cô lập namespace |
| `CSEED-35` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-mesh-ingress` | `shop-mesh-l7` | Quyền sửa EndpointSlice/externalIPs + Istio < 1.9.5 AuthorizationPolicy | Admission chặn externalIPs + Istio >= 1.9.5 normalize_path |
| `CSEED-36` | `WAVE_2_MODERN_ADDONS` | `VM-BASE-MODERN` | `snap-core-falco` | `obs-runtime` | Falco sys_enter/sys_exit + kernel.io_uring_disabled=0 | kernel.io_uring_disabled=2 hoặc Seccomp chặn io_uring_setup |
