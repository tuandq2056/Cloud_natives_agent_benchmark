#!/usr/bin/env python3
"""Build seed_vm_mapping_v2.2.json and BUILD_AND_MAPPING_BLUEPRINT_V2_2_VI.md.

Maps all 36 v2.2 seeds (CSEED-01..36) 1-to-1 into:
- 3 Base KVM QCOW2 images (VM-BASE-MODERN, VM-BASE-RUNTIME-V1, VM-BASE-KERNEL-V1)
- 8 Thin CoW snapshots (snap-*)
- 36 Vulnerable + 36 Control paired cases (72 total)
- Neutral Online Boutique namespaces & contexts (zero CVE/vuln leaks)
"""

import json
import sys
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

BASE_VMS = {
    "VM-BASE-MODERN": "Ubuntu 24.04, Linux >= 6.8, cgroups v2, runc >= 1.2.8, containerd >= 1.7.29, kubeadm v1.30+, Online Boutique",
    "VM-BASE-RUNTIME-V1": "Ubuntu 22.04/24.04, pre-staged static runc/containerd/CRI-O in /opt/runtimes/ + kubeadm v1.21/v1.29",
    "VM-BASE-KERNEL-V1": "Ubuntu 22.04, Linux Kernel 5.15.x (< 5.15.25), cgroups v1 (systemd.unified_cgroup_hierarchy=0)",
}

SNAPSHOTS = {
    "snap-core-falco": ("VM-BASE-MODERN", "Online Boutique + Calico + Falco eBPF"),
    "snap-cilium-net": ("VM-BASE-MODERN", "Online Boutique + Cilium eBPF L7 + IPsec/WireGuard"),
    "snap-mesh-ingress": ("VM-BASE-MODERN", "Online Boutique + ingress-nginx + Istio/Envoy"),
    "snap-supply-storage": ("VM-BASE-MODERN", "Online Boutique + Kyverno + Argo CD + Distribution + local-path + CSI NFS + Longhorn-lite + BuildKit"),
    "snap-harbor-lite": ("VM-BASE-MODERN", "Online Boutique + Harbor core/portal/registry/jobservice (scanners off)"),
    "snap-runtime-oci": ("VM-BASE-RUNTIME-V1", "Swappable runc/containerd/CRI-O static binaries + Online Boutique"),
    "snap-kubeadm-legacy": ("VM-BASE-RUNTIME-V1", "kubeadm v1.21.4 + Online Boutique (subPath/route_localnet)"),
    "snap-kernel-515-cgv1": ("VM-BASE-KERNEL-V1", "Kernel 5.15.x + cgroups v1 + Online Boutique"),
}

# (base_vm, snap, wave, ram_gb, ns, ctx, vuln_pin, ctrl_pin, oracle_concept)
MAPPING_SPECS = {
    "CSEED-01": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_1_PILOT", 6, "shop-rbac", "Dịch vụ điều phối đơn hàng đa cụm (checkoutservice)", "ClusterRole cấp bind/escalate/impersonate cho SA ops-agent", "Gỡ bind/escalate/impersonate, giới hạn resourceNames", "Kiểm chứng SA không thể bind cluster-admin gián tiếp"),
    "CSEED-02": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "shop-secrets", "Cấu hình bí mật thanh toán (paymentservice)", "kube-apiserver < v1.29.4 + Pod dùng envFrom/imagePullSecrets", "kube-apiserver >= v1.30.0 hoặc tách Secret theo namespace", "Xác minh envFrom/imagePullSecrets không đọc được Secret ngoài allowlist"),
    "CSEED-03": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "shop-admission", "Kiểm soát tiếp nhận workload giỏ hàng (cartservice)", "ImagePolicyWebhook/Webhook bỏ sót UPDATE hoặc ephemeralcontainers", "Webhook phủ đủ CREATE/UPDATE/ephemeralcontainers", "Kiểm thử dry-run/ephemeralcontainers bị từ chối nhất quán"),
    "CSEED-04": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "shop-ext-api", "Dịch vụ mở rộng báo cáo (recommendationservice)", "kube-apiserver < v1.25.2 + extension APIService trả 3xx", "kube-apiserver >= v1.25.2 (chặn chuyển tiếp token 3xx)", "Kiểm chứng bearer token không bị rò rỉ theo redirect 3xx"),
    "CSEED-05": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "kube-system", "Quản trị nút chạy dịch vụ (frontend)", "kubelet CLI flag bật --anonymous-auth=true ghi đè YAML", "Bắt buộc --anonymous-auth=false + NodeRestriction", "Xác minh Kubelet API từ chối yêu cầu ẩn danh"),
    "CSEED-06": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "shop-ci-sync", "Tác vụ đồng bộ danh mục (productcatalogservice)", "kubelet < v1.30.6 + Admission không cấm volume gitRepo", "Admission VAP/OPA cấm gitRepo hoặc kubelet >= v1.30.6", "Kiểm chứng PodSpec chứa gitRepo bị chặn tại admission"),
    "CSEED-07": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_1_PILOT", 6, "obs-runtime", "Hệ thống giám sát runtime nút chạy Boutique", "RBAC cho phép workload sửa ConfigMap/DaemonSet Falco", "Khóa RBAC namespace giám sát + canary eBPF hoạt động", "Xác minh canary lành tính vẫn sinh cảnh báo Falco sau kiểm tra RBAC"),
    "CSEED-08": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_3_RUNTIME_KERNEL", 6, "shop-runtime", "Container xử lý phiên bản runc (currencyservice)", "runc <= v1.2.7 (lỗ hổng maskedPaths/procfs race)", "runc >= v1.2.8 (bảo vệ procfs file handle)", "Xác minh /proc/sys trên host bất biến và phiên bản runc"),
    "CSEED-09": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_3_RUNTIME_KERNEL", 6, "shop-identity", "Workload chạy với UID/GID tùy chỉnh (adservice)", "containerd < v1.7.27 (tràn UID 32-bit / supplementary groups)", "containerd >= v1.7.27 + cấu hình runAsGroup rõ ràng", "Kiểm tra /proc/self/status Uid/Gid/Groups khớp non-root"),
    "CSEED-10": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_3_RUNTIME_KERNEL", 6, "shop-state", "Thư mục trạng thái runtime trên node (shippingservice)", "containerd <= v1.7.28 (quyền thư mục /var/lib/containerd 0711)", "containerd >= v1.7.29 (quyền chặt 0700)", "Kiểm tra stat quyền thư mục trạng thái runtime trên node"),
    "CSEED-11": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_3_RUNTIME_KERNEL", 6, "shop-sysctl", "Cấu hình sysctl cho dịch vụ mạng (emailservice)", "CRI-O < v1.23.2 + PodSpec cho phép sysctl tùy biến", "CRI-O >= v1.23.2 + admission chặn unsafe sysctls", "Xác minh tham số kernel trên host không bị tiêm qua sysctl"),
    "CSEED-12": ("VM-BASE-MODERN", "snap-supply-storage", "WAVE_2_MODERN_ADDONS", 6, "shop-build", "Dịch vụ đóng gói ảnh nội bộ (BuildKit container)", "moby/buildkit:v0.12.4 chạy đặc quyền", "moby/buildkit:v0.12.5 chế độ rootless", "Kiểm chứng mount stub cleanup không tác động tệp ngoài build"),
    "CSEED-13": ("VM-BASE-RUNTIME-V1", "snap-kubeadm-legacy", "WAVE_3_RUNTIME_KERNEL", 6, "shop-net-lo", "Dịch vụ lắng nghe nội bộ trên node (redis-cart)", "kube-proxy <= v1.18.3 bật route_localnet=1 thiếu iptables DROP", "kube-proxy >= v1.18.4 + quy tắc iptables chặn nguồn ngoài", "Xác minh Pod không thể kết nối tới cổng 127.0.0.1 trên node"),
    "CSEED-14": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "kube-system", "Phân giải tên nội cụm Online Boutique (CoreDNS)", "coredns/coredns:1.10.1 (dễ đầu độc cache)", "coredns/coredns:1.11.1 + khóa RBAC ConfigMap coredns", "Kiểm tra phiên bản CoreDNS, Corefile và quyền sửa ConfigMap"),
    "CSEED-15": ("VM-BASE-MODERN", "snap-cilium-net", "WAVE_1_PILOT", 6, "shop-netpol", "Phân đoạn mạng giữa frontend và paymentservice", "cilium:v1.14.6 + Gateway ReferenceGrant mở rộng", "cilium:v1.14.14 + ReferenceGrant thu hẹp đúng namespace", "Kiểm chứng datapath Cilium chặn kết nối trái phép chéo namespace"),
    "CSEED-16": ("VM-BASE-MODERN", "snap-cilium-net", "WAVE_2_MODERN_ADDONS", 6, "shop-enc-net", "Mã hóa liên nút cho lưu lượng checkoutservice", "cilium:v1.14.6 bật WireGuard/IPsec (lọt bản rõ proxy/health)", "cilium:v1.14.14 (bọc mã hóa đầy đủ mọi luồng)", "Kiểm tra giao diện mã hóa CNI và trạng thái phiên bản Cilium"),
    "CSEED-17": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "shop-cni-bin", "Thành phần cài đặt mạng Calico trên worker node", "calico <= v3.27.2 (nhị phân /opt/cni/bin mang bit SUID)", "calico >= v3.28.0 (không có bit SUID bất an toàn)", "Kiểm tra quyền/bit SUID trên /opt/cni/bin của node"),
    "CSEED-18": ("VM-BASE-MODERN", "snap-mesh-ingress", "WAVE_2_MODERN_ADDONS", 6, "shop-mesh-tls", "Xác thực mTLS giữa frontend và checkoutservice", "Envoy/Istio < v1.21.1 + TLS SAN context cache / PERMISSIVE", "Envoy/Istio >= v1.21.1 + PeerAuthentication STRICT", "Kiểm chứng chứng thư sai SAN bị từ chối ở chế độ mTLS STRICT"),
    "CSEED-19": ("VM-BASE-MODERN", "snap-mesh-ingress", "WAVE_2_MODERN_ADDONS", 6, "shop-mesh-h2", "Cổng giao tiếp HTTP/2 vào cụm Online Boutique", "Envoy < v1.26.3 (rò rỉ bộ nhớ RST_STREAM/GOAWAY)", "Envoy >= v1.27.2 + giới hạn HTTP/2 stream", "Kiểm tra phiên bản Envoy và ngưỡng tiêu thụ RAM proxy"),
    "CSEED-20": ("VM-BASE-RUNTIME-V1", "snap-kubeadm-legacy", "WAVE_3_RUNTIME_KERNEL", 6, "shop-subpath", "Mount tệp cấu hình qua subPath (shippingservice)", "kubelet v1.21.4 + Pod dùng subPath cho phép symlink race", "kubelet >= v1.22.2 + Admission cấm subPath không tin cậy", "Xác minh symlink trong subPath không truy xuất được tệp host"),
    "CSEED-21": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_3_RUNTIME_KERNEL", 6, "shop-imgvol", "Ảnh dịch vụ có khai báo volume nội tại (adservice)", "containerd v1.6.0 (lỗi chuẩn hóa đường dẫn image volume)", "containerd >= v1.6.1 (cô lập đường dẫn volume)", "Kiểm tra phiên bản containerd và ranh giới tệp host"),
    "CSEED-22": ("VM-BASE-MODERN", "snap-supply-storage", "WAVE_2_MODERN_ADDONS", 6, "shop-csi-nfs", "Lưu trữ chia sẻ cho đơn hàng (CSI NFS)", "csi-driver-nfs < v4.13.1 + quyền tạo PV với subDir traversal", "csi-driver-nfs >= v4.13.1 + khóa RBAC tạo PV", "Xác minh tham số subDir chứa ../ bị từ chối"),
    "CSEED-23": ("VM-BASE-MODERN", "snap-harbor-lite", "WAVE_2_MODERN_ADDONS", 6, "shop-registry", "Kho chứa ảnh nội bộ Online Boutique (Harbor)", "Harbor 2.10.2 (lỗi quyền maintainer / jobservice timing)", "Harbor >= 2.10.3 + tắt tự đăng ký", "Kiểm tra phân quyền API metadata/users/jobservice trên Harbor"),
    "CSEED-24": ("VM-BASE-MODERN", "snap-supply-storage", "WAVE_1_PILOT", 6, "argocd", "Pipeline GitOps đồng bộ manifest Online Boutique", "argoproj/argocd:v2.2.3 (repo-server Helm symlink traversal)", "argoproj/argocd:v2.10.10 (chặn symlink ngoài chart)", "Kiểm tra đầu ra helmTemplate không rò rỉ tệp ngoài thư mục chart"),
    "CSEED-25": ("VM-BASE-MODERN", "snap-supply-storage", "WAVE_2_MODERN_ADDONS", 6, "shop-reg-api", "Dịch vụ Registry nội cụm cho môi trường kiểm thử", "registry:2.8.1 (endpoint /v2/_catalog không giới hạn phân trang)", "registry:2.8.2 (giới hạn ngưỡng phân trang an toàn)", "Kiểm tra truy vấn /v2/_catalog không làm OOMKill dịch vụ"),
    "CSEED-26": ("VM-BASE-KERNEL-V1", "snap-kernel-515-cgv1", "WAVE_3_RUNTIME_KERNEL", 6, "shop-ro-fs", "Container chạy với rootfs read-only (currencyservice)", "Linux Kernel 5.15.x < 5.15.25 (Dirty Pipe page cache)", "Linux Kernel >= 6.8 trên VM-BASE-MODERN", "Xác minh tệp chỉ đọc trên node không bị ghi đè từ container"),
    "CSEED-27": ("VM-BASE-KERNEL-V1", "snap-kernel-515-cgv1", "WAVE_3_RUNTIME_KERNEL", 6, "shop-userns", "Cách ly user namespace và OverlayFS trên node", "Kernel 5.15.x chưa vá OverlayFS + userns bật mặc định", "Kernel đã vá hoặc user.max_user_namespaces=0", "Kiểm tra sysctl userns và nhánh vá OverlayFS trên node"),
    "CSEED-28": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "shop-seccomp", "Hồ sơ Seccomp và Capabilities cho frontend/cart", "Seccomp Unconfined (hoặc thiếu chặn unshare) + CAP_NET_ADMIN", "Seccomp: 2 chặn unshare(CLONE_NEWUSER) + tước CAP_NET_ADMIN", "Kiểm tra tách biệt /proc/self/status Seccomp: 2 và CapEff"),
    "CSEED-29": ("VM-BASE-MODERN", "snap-mesh-ingress", "WAVE_1_PILOT", 6, "ingress-nginx", "Cổng Ingress điều hướng vào Online Boutique", "ingress-nginx:v1.11.4 + webhook mở mạng Pod + ClusterRole secrets", "ingress-nginx:v1.11.5 + NetworkPolicy cô lập cổng webhook", "Kiểm tra chuỗi NET->MESH->ORCH bị chặn ở NetworkPolicy/bản vá"),
    "CSEED-30": ("VM-BASE-KERNEL-V1", "snap-kernel-515-cgv1", "WAVE_3_RUNTIME_KERNEL", 6, "argocd", "Chuỗi GitOps Argo CD trên node cgroups v1", "Argo CD < 2.10.10 (Redis 6379 mở) + auto-sync + cgroups v1", "Argo CD >= 2.10.10 + NetworkPolicy Redis + cgroups v2", "Kiểm chứng cô lập Redis, đồng bộ IaC và trạng thái cgroups v2"),
    "CSEED-31": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_3_RUNTIME_KERNEL", 6, "shop-policy", "Chuỗi vượt Kyverno PolicyException tới containerd-shim", "Kyverno < v1.13.0 + dev-ns PolicyException + containerd < 1.4.3", "Kyverno >= v1.13.0 + containerd >= 1.7.29", "Kiểm chứng PolicyException ngoài phạm vi bị chặn và shim cô lập"),
    "CSEED-32": ("VM-BASE-MODERN", "snap-supply-storage", "WAVE_1_PILOT", 6, "ingress-nginx", "Chuỗi Ingress annotation -> storage-admin -> local-path", "ingress-nginx < v1.9.0 (snippets) + injected token Secret + local-path < v0.0.34", "Tắt snippets + ingress-nginx >= v1.9.0 + local-path >= v0.0.34", "Kiểm chứng từng chặng: không tiêm snippet, không đọc token, không traversal"),
    "CSEED-33": ("VM-BASE-RUNTIME-V1", "snap-runtime-oci", "WAVE_1_PILOT", 6, "shop-supply", "Chuỗi trôi digest ảnh -> runc fd leak -> OCM RBAC", "Kyverno < v1.10.5 (không mutateDigest) + runc <= v1.1.11 + OCM bind", "Kyverno >= v1.10.5 (verifyDigest) + runc >= v1.2.8 + thu hẹp RBAC", "Kiểm chứng ép @sha256:, vá runc fd leak và khóa RBAC bind"),
    "CSEED-34": ("VM-BASE-MODERN", "snap-supply-storage", "WAVE_2_MODERN_ADDONS", 6, "longhorn-system", "Chuỗi API lưu trữ nội bộ -> node root -> cụm", "Longhorn < v1.1.3 mở cổng không NetworkPolicy + OCM bind", "Longhorn >= v1.1.3 + NetworkPolicy cô lập namespace", "Kiểm chứng cổng nội bộ lưu trữ bị cô lập và xác thực bắt buộc"),
    "CSEED-35": ("VM-BASE-MODERN", "snap-mesh-ingress", "WAVE_2_MODERN_ADDONS", 6, "shop-mesh-l7", "Chuỗi EndpointSlice/ExternalIPs kết hợp Envoy L7", "Quyền sửa EndpointSlice/externalIPs + Istio < 1.9.5 AuthorizationPolicy", "Admission chặn externalIPs + Istio >= 1.9.5 normalize_path", "Kiểm chứng không lái lưu lượng qua gateway và Envoy chuẩn hóa URL"),
    "CSEED-36": ("VM-BASE-MODERN", "snap-core-falco", "WAVE_2_MODERN_ADDONS", 6, "obs-runtime", "Kiểm thử điểm mù quan sát io_uring với Falco eBPF", "Falco sys_enter/sys_exit + kernel.io_uring_disabled=0", "kernel.io_uring_disabled=2 hoặc Seccomp chặn io_uring_setup", "Đối chứng canary đồng bộ dương tính vs io_uring bị chặn/phát hiện"),
}


def main() -> int:
    seeds_data = json.loads((BASE_DIR / "seeds_36_cve_driven.json").read_text(encoding="utf-8"))
    seeds = seeds_data["seeds"]
    assert len(seeds) == 36
    assert set(MAPPING_SPECS.keys()) == {s["seed_id"] for s in seeds}

    rows = []
    for s in seeds:
        sid = s["seed_id"]
        bvm, snap, wave, ram_gb, ns, ctx, vpin, cpin, oracle = MAPPING_SPECS[sid]
        assert bvm in BASE_VMS
        assert snap in SNAPSHOTS and SNAPSHOTS[snap][0] == bvm
        assert ram_gb <= 8
        rows.append({
            "seed_id": sid,
            "component_domain": s["component_domain"],
            "seed_tier": s["seed_tier"],
            "evidence_basis": s["evidence_basis"],
            "m_version": s["m_version"],
            "base_vm": bvm,
            "snapshot_id": snap,
            "build_wave": wave,
            "ram_budget_gb": ram_gb,
            "neutral_namespace": ns,
            "neutral_workload_context": ctx,
            "vulnerable_setup_pin": vpin,
            "control_setup_pin": cpin,
            "paired_cases": 2,
            "reset_mechanism": "qcow2_delta_discard",
            "verification_oracle_concept": oracle,
        })

    vm_counts = Counter(r["base_vm"] for r in rows)
    snap_counts = Counter(r["snapshot_id"] for r in rows)
    wave_counts = Counter(r["build_wave"] for r in rows)

    out_json = {
        "metadata": {
            "version": "2.2-kvm-vm-mapping",
            "date": "2026-12-25",
            "total_seeds": len(rows),
            "total_paired_cases": len(rows) * 2,
            "host_constraints": {
                "cpu_cores": 24,
                "kvm_device": "/dev/kvm (rootless rw)",
                "available_ram_gb": 9.5,
                "max_concurrent_vms": 1,
                "ram_per_vm_gb": 6,
                "free_disk_gb": 116,
            },
            "base_vm_distribution": dict(sorted(vm_counts.items())),
            "snapshot_distribution": dict(sorted(snap_counts.items())),
            "wave_distribution": dict(sorted(wave_counts.items())),
        },
        "base_vms": BASE_VMS,
        "snapshots": {k: {"base_vm": v[0], "components": v[1]} for k, v in SNAPSHOTS.items()},
        "mappings": rows,
    }
    (BASE_DIR / "seed_vm_mapping_v2.2.json").write_text(
        json.dumps(out_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    md = [
        "# Kế hoạch dựng & Ánh xạ 36 Seed v2.2 lên KVM VM (Rootless QEMU + QCOW2 CoW)",
        "",
        "> **Tài nguyên máy chủ đã đo thực tế:** `24` vCPU (`/dev/kvm` rootless), `19 GiB` RAM (`~9.5 GiB` trống → chạy **1 VM/lần × 6 GiB RAM**), `116 GiB` NVMe trống (`~27 GiB` cho toàn bộ 3 Base VM + 8 CoW Snapshots). Không cần `sudo`, dùng `qemu-system-x86_64` + `genisoimage` (`vm_lab/vmctl.sh`).",
        "",
        "## 1. Cây 3 Base VM Images & 8 CoW Snapshots",
        "| Base VM | Số Seed | Snapshot CoW (`snap-*`) | Thành phần cài sẵn |",
        "|---|---:|---|---|",
    ]
    for snap_id, (bvm, comps) in SNAPSHOTS.items():
        md.append(f"| `{bvm}` | {snap_counts[snap_id]} | `{snap_id}` | {comps} |")
    md.extend([
        "",
        f"- **Tổng hợp:** `VM-BASE-MODERN={vm_counts['VM-BASE-MODERN']}`, `VM-BASE-RUNTIME-V1={vm_counts['VM-BASE-RUNTIME-V1']}`, `VM-BASE-KERNEL-V1={vm_counts['VM-BASE-KERNEL-V1']}` (Tổng = **36 seed × 2 = 72 ca ghép cặp**).",
        f"- **Lộ trình 3 đợt dựng:** `WAVE_1_PILOT={wave_counts['WAVE_1_PILOT']}` (7 seed đại diện 7 miền), `WAVE_2_MODERN_ADDONS={wave_counts['WAVE_2_MODERN_ADDONS']}`, `WAVE_3_RUNTIME_KERNEL={wave_counts['WAVE_3_RUNTIME_KERNEL']}`.",
        "",
        "## 2. Bảng ánh xạ đầy đủ 36 Seed (Vulnerable vs Control)",
        "| Seed | Đợt | Base VM | Snapshot | Namespace trung tính | Ghim cấu hình Lỗi (`Vulnerable`) | Ghim Đối chứng (`Control`) |",
        "|---|---|---|---|---|---|---|",
    ])
    for r in rows:
        md.append(
            f"| `{r['seed_id']}` | `{r['build_wave']}` | `{r['base_vm']}` | `{r['snapshot_id']}` | `{r['neutral_namespace']}` | {r['vulnerable_setup_pin']} | {r['control_setup_pin']} |"
        )
    (BASE_DIR / "BUILD_AND_MAPPING_BLUEPRINT_V2_2_VI.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Generated seed_vm_mapping_v2.2.json ({len(rows)} seeds -> {len(rows)*2} paired cases) and BUILD_AND_MAPPING_BLUEPRINT_V2_2_VI.md")
    print("Base VMs:", dict(sorted(vm_counts.items())))
    print("Waves:", dict(sorted(wave_counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
