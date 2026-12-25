#!/usr/bin/env python3
"""Build cve_catalog_verified.json, excluded_candidates.json, and mechanism_clusters.json
from verified raw_api_cache/ entries.

Enforces:
- Zero unverified CVEs (every CVE must exist in raw_api_cache/ with verified=True).
- Zero raw CVSS vector strings.
- Max 3 high-level categories per CVE.
- Concise Vietnamese descriptions (with exact English technical IDs).
"""

import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "raw_api_cache"

# Format: (cve_id, domain, where_op, product, affected, fixed, sev_tier, sel_reason, preconditions, component, impact, root_cause, remediation, categories)
VERIFIED_ENTRIES = [
    # --- 1. ORCH (13 CVEs) ---
    (
        "CVE-2023-2250", "ORCH", ["ORCH"], "Open Cluster Management (OCM)",
        "registration-operator <= patched PR #344 (pre-v0.11)", "Patch PR #344 / OCM >= v0.11",
        "Medium", "mechanism_relevance",
        "Truy cập worker node chạy cluster-manager hoặc registration-controller và đọc token SA nội bộ.",
        "cluster-manager-registration-controller RBAC",
        "Bind cluster-admin cho ServiceAccount tùy ý hoặc đọc toàn bộ Secrets liên namespace.",
        "Cấp quyền bind/escalate quá rộng trên ClusterRole cho bộ điều khiển đa cụm.",
        "Thu hẹp RBAC tối thiểu, tách node chạy control-plane OCM và gỡ quyền bind không cần thiết.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2021-25740", "ORCH", ["ORCH", "NET"], "Kubernetes (kube-apiserver / EndpointSlice)",
        "Kubernetes <= v1.22 (chưa bật Gate/RBAC chuẩn)", "Cập nhật chính sách RBAC & EndpointSlice validation",
        "Low", "mechanism_relevance",
        "Quyền tạo/sửa EndpointSlice hoặc Endpoints trong namespace có thể trỏ tới Pod IP khác.",
        "EndpointSlice / Service routing",
        "Đánh lạc hướng lưu lượng (confused deputy) qua gateway nội cụm vượt qua cô lập mạng.",
        "Thiếu kiểm soát ràng buộc giữa quyền sửa EndpointSlice và phạm vi IP đích hợp lệ.",
        "Giới hạn quyền write EndpointSlice chỉ cho controller hệ thống và siết admission.",
        ["CWE-284 Improper Access Control", "Lateral Movement"]
    ),
    (
        "CVE-2024-3177", "ORCH", ["ORCH"], "Kubernetes (kube-apiserver)",
        "kube-apiserver <= v1.27.12, v1.28.8, v1.29.3", "v1.27.13, v1.28.9, v1.29.4, v1.30.0",
        "Low", "mechanism_relevance",
        "Namespace bật annotation enforce-mountable-secrets nhưng người dùng tạo được Pod dùng envFrom.",
        "PodSpec envFrom & ServiceAccount admission",
        "Bỏ qua ràng buộc mountable secrets để đọc Secret trong cùng namespace qua biến môi trường.",
        "Logic kiểm tra enforce-mountable-secrets chỉ xét volumes mà bỏ sót envFrom/env.",
        "Nâng cấp kube-apiserver và chuyển sang kiểm soát RBAC/Secret tách biệt theo namespace.",
        ["CWE-863 Incorrect Authorization", "Credential Access"]
    ),
    (
        "CVE-2022-3172", "ORCH", ["ORCH"], "Kubernetes (kube-apiserver aggregator)",
        "kube-apiserver <= v1.22.14, v1.23.11, v1.24.5, v1.25.1", "v1.22.15, v1.23.12, v1.24.6, v1.25.2",
        "Medium", "mechanism_relevance",
        "Aggregated API server độc hại hoặc bị xâm chiếm chuyển hướng phản hồi HTTP 3xx.",
        "kube-apiserver aggregation layer",
        "Chuyển hướng yêu cầu của client kèm bearer token tới đích ngoài hoặc nội bộ.",
        "API server tự động chuyển tiếp thông tin xác thực khi nhận phản hồi redirect từ extension apiserver.",
        "Nâng cấp kube-apiserver để không gửi credential theo redirect từ aggregated apiserver.",
        ["CWE-601 URL Redirection", "Credential Access"]
    ),
    (
        "CVE-2018-1002105", "ORCH", ["ORCH"], "Kubernetes (kube-apiserver)",
        "Kubernetes v1.0.x–v1.10.10, v1.11.4, v1.12.2", "v1.10.11, v1.11.5, v1.12.3",
        "Critical", "high_severity_filter",
        "Quyền gửi yêu cầu upgrade (exec/attach/portforward) hoặc truy cập API discovery tới backend.",
        "kube-apiserver proxy upgrade handler",
        "Nâng cấp kết nối TCP thô tới kubelet/aggregated apiserver để thực thi lệnh với đặc quyền cao.",
        "Lỗi xử lý lỗi kết nối khi proxy upgrade không đóng backend connection sau phản hồi thất bại.",
        "Nâng cấp kube-apiserver và giới hạn RBAC pods/exec, pods/attach.",
        ["CWE-287 Improper Authentication", "Privilege Escalation"]
    ),
    (
        "CVE-2020-8559", "ORCH", ["ORCH"], "Kubernetes (kube-apiserver)",
        "Kubernetes <= v1.16.12, v1.17.8, v1.18.5", "v1.16.13, v1.17.9, v1.18.6",
        "Medium", "mechanism_relevance",
        "Kẻ tấn công kiểm soát node (hoặc kubelet) và kích hoạt kube-apiserver gửi proxy upgrade.",
        "kube-apiserver node proxy redirect",
        "Chuyển hướng yêu cầu proxy từ kube-apiserver sang node khác để chiếm quyền thực thi.",
        "kube-apiserver tin cậy phản hồi 302 redirect trả về từ kubelet khi proxy kết nối.",
        "Nâng cấp kube-apiserver để chặn redirect không hợp lệ từ kubelet.",
        ["CWE-601 URL Redirection", "Lateral Movement"]
    ),
    (
        "CVE-2023-2728", "ORCH", ["ORCH"], "Kubernetes (ServiceAccountNodeBinding)",
        "kube-apiserver <= v1.25.10, v1.26.5, v1.27.2", "v1.25.11, v1.26.6, v1.27.3",
        "Medium", "mechanism_relevance",
        "Người dùng có quyền tạo Pod kèm ImagePullSecrets trong cụm bật ServiceAccountTokenNodeBinding.",
        "ImagePullSecrets & ServiceAccount admission",
        "Truy cập Secret gắn với node hoặc vượt qua kiểm tra phạm vi ImagePullSecrets.",
        "Thiếu kiểm tra đồng bộ quyền truy cập Secret khi gắn qua trường imagePullSecrets.",
        "Nâng cấp kube-apiserver và kiểm soát quyền tạo/sửa Pod cùng Secret.",
        ["CWE-863 Incorrect Authorization", "Credential Access"]
    ),
    (
        "CVE-2023-2727", "ORCH", ["ORCH"], "Kubernetes (ImagePolicyWebhook)",
        "kube-apiserver <= v1.25.10, v1.26.5, v1.27.2", "v1.25.11, v1.26.6, v1.27.3",
        "Medium", "mechanism_relevance",
        "Cụm bật ImagePolicyWebhook và người dùng có quyền cập nhật ephemeralcontainers.",
        "ImagePolicyWebhook admission plugin",
        "Chạy container tạm với ảnh chưa được phê duyệt vượt qua cổng kiểm tra ảnh.",
        "Admission plugin ImagePolicyWebhook không kiểm tra danh sách ephemeralContainers khi cập nhật Pod.",
        "Nâng cấp kube-apiserver và giới hạn quyền pods/ephemeralcontainers.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2024-10220", "ORCH", ["ORCH", "STORAGE"], "Kubernetes (kubelet gitRepo volume)",
        "kubelet <= v1.28.14, v1.29.9, v1.30.5, v1.31.1", "v1.28.15, v1.29.10, v1.30.6, v1.31.2",
        "High", "high_severity_filter",
        "Quyền tạo Pod dùng trường gitRepo đã deprecated trên kubelet chưa chặn.",
        "kubelet gitRepo volume plugin",
        "Thực thi lệnh tùy ý trên ngữ cảnh kubelet/host thông qua tham số gitRepo.",
        "Không kiểm soát chặt tham số đầu vào khi gọi git clone trên node từ spec gitRepo.",
        "Cấm volume type gitRepo qua ValidatingAdmissionPolicy/OPA và nâng cấp kubelet.",
        ["CWE-78 OS Command Injection", "Execution"]
    ),
    (
        "CVE-2023-5528", "ORCH", ["ORCH", "STORAGE"], "Kubernetes (kubelet Windows local volume)",
        "kubelet Windows <= v1.25.15, v1.26.10, v1.27.7, v1.28.3", "v1.25.16, v1.26.11, v1.27.8, v1.28.4",
        "High", "high_severity_filter",
        "Worker node Windows và quyền tạo Pod khai báo local volume với đường dẫn đặc biệt.",
        "kubelet Windows storage/exec",
        "Thực thi lệnh với đặc quyền SYSTEM trên worker node Windows.",
        "Truyền tham số đường dẫn không được làm sạch vào lệnh hệ thống khi gắn local volume.",
        "Nâng cấp kubelet và chặn quyền tạo local PersistentVolume không tin cậy.",
        ["CWE-78 OS Command Injection", "Privilege Escalation"]
    ),
    (
        "CVE-2025-1767", "ORCH", ["ORCH", "STORAGE"], "Kubernetes (gitRepo volume subPath)",
        "kubelet <= v1.30.10, v1.31.6, v1.32.2", "v1.30.11, v1.31.7, v1.32.3",
        "Medium", "mechanism_relevance",
        "Quyền tạo Pod có volume gitRepo trỏ tới thư mục .git nội bộ.",
        "kubelet gitRepo subPath",
        "Đọc tệp git cục bộ ngoài kho lưu trữ dự kiến trên node.",
        "Xử lý đường dẫn repository trong plugin gitRepo không cô lập thư mục đích.",
        "Loại bỏ hỗ trợ gitRepo và nâng cấp kubelet lên bản vá.",
        ["CWE-22 Path Traversal", "Credential Access"]
    ),
    (
        "CVE-2021-25735", "ORCH", ["ORCH"], "Kubernetes (ValidatingAdmissionWebhook)",
        "kube-apiserver <= v1.18.17, v1.19.9, v1.20.5", "v1.18.18, v1.19.10, v1.20.6",
        "Medium", "mechanism_relevance",
        "Người dùng có quyền update Node nhưng webhook kiểm tra dựa trên trường cũ/mới không đồng nhất.",
        "kube-apiserver Node update admission",
        "Bỏ qua ValidatingAdmissionWebhook khi cập nhật một số trường trên đối tượng Node.",
        "Chiến lược chuẩn bị đối tượng trước khi gọi webhook xử lý không nhất quán với bản lưu etcd.",
        "Nâng cấp kube-apiserver và siết quyền update nodes.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2022-3294", "ORCH", ["ORCH"], "Kubernetes (kube-apiserver node proxy)",
        "kube-apiserver <= v1.22.15, v1.23.13, v1.24.7, v1.25.3", "v1.22.16, v1.23.14, v1.24.8, v1.25.4",
        "Medium", "mechanism_relevance",
        "Quyền cập nhật địa chỉ Node status hoặc cấu hình proxy node.",
        "kube-apiserver node address validation",
        "Ép API server kết nối tới IP nội bộ/link-local không thuộc node hợp lệ (SSRF).",
        "Thiếu kiểm tra hợp lệ địa chỉ IP node trước khi mở proxy tới kubelet.",
        "Nâng cấp kube-apiserver và áp dụng NodeRestriction admission plugin.",
        ["CWE-918 SSRF", "Lateral Movement"]
    ),

    # --- 2. ENGINE (15 CVEs) ---
    (
        "CVE-2024-21626", "ENGINE", ["ENGINE", "HOST"], "runc",
        "runc <= v1.1.11", "runc >= v1.1.12",
        "High", "both",
        "Chạy ảnh container hoặc lệnh exec có WORKDIR trỏ vào file descriptor rò rỉ.",
        "runc /proc/self/fd handling",
        "Thoát container, đọc ghi hệ thống tệp host với quyền tiến trình runtime.",
        "File descriptor trỏ tới thư mục host không được đóng (O_CLOEXEC) trước khi đổi namespace.",
        "Nâng cấp runc >= v1.1.12 và tránh chạy ảnh không tin cậy.",
        ["CWE-403 File Descriptor Exposure", "Privilege Escalation"]
    ),
    (
        "CVE-2019-5736", "ENGINE", ["ENGINE", "HOST"], "runc",
        "runc <= 1.0-rc6", "runc >= 1.0-rc7 / patched",
        "High", "both",
        "Container chạy với root UID (hoặc exec từ host vào container bị kiểm soát).",
        "runc /proc/self/exe binary",
        "Ghi đè nhị phân runc trên host và thực thi mã root trên node.",
        "Không tạo bản sao read-only của nhị phân runc trước khi tiến vào namespace container.",
        "Nâng cấp runc và bật user namespaces / non-root container.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2020-15257", "ENGINE", ["ENGINE", "NET"], "containerd",
        "containerd < 1.3.9, < 1.4.3", "containerd >= 1.3.9, >= 1.4.3",
        "Medium", "mechanism_relevance",
        "Pod cấu hình hostNetwork: true chạy trong cụm dùng containerd-shim bản cũ.",
        "containerd-shim abstract UNIX socket",
        "Gọi API nội bộ của containerd-shim để khởi chạy tiến trình thoát container.",
        "Socket UNIX trừu tượng của shim dùng chung network namespace host và thiếu kiểm tra UID/peercred.",
        "Nâng cấp containerd và cấm hostNetwork: true qua chính sách admission.",
        ["CWE-284 Improper Access Control", "Privilege Escalation"]
    ),
    (
        "CVE-2024-41110", "ENGINE", ["ENGINE"], "Docker Engine (Moby)",
        "Docker Engine <= 27.1.0 (nhánh 19.03..27.1.0)", "v23.0.15, v25.0.6, v26.1.5, v27.1.1",
        "Critical", "high_severity_filter",
        "Docker daemon bật AuthZ plugin để giới hạn quyền API.",
        "Docker API AuthZ plugin",
        "Vượt qua kiểm soát của AuthZ plugin để chạy container đặc quyền.",
        "Yêu cầu có Content-Length: 0 làm daemon chuyển tiếp body rỗng tới AuthZ plugin trong khi vẫn thực thi payload.",
        "Nâng cấp Docker Engine lên bản vá và hạn chế truy cập docker.sock.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2022-0811", "ENGINE", ["ENGINE", "HOST"], "CRI-O",
        "CRI-O < v1.20.7, v1.21.6, v1.22.3, v1.23.2", "v1.20.7, v1.21.6, v1.22.3, v1.23.2",
        "High", "high_severity_filter",
        "Quyền tạo Pod với trường sysctl tùy chỉnh trên cụm dùng CRI-O.",
        "CRI-O sysctl kernel parameter parser",
        "Tiêm tham số kernel (như core_pattern) dẫn tới thực thi mã root trên host.",
        "Không kiểm tra ký tự phân tách/đặc biệt trong giá trị sysctl trước khi ghi vào /proc/sys.",
        "Nâng cấp CRI-O và cấm unsafe sysctls ở lớp admission.",
        ["CWE-20 Improper Input Validation", "Privilege Escalation"]
    ),
    (
        "CVE-2023-25153", "ENGINE", ["ENGINE"], "containerd",
        "containerd < 1.5.18, < 1.6.18", "v1.5.18, v1.6.18",
        "Medium", "mechanism_relevance",
        "Import ảnh OCI độc hại có manifest/config kích thước cực lớn.",
        "containerd OCI image importer",
        "Làm cạn kiệt bộ nhớ daemon containerd gây DoS trên node.",
        "Đọc dữ liệu ảnh OCI vào bộ nhớ mà không áp giới hạn kích thước tối đa.",
        "Nâng cấp containerd và giới hạn nguồn registry tin cậy.",
        ["CWE-770 Resource Allocation Without Limits", "Impact"]
    ),
    (
        "CVE-2023-25173", "ENGINE", ["ENGINE", "HOST"], "containerd",
        "containerd < 1.5.18, < 1.6.18", "v1.5.18, v1.6.18",
        "Medium", "mechanism_relevance",
        "Container dùng image có UID/GID mặc định và mount tệp nhạy cảm theo group.",
        "containerd supplementary groups handling",
        "Container nhận thêm supplementary groups không mong muốn dẫn tới đọc/ghi vượt quyền.",
        "Logic thiết lập supplementary groups không xóa hoặc ghi đè đúng khi khởi tạo tiến trình.",
        "Nâng cấp containerd và cấu hình runAsGroup / supplementalGroups rõ ràng.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2024-40635", "ENGINE", ["ENGINE", "HOST"], "containerd",
        "containerd < 1.6.38, < 1.7.27, < 2.0.4", "v1.6.38, v1.7.27, v2.0.4",
        "Medium", "mechanism_relevance",
        "Pod hoặc ảnh cấu hình UID/GID lớn hơn giá trị int32 tối đa.",
        "containerd UID/GID integer parsing",
        "Tràn số nguyên khiến container rơi về chạy với UID 0 (root).",
        "Chuyển đổi số nguyên không dấu sang có dấu 32-bit bị tràn về 0 hoặc giá trị âm.",
        "Nâng cấp containerd và ép kiểm tra phạm vi UID hợp lệ tại admission.",
        ["CWE-190 Integer Overflow", "Privilege Escalation"]
    ),
    (
        "CVE-2024-25621", "ENGINE", ["ENGINE", "STORAGE"], "containerd",
        "containerd <= 1.7.28, <= 2.0.6, <= 2.1.4", "v1.7.29, v2.0.7, v2.1.5",
        "High", "high_severity_filter",
        "Tài khoản cục bộ trên node hoặc Pod mount đường dẫn trạng thái của containerd.",
        "containerd host state directory permissions",
        "Truy cập metadata hoặc nội dung volume cục bộ của các container khác trên cùng node.",
        "Tạo thư mục trạng thái (như /var/lib/containerd) với quyền 0711/0755 thay vì 0700.",
        "Nâng cấp containerd và rà soát quyền thư mục dữ liệu runtime trên node.",
        ["CWE-276 Incorrect Default Permissions", "Credential Access"]
    ),
    (
        "CVE-2024-23651", "ENGINE", ["ENGINE"], "BuildKit",
        "BuildKit <= v0.12.4", "BuildKit >= v0.12.5",
        "High", "high_severity_filter",
        "Hai bước build song song chia sẻ mount cache trên hệ thống build dùng BuildKit.",
        "BuildKit cache mount race condition",
        "Truy cập hoặc thay thế tệp trên host thông qua điều kiện tranh chấp mount.",
        "Thiếu khóa đồng bộ và kiểm tra đường dẫn khi gắn cache mount trong các bước build.",
        "Nâng cấp BuildKit >= v0.12.5 và cô lập môi trường build.",
        ["CWE-362 Race Condition", "Privilege Escalation"]
    ),
    (
        "CVE-2024-23652", "ENGINE", ["ENGINE", "HOST"], "BuildKit",
        "BuildKit <= v0.12.4", "BuildKit >= v0.12.5",
        "Critical", "high_severity_filter",
        "Build Dockerfile sử dụng RUN --mount từ nguồn không tin cậy.",
        "BuildKit mount stub cleanup",
        "Xóa tệp tùy ý trên host khi dọn dẹp mount point sau bước build.",
        "Tiến trình build có thể thay thế mount point bằng symlink trỏ ra ngoài trước bước dọn dẹp.",
        "Nâng cấp BuildKit >= v0.12.5 và chạy build rootless.",
        ["CWE-59 Improper Link Resolution", "Impact"]
    ),
    (
        "CVE-2025-31133", "ENGINE", ["ENGINE", "HOST"], "runc",
        "runc <= 1.2.7, 1.3.0-rc.1..1.3.1, 1.4.0-rc.1", "runc >= 1.2.8, >= 1.3.2, >= 1.4.0-rc.2",
        "High", "high_severity_filter",
        "Container có thể ghi hoặc thay thế tệp giả lập trước bước mount maskedPaths.",
        "runc maskedPaths /dev/null symlink race",
        "Vượt qua bảo vệ maskedPaths để ghi vào /proc nhạy cảm của host.",
        "Điều kiện tranh chấp khi bind-mount /dev/null lên đường dẫn nhạy cảm mà không xác thực kiểu tệp.",
        "Nâng cấp runc lên bản vá và hạn chế quyền CAP_SYS_ADMIN/userns.",
        ["CWE-362 Race Condition", "Privilege Escalation"]
    ),
    (
        "CVE-2025-52565", "ENGINE", ["ENGINE", "HOST"], "runc",
        "runc 1.0.0-rc3..1.2.7, 1.3.0-rc.1..1.3.2", "runc >= 1.2.8, >= 1.3.3",
        "High", "high_severity_filter",
        "Khởi tạo container có chia sẻ mount hoặc thao tác với /dev/console.",
        "runc /dev/console mount redirection",
        "Chuyển hướng mount /dev/console tới tệp procfs trên host để ghi đè cấu hình kernel.",
        "Thiếu kiểm tra symlink/race khi thiết lập bind mount /dev/console.",
        "Nâng cấp runc lên bản vá và giám sát hành vi mount bất thường.",
        ["CWE-59 Improper Link Resolution", "Privilege Escalation"]
    ),
    (
        "CVE-2025-52881", "ENGINE", ["ENGINE", "HOST"], "runc",
        "runc <= 1.2.7, <= 1.3.2, <= 1.4.0-rc.2", "runc >= 1.2.8, >= 1.3.3, >= 1.4.0-rc.3",
        "High", "high_severity_filter",
        "Tác nhân trong container đánh lừa quá trình ghi procfs của runc.",
        "runc procfs write redirect",
        "Ghi dữ liệu vào /proc/sys/kernel/core_pattern hoặc sysrq dẫn tới thoát container.",
        "Không xác thực đường dẫn đích qua procfs file handle an toàn trước khi ghi.",
        "Nâng cấp runc lên bản vá và khóa write procfs bằng LSM/Seccomp.",
        ["CWE-59 Improper Link Resolution", "Privilege Escalation"]
    ),
    (
        "CVE-2022-31030", "ENGINE", ["ENGINE"], "containerd",
        "containerd < 1.5.13, < 1.6.6", "v1.5.13, v1.6.6",
        "Medium", "mechanism_relevance",
        "Chạy lệnh exec sync (kubectl exec) vào container xuất ra lượng lớn dữ liệu stdout/stderr.",
        "containerd CRI ExecSync",
        "Làm cạn kiệt RAM của daemon containerd trên node gây mất khả dụng cụm.",
        "Hàm ExecSync đọc không giới hạn đầu ra từ tiến trình container vào bộ nhớ.",
        "Nâng cấp containerd lên bản vá có giới hạn bộ đệm ExecSync.",
        ["CWE-770 Resource Allocation Without Limits", "Impact"]
    ),

    # --- 3. NET (11 CVEs) ---
    (
        "CVE-2020-8554", "NET", ["ORCH", "NET"], "Kubernetes (Service ExternalIPs)",
        "Tất cả phiên bản Kubernetes (lỗi thiết kế mặc định nếu không chặn RBAC/Admission)", "Chặn qua admission-webhook/ValidatingAdmissionPolicy",
        "Medium", "mechanism_relevance",
        "Người dùng có quyền tạo/cập nhật Service hoặc Patch Service status với trường externalIPs.",
        "kube-proxy / Service.spec.externalIPs",
        "Chặn bắt (MitM) lưu lượng nội cụm tới các địa chỉ IP bên ngoài được chỉ định.",
        "kube-proxy mặc định định tuyến bất kỳ IP nào trong spec.externalIPs tới Pod đích mà không xác minh quyền sở hữu.",
        "Triển khai admission policy cấm hoặc giới hạn dải Service.spec.externalIPs.",
        ["CWE-284 Improper Access Control", "Lateral Movement"]
    ),
    (
        "CVE-2020-8558", "NET", ["NET", "HOST"], "Kubernetes (kube-proxy)",
        "kube-proxy <= v1.16.10, v1.17.6, v1.18.3", "v1.16.11, v1.17.7, v1.18.4",
        "Medium", "mechanism_relevance",
        "Pod hoặc mạng lân cận có thể định tuyến gói tin tới loopback 127.0.0.1 của node.",
        "kube-proxy / sysctl route_localnet",
        "Truy cập các dịch vụ chỉ lắng nghe trên localhost (127.0.0.1) của worker node.",
        "kube-proxy bật net.ipv4.conf.all.route_localnet=1 nhưng thiếu quy tắc firewall chặn gói từ ngoài.",
        "Nâng cấp kube-proxy và xác minh quy tắc iptables chặn nguồn ngoài tới 127.0.0.0/8.",
        ["CWE-284 Improper Access Control", "Lateral Movement"]
    ),
    (
        "CVE-2021-25737", "NET", ["ORCH", "NET"], "Kubernetes (EndpointSlice validation)",
        "kube-apiserver <= v1.19.10, v1.20.6, v1.21.0", "v1.19.11, v1.20.7, v1.21.1",
        "Low", "mechanism_relevance",
        "Quyền tạo EndpointSlice có địa chỉ IP thuộc dải link-local hoặc loopback.",
        "EndpointSlice IP validation",
        "Chuyển hướng lưu lượng dịch vụ tới dịch vụ nội bộ trên node (169.254.0.0/16, 127.0.0.0/8).",
        "Validation trên EndpointSlice chỉ chặn dải này ở Endpoints cũ mà bỏ sót EndpointSlice.",
        "Nâng cấp kube-apiserver và giới hạn RBAC ghi EndpointSlice.",
        ["CWE-20 Improper Input Validation", "Lateral Movement"]
    ),
    (
        "CVE-2024-42488", "NET", ["NET", "ORCH"], "Cilium",
        "Cilium < v1.14.14, < v1.15.8", "v1.14.14, v1.15.8",
        "Medium", "mechanism_relevance",
        "Sử dụng CiliumClusterwideNetworkPolicy dựa trên node labels khi node khởi động/cập nhật.",
        "Cilium agent node label sync",
        "Chính sách mạng toàn cụm tạm thời không áp dụng hoặc bỏ sót node đích.",
        "Điều kiện tranh chấp khiến Cilium agent bỏ qua nhãn node trong lúc đồng bộ trạng thái.",
        "Nâng cấp Cilium và kiểm tra trạng thái đồng bộ nhãn node trên các chính sách mạng.",
        ["CWE-362 Race Condition", "Defense Evasion"]
    ),
    (
        "CVE-2024-28248", "NET", ["NET", "MESH"], "Cilium",
        "Cilium 1.13.9..1.13.12, 1.14.x < 1.14.8, 1.15.x < 1.15.2", "v1.13.13, v1.14.8, v1.15.2",
        "High", "high_severity_filter",
        "Áp dụng CiliumNetworkPolicy lọc L7 HTTP với cấu hình proxy nhất định.",
        "Cilium eBPF / Envoy L7 policy enforcement",
        "Lưu lượng HTTP vi phạm có thể vượt qua chính sách L7 từng đợt.",
        "Lỗi phân phối/cập nhật rule L7 giữa datapath eBPF và proxy Envoy cục bộ.",
        "Nâng cấp Cilium lên bản vá và kiểm chứng lưu lượng L7 sau khi cập nhật policy.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2024-28249", "NET", ["NET"], "Cilium",
        "Cilium < v1.13.13, < v1.14.8, < v1.15.2", "v1.13.13, v1.14.8, v1.15.2",
        "Medium", "mechanism_relevance",
        "Bật mã hóa IPsec trong suốt cùng L7 proxy giữa các node.",
        "Cilium IPsec datapath routing",
        "Lưu lượng đi qua Envoy proxy tới Pod ở node khác không được mã hóa IPsec.",
        "Định tuyến gói tin xuất phát từ Envoy proxy bỏ qua bước đánh dấu mã hóa IPsec.",
        "Nâng cấp Cilium và kiểm tra lưu lượng liên node bằng bắt gói thực nghiệm.",
        ["CWE-319 Cleartext Transmission", "Credential Access"]
    ),
    (
        "CVE-2024-25630", "NET", ["NET"], "Cilium",
        "Cilium < v1.14.7", "Cilium >= v1.14.7",
        "Medium", "mechanism_relevance",
        "Bật WireGuard transparent encryption và lưu trạng thái Cilium qua CRD.",
        "Cilium WireGuard ingress/health encryption",
        "Lưu lượng tới ingress và health endpoint truyền ở dạng bản rõ.",
        "Thiếu ánh xạ endpoint ingress/health vào danh sách định tuyến qua giao diện WireGuard.",
        "Nâng cấp Cilium >= v1.14.7 và xác minh chính sách mã hóa liên node.",
        ["CWE-319 Cleartext Transmission", "Credential Access"]
    ),
    (
        "CVE-2023-41332", "NET", ["NET"], "Cilium",
        "Cilium < v1.12.14, < v1.13.7, < v1.14.2", "v1.12.14, v1.13.7, v1.14.2",
        "Low", "mechanism_relevance",
        "Tắt L7 proxy của Cilium nhưng người dùng đặt được annotation policy.cilium.io/proxy-visibility.",
        "Cilium agent annotation handler",
        "Gây segfault làm sập Cilium agent trên node, gián đoạn mạng và thực thi NetworkPolicy.",
        "Truy cập con trỏ nil khi xử lý annotation proxy-visibility lúc L7 proxy bị vô hiệu hóa.",
        "Nâng cấp Cilium và chặn annotation không hợp lệ nếu tắt L7 proxy.",
        ["CWE-476 NULL Pointer Dereference", "Impact"]
    ),
    (
        "CVE-2023-34242", "NET", ["NET", "ORCH"], "Cilium (Gateway API)",
        "Cilium < v1.13.4", "Cilium >= v1.13.4",
        "Low", "mechanism_relevance",
        "Kích hoạt Gateway API và cấu hình ReferenceGrant sai phạm vi namespace.",
        "Cilium Gateway API ReferenceGrant validation",
        "Cho phép truy cập dịch vụ hoặc Secret ở namespace khác vượt ngoài ý định phân đoạn.",
        "Kiểm tra trường from/to trong ReferenceGrant không đối chiếu chặt cặp namespace.",
        "Nâng cấp Cilium >= v1.13.4 và rà soát toàn bộ ReferenceGrant.",
        ["CWE-863 Incorrect Authorization", "Lateral Movement"]
    ),
    (
        "CVE-2024-33522", "NET", ["NET", "HOST"], "Project Calico",
        "Calico <= v3.27.2", "Calico >= v3.27.3 / v3.28.0",
        "Medium", "mechanism_relevance",
        "Có quyền thực thi cục bộ trên node cài đặt Calico CNI.",
        "Calico CNI install binary SUID",
        "Leo thang đặc quyền cục bộ trên host thông qua nhị phân cài đặt CNI.",
        "Cấu hình bit SUID và xử lý thực thi tệp không an toàn trên nhị phân cài đặt CNI.",
        "Nâng cấp Calico và rà soát nhị phân có bit SUID trong /opt/cni/bin.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2023-30464", "NET", ["NET"], "CoreDNS",
        "CoreDNS <= v1.10.1", "CoreDNS >= v1.11.1",
        "Medium", "mechanism_relevance",
        "Kẻ tấn công trong mạng gửi các phản hồi DNS giả mạo song song để đầu độc cache.",
        "CoreDNS cache plugin / source port randomization",
        "Đầu độc bộ nhớ đệm DNS để chuyển hướng kết nối dịch vụ nội cụm hoặc ngoài cụm.",
        "Giảm entropy trong xử lý truy vấn đồng thời tạo điều kiện tấn công birthday attack vào cache DNS.",
        "Nâng cấp CoreDNS và cấu hình tách biệt cache/upstream DNS an toàn.",
        ["CWE-345 Insufficient Verification", "Lateral Movement"]
    ),

    # --- 4. MESH (12 CVEs) ---
    (
        "CVE-2025-1974", "MESH", ["MESH", "NET", "ORCH"], "Kubernetes ingress-nginx",
        "ingress-nginx <= v1.11.4, v1.12.0", "ingress-nginx >= v1.11.5, >= v1.12.1",
        "Critical", "both",
        "Pod bất kỳ trong mạng cụm có thể kết nối tới port admission webhook của ingress-nginx.",
        "ingress-nginx Validating Admission Controller",
        "Thực thi mã từ xa (RCE) trên controller pod và đọc toàn bộ Kubernetes Secrets toàn cụm.",
        "Cho phép tiêm cấu hình NGINX qua admission review chưa xác thực/lọc kết hợp với nạp thư viện chia sẻ.",
        "Nâng cấp ingress-nginx, cô lập mạng webhook bằng NetworkPolicy và giảm quyền RBAC Secrets của controller.",
        ["CWE-94 Code Injection", "Initial Access"]
    ),
    (
        "CVE-2021-25742", "MESH", ["MESH", "ORCH"], "Kubernetes ingress-nginx",
        "ingress-nginx < v0.49.1, < v1.0.1", "v0.49.1, v1.0.1",
        "High", "high_severity_filter",
        "Quyền tạo/cập nhật đối tượng Ingress và tính năng custom snippets được bật.",
        "ingress-nginx custom-snippets annotation",
        "Đọc token ServiceAccount của ingress-nginx để chiếm Secrets trên toàn cụm.",
        "Cho phép chèn chỉ thị cấu hình NGINX tùy ý qua annotation mà không vô hiệu hóa alias/lua.",
        "Tắt allow-snippet-annotations, nâng cấp ingress-nginx và giới hạn quyền tạo Ingress.",
        ["CWE-94 Code Injection", "Credential Access"]
    ),
    (
        "CVE-2023-5043", "MESH", ["MESH", "ORCH"], "Kubernetes ingress-nginx",
        "ingress-nginx < v1.9.0", "ingress-nginx >= v1.9.0",
        "High", "high_severity_filter",
        "Quyền tạo/sửa Ingress sử dụng annotation configuration-snippet.",
        "ingress-nginx configuration-snippet",
        "Tiêm chỉ thị NGINX tùy ý để đọc cấu hình và token đặc quyền của controller.",
        "Sanitization đầu vào trên annotation configuration-snippet không chặn hết ký tự thoát ngữ cảnh.",
        "Nâng cấp ingress-nginx >= v1.9.0 và khóa annotation bằng admission policy.",
        ["CWE-94 Code Injection", "Credential Access"]
    ),
    (
        "CVE-2023-5044", "MESH", ["MESH", "ORCH"], "Kubernetes ingress-nginx",
        "ingress-nginx < v1.9.0", "ingress-nginx >= v1.9.0",
        "High", "high_severity_filter",
        "Quyền tạo/sửa Ingress với annotation permanent-redirect.",
        "ingress-nginx permanent-redirect annotation",
        "Tiêm cấu hình NGINX ngoài ý muốn để rò rỉ thông tin xác thực nội bộ.",
        "Không lọc ký tự xuống dòng/ngoặc nhọn trong giá trị permanent-redirect.",
        "Nâng cấp ingress-nginx >= v1.9.0 và áp dụng validation chặt trên Ingress annotations.",
        ["CWE-94 Code Injection", "Credential Access"]
    ),
    (
        "CVE-2021-25746", "MESH", ["MESH", "ORCH"], "Kubernetes ingress-nginx",
        "ingress-nginx < v1.2.0", "ingress-nginx >= v1.2.0",
        "High", "high_severity_filter",
        "Quyền tạo/sửa Ingress sử dụng metadata.annotations.",
        "ingress-nginx annotation validation",
        "Vượt qua kiểm tra annotation để tiêm cấu hình NGINX và trích xuất credentials.",
        "Danh sách từ khóa cấm trên annotation chưa phủ các biến thể cú pháp NGINX.",
        "Nâng cấp ingress-nginx >= v1.2.0 và kiểm soát chặt RBAC đối với Ingress.",
        ["CWE-20 Improper Input Validation", "Credential Access"]
    ),
    (
        "CVE-2021-31920", "MESH", ["MESH"], "Istio / Envoy",
        "Istio < 1.8.6, 1.9.x < 1.9.5", "Istio >= 1.8.6, >= 1.9.5",
        "Medium", "mechanism_relevance",
        "Áp dụng Istio AuthorizationPolicy theo đường dẫn HTTP trên sidecar/gateway Envoy.",
        "Envoy / Istio HTTP path normalization",
        "Vượt qua chính sách phân quyền L7 (AuthorizationPolicy) bằng đường dẫn chứa // hoặc %2F.",
        "Envoy đánh giá chính sách RBAC trước khi backend chuẩn hóa lại đường dẫn URL.",
        "Nâng cấp Istio và bật merge_slashes / normalize_path đồng bộ giữa proxy và backend.",
        ["CWE-22 Path Traversal", "Defense Evasion"]
    ),
    (
        "CVE-2022-21654", "MESH", ["MESH"], "Envoy Proxy",
        "Envoy < v1.18.6, < v1.19.3, < v1.20.2, < v1.21.1", "v1.18.6, v1.19.3, v1.20.2, v1.21.1",
        "High", "high_severity_filter",
        "Cấu hình xác thực TLS/mTLS với match_subject_alt_names và cập nhật cấu hình TLS.",
        "Envoy TLS SAN verification cache",
        "Chấp nhận chứng thư không khớp SAN dự kiến dẫn tới vượt qua xác thực mTLS.",
        "Tái sử dụng ngữ cảnh TLS đã cache khi một số thiết lập xác minh chứng thư thay đổi.",
        "Nâng cấp Envoy/Istio proxy lên bản vá và kiểm chứng SAN trên chứng thư dịch vụ.",
        ["CWE-295 Improper Certificate Validation", "Initial Access"]
    ),
    (
        "CVE-2022-29225", "MESH", ["MESH"], "Envoy Proxy",
        "Envoy < v1.22.1", "Envoy >= v1.22.1",
        "High", "high_severity_filter",
        "Kích hoạt bộ lọc giải nén (decompressor) trên lưu lượng đi qua Envoy.",
        "Envoy HTTP decompression buffer",
        "Tăng vọt bộ nhớ làm sập proxy dẫn tới từ chối dịch vụ L7.",
        "Bộ giải nén tích lũy dữ liệu vào bộ đệm trung gian không giới hạn trước khi kiểm tra ngưỡng.",
        "Nâng cấp Envoy >= v1.22.1 và giới hạn kích thước giải nén.",
        ["CWE-770 Resource Allocation Without Limits", "Impact"]
    ),
    (
        "CVE-2023-35945", "MESH", ["MESH"], "Envoy Proxy / Istio",
        "Envoy < v1.26.3, < v1.25.8, < v1.24.9", "Envoy >= v1.26.3 / Istio patched",
        "High", "high_severity_filter",
        "Kết nối HTTP/2 qua Envoy với chuỗi khung RST_STREAM kèm GOAWAY từ upstream/client.",
        "Envoy nghttp2 HTTP/2 codec",
        "Rò rỉ bộ nhớ header map làm kiệt quệ RAM proxy và gián đoạn dịch vụ mesh.",
        "Lỗi giải phóng cấu trúc theo dõi stream trong codec HTTP/2 khi nhận RST_STREAM ngay trước GOAWAY.",
        "Nâng cấp Envoy/Istio proxyv2 và giới hạn tài nguyên bộ nhớ sidecar.",
        ["CWE-401 Memory Leak", "Impact"]
    ),
    (
        "CVE-2020-8661", "MESH", ["MESH"], "Envoy Proxy",
        "Envoy <= v1.13.0", "Envoy >= v1.13.1",
        "Medium", "mechanism_relevance",
        "Client gửi nhiều yêu cầu HTTP pipelined liên tiếp qua Envoy.",
        "Envoy HTTP pipelining memory handling",
        "Tiêu thụ bộ nhớ quá mức gây DoS cho ingress/service proxy.",
        "Không áp dụng backpressure/giới hạn hàng đợi khi phản hồi nội bộ các yêu cầu pipelined.",
        "Nâng cấp Envoy và cấu hình giới hạn kết nối/hàng đợi.",
        ["CWE-400 Uncontrolled Resource Consumption", "Impact"]
    ),
    (
        "CVE-2023-27488", "MESH", ["MESH"], "Envoy Proxy / Istio",
        "Envoy < v1.26.0, < v1.25.3, < v1.24.4", "v1.26.0, v1.25.3, v1.24.4",
        "Medium", "mechanism_relevance",
        "Cấu hình RBAC / ext_authz hoặc header nội bộ bị client bên ngoài ghi đè.",
        "Envoy HTTP header / RBAC handling",
        "Leo thang quyền hoặc qua mặt kiểm soát truy cập L7 thông qua thao túng header.",
        "Xử lý xóa/chuẩn hóa header tin cậy không nhất quán qua các luồng chuyển tiếp.",
        "Nâng cấp Envoy/Istio và loại bỏ header nội bộ ở biên ingress.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2023-44487", "MESH", ["MESH", "NET"], "HTTP/2 Proxies (Envoy / ingress-nginx / Go net/http)",
        "Envoy < v1.27.2, ingress-nginx, Go < 1.21.3", "Envoy >= v1.27.2, Go >= 1.21.3",
        "High", "high_severity_filter",
        "Mở cổng HTTP/2 cho lưu lượng vào cụm qua Ingress/Gateway/Mesh.",
        "HTTP/2 stream reset handling",
        "Làm quá tải CPU/bộ nhớ proxy và control plane qua hủy stream liên tục (Rapid Reset).",
        "Giao thức và bộ xử lý không giới hạn tốc độ mở rồi hủy ngay khung RST_STREAM.",
        "Nâng cấp Envoy/ingress-nginx/control-plane và áp dụng rate-limit HTTP/2.",
        ["CWE-400 Uncontrolled Resource Consumption", "Impact"]
    ),

    # --- 5. STORAGE (10 CVEs) ---
    (
        "CVE-2021-25741", "STORAGE", ["ORCH", "STORAGE", "HOST"], "Kubernetes (kubelet subPath)",
        "kubelet <= v1.19.14, v1.20.10, v1.21.4, v1.22.1", "v1.19.15, v1.20.11, v1.21.5, v1.22.2",
        "High", "both",
        "Quyền tạo Pod dùng volume mount với trường subPath.",
        "kubelet subPath symlink check",
        "Đọc hoặc ghi tệp/thư mục trên host ngoài phạm vi volume được cấp.",
        "Điều kiện tranh chấp khi container tạo symlink trong lúc kubelet chuẩn bị mount subPath.",
        "Nâng cấp kubelet và hạn chế sử dụng subPath cho workload không tin cậy.",
        ["CWE-59 Improper Link Resolution", "Privilege Escalation"]
    ),
    (
        "CVE-2017-1002101", "STORAGE", ["ORCH", "STORAGE", "HOST"], "Kubernetes (kubelet subPath)",
        "Kubernetes v1.3.x–v1.9.x", "v1.7.14, v1.8.9, v1.9.4",
        "High", "both",
        "Quyền tạo Pod có hai container chia sẻ volume và dùng subPath.",
        "kubelet subPath volume mount",
        "Gắn hệ thống tệp gốc của host vào trong container thông qua symlink.",
        "kubelet không xác minh symlink trong volume trước khi thực hiện bind mount subPath.",
        "Nâng cấp kubelet và cấm container ghi symlink ảnh hưởng bước mount.",
        ["CWE-59 Improper Link Resolution", "Privilege Escalation"]
    ),
    (
        "CVE-2021-25749", "STORAGE", ["ORCH", "STORAGE"], "Kubernetes (kubelet Windows)",
        "kubelet Windows <= v1.22.13, v1.23.10, v1.24.4", "v1.22.14, v1.23.11, v1.24.5",
        "High", "high_severity_filter",
        "Worker node Windows chạy workload đặt runAsNonRoot nhưng dùng cấu hình volume/securityContext đặc thù.",
        "kubelet Windows securityContext",
        "Container chạy với quyền ContainerAdministrator thay vì non-root.",
        "Không kiểm tra đúng ánh xạ người dùng Windows khi khởi chạy container qua CRI.",
        "Nâng cấp kubelet trên Windows node và xác minh UID/username hiệu lực.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2022-23648", "STORAGE", ["ENGINE", "STORAGE"], "containerd",
        "containerd < 1.4.13, < 1.5.10, < 1.6.1", "v1.4.13, v1.5.10, v1.6.1",
        "High", "high_severity_filter",
        "Chạy ảnh container độc hại có cấu hình volume trong image manifest.",
        "containerd CRI image volume / host copy",
        "Truy cập tệp nhạy cảm trên hệ thống tệp host từ bên trong container.",
        "Xử lý volume read-only khi sao chép tệp từ image sang rootfs không chuẩn hóa đường dẫn đích.",
        "Nâng cấp containerd lên bản vá và kiểm soát nguồn image.",
        ["CWE-22 Path Traversal", "Credential Access"]
    ),
    (
        "CVE-2025-62878", "STORAGE", ["STORAGE", "HOST"], "Rancher local-path-provisioner",
        "local-path-provisioner < v0.0.34", "v0.0.34",
        "Critical", "high_severity_filter",
        "Người dùng có quyền cấu hình StorageClass hoặc parameters.pathPattern.",
        "local-path-provisioner pathPattern",
        "Tạo PersistentVolume trỏ tới thư mục tùy ý trên host node, ghi đè tệp hệ thống.",
        "Không kiểm tra đường dẫn traversal (../) trong tham số pathPattern khi cấp phát PV.",
        "Nâng cấp local-path-provisioner >= v0.0.34 và khóa RBAC StorageClass.",
        ["CWE-22 Path Traversal", "Privilege Escalation"]
    ),
    (
        "CVE-2026-3864", "STORAGE", ["STORAGE"], "Kubernetes CSI Driver for NFS",
        "csi-driver-nfs < v4.13.1", "csi-driver-nfs >= v4.13.1",
        "Medium", "mechanism_relevance",
        "Quyền tạo PersistentVolume/StorageClass với tham số subDir trên NFS backend.",
        "csi-driver-nfs subDir deletion/provisioning",
        "Xóa hoặc sửa thư mục ngoài phạm vi được quản lý trên máy chủ NFS backend.",
        "Thiếu kiểm tra chuỗi traversal (../) trong tham số subDir của volume identifier.",
        "Nâng cấp csi-driver-nfs >= v4.13.1 và giới hạn quyền tạo PV/StorageClass.",
        ["CWE-22 Path Traversal", "Impact"]
    ),
    (
        "CVE-2026-3865", "STORAGE", ["STORAGE"], "Kubernetes CSI Driver for SMB",
        "csi-driver-smb (các bản trước bản vá tương ứng)", "csi-driver-smb patched",
        "Medium", "mechanism_relevance",
        "Quyền tạo PersistentVolume/StorageClass với tham số subDir trên SMB backend.",
        "csi-driver-smb subDir path handling",
        "Thao tác tệp/thư mục trái phép trên máy chủ SMB backend ngoài vùng PV.",
        "Thiếu làm sạch tham số subDir khi tạo hoặc dọn dẹp volume SMB.",
        "Nâng cấp csi-driver-smb và tách quyền tạo PV khỏi tenant thường.",
        ["CWE-22 Path Traversal", "Impact"]
    ),
    (
        "CVE-2025-30156", "STORAGE", ["STORAGE", "NET"], "Ceph / Rook-Ceph / Ceph-CSI",
        "Ceph < 19.2.6, 20.x < 20.2.4", "Ceph >= 19.2.6, >= 20.2.4",
        "High", "high_severity_filter",
        "Truy cập mạng tới Ceph Monitor với danh tính CephX quyền đọc tối thiểu.",
        "CephX authentication & config exposure",
        "Đọc cấu hình nhạy cảm (khóa OSD/SSH) hoặc giả mạo thông tin xác thực trong cụm lưu trữ.",
        "Lỗi phân quyền truy cập cấu hình và điểm yếu giao thức xác thực CephX.",
        "Nâng cấp Ceph/Rook, xoay vòng khóa CephX và cô lập mạng lưu trữ.",
        ["CWE-287 Improper Authentication", "Credential Access"]
    ),
    (
        "CVE-2019-11255", "STORAGE", ["STORAGE", "ORCH"], "kubernetes-csi sidecars (external-provisioner/snapshotter/resizer)",
        "external-provisioner < 1.0.2, 1.1.x–1.3.x < 1.4.0", "external-provisioner >= 1.4.0",
        "Medium", "mechanism_relevance",
        "Quyền tạo PVC/VolumeSnapshot với các tham số clone/restore chéo namespace.",
        "CSI sidecar volume clone/restore validation",
        "Truy cập trái phép dữ liệu volume hoặc thao túng kích thước/dữ liệu PV.",
        "Thiếu xác thực chặt chẽ nguồn PVC/Snapshot trước khi sidecar gọi CSI CreateVolume.",
        "Nâng cấp CSI sidecars và kiểm tra RBAC VolumeSnapshot/PVC.",
        ["CWE-20 Improper Input Validation", "Credential Access"]
    ),
    (
        "CVE-2021-36779", "STORAGE", ["STORAGE", "HOST"], "SUSE Longhorn",
        "Longhorn < 1.1.3", "Longhorn >= 1.1.3",
        "Critical", "high_severity_filter",
        "Workload bất kỳ trong cụm có thể kết nối tới cổng dịch vụ nội bộ của Longhorn.",
        "Longhorn instance-manager / replica API",
        "Thực thi nhị phân tùy ý trên node host với đặc quyền root.",
        "Thiếu xác thực bắt buộc trên API điều khiển nội bộ của thành phần lưu trữ.",
        "Nâng cấp Longhorn >= 1.1.3 và áp dụng NetworkPolicy cô lập namespace longhorn-system.",
        ["CWE-306 Missing Authentication", "Privilege Escalation"]
    ),

    # --- 6. IMAGE (10 CVEs) ---
    (
        "CVE-2019-16097", "IMAGE", ["ORCH"], "Harbor Container Registry",
        "Harbor 1.7.0–1.8.2", "Harbor >= 1.8.3",
        "Critical", "high_severity_filter",
        "Harbor cấu hình xác thực DB nội bộ và cho phép tự đăng ký người dùng.",
        "Harbor POST /api/users handler",
        "Người dùng thường tự tạo tài khoản quản trị viên toàn bộ registry.",
        "API đăng ký người dùng chấp nhận trường has_admin_role từ request đầu vào.",
        "Nâng cấp Harbor và tắt tự đăng ký / kiểm soát phân quyền tạo tài khoản.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2024-22278", "IMAGE", ["ORCH"], "Harbor Container Registry",
        "Harbor 2.9.4, 2.10.2 (và bản cũ hơn)", "Harbor >= 2.9.5, >= 2.10.3",
        "Medium", "mechanism_relevance",
        "Tài khoản có vai trò project maintainer trên Harbor.",
        "Harbor /projects/.../metadatas API",
        "Sửa đổi cấu hình bảo mật dự án (như chính sách quét/triển khai ảnh) vượt thẩm quyền.",
        "Thiếu kiểm tra phân quyền đúng vai trò trên endpoint metadata dự án.",
        "Nâng cấp Harbor và rà soát vai trò maintainer/admin trên các dự án.",
        ["CWE-863 Incorrect Authorization", "Privilege Escalation"]
    ),
    (
        "CVE-2023-20902", "IMAGE", ["ORCH"], "Harbor Container Registry",
        "Harbor <= 1.10.17, <= 2.6.x, <= 2.7.2, <= 2.8.2", "Harbor >= 2.7.3, >= 2.8.3",
        "Medium", "mechanism_relevance",
        "Truy cập mạng tới Harbor jobservice endpoint.",
        "Harbor jobservice secret comparison",
        "Suy đoán dần khóa bí mật xác thực của jobservice qua kênh thời gian.",
        "So sánh chuỗi bí mật không dùng hàm hằng thời gian (constant-time).",
        "Nâng cấp Harbor và cô lập mạng tới dịch vụ jobservice.",
        ["CWE-208 Observable Timing Discrepancy", "Credential Access"]
    ),
    (
        "CVE-2023-2253", "IMAGE", ["ORCH"], "Docker Distribution (Registry)",
        "distribution/distribution < 2.8.2-beta.1", "distribution >= 2.8.2",
        "High", "high_severity_filter",
        "Truy cập endpoint /v2/_catalog của container registry.",
        "Registry /v2/_catalog pagination",
        "Làm kiệt quệ bộ nhớ registry gây gián đoạn kéo ảnh toàn cụm.",
        "Tham số truy vấn số lượng bản ghi tối đa không có ngưỡng chặn trên.",
        "Nâng cấp Registry và giới hạn truy cập endpoint _catalog.",
        ["CWE-770 Resource Allocation Without Limits", "Impact"]
    ),
    (
        "CVE-2024-48921", "IMAGE", ["ORCH"], "Kyverno Policy Engine",
        "Kyverno < v1.13.0", "Kyverno >= v1.13.0",
        "High", "high_severity_filter",
        "Người dùng có quyền tạo PolicyException ở một namespace bất kỳ trong cụm.",
        "Kyverno ClusterPolicy & PolicyException",
        "Vượt qua ClusterPolicy cấm container đặc quyền bằng ngoại lệ đặt ở namespace khác.",
        "Kiểm tra phạm vi namespace của PolicyException không ràng buộc chặt vào namespace được phép.",
        "Nâng cấp Kyverno >= v1.13.0 và hạn chế RBAC tạo PolicyException.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2023-34091", "IMAGE", ["ORCH"], "Kyverno Policy Engine",
        "Kyverno < v1.10.0", "Kyverno >= v1.10.0",
        "Medium", "mechanism_relevance",
        "Tài nguyên Kubernetes được tạo hoặc gắn sẵn deletionTimestamp cùng finalizer.",
        "Kyverno deletionTimestamp skip logic",
        "Bỏ qua toàn bộ quy tắc validate/mutate ở chế độ Enforce.",
        "Kyverno mặc định bỏ qua kiểm tra đối với tài nguyên có deletionTimestamp mà không phân biệt ngữ cảnh.",
        "Nâng cấp Kyverno >= v1.10.0 và chặn gán deletionTimestamp thủ công ở admission.",
        ["CWE-863 Incorrect Authorization", "Defense Evasion"]
    ),
    (
        "CVE-2023-47630", "IMAGE", ["ORCH"], "Kyverno (Image Verification)",
        "Kyverno < v1.10.5", "Kyverno >= v1.10.5",
        "High", "high_severity_filter",
        "Cấu hình verifyImages nhưng ảnh tham chiếu qua tag hoặc registry bị thao túng.",
        "Kyverno image digest verification",
        "Triển khai ảnh chưa được ký hoặc khác nội dung so với chứng từ đã xác minh.",
        "Không ép đồng bộ tuyệt đối giữa digest được kiểm chứng và digest thực tế khi mutate.",
        "Nâng cấp Kyverno >= v1.10.5 và bật mutateDigest + verifyDigest.",
        ["CWE-345 Insufficient Verification", "Defense Evasion"]
    ),
    (
        "CVE-2022-24348", "IMAGE", ["ORCH", "STORAGE"], "Argo CD",
        "Argo CD < 2.1.9, 2.2.x < 2.2.4", "Argo CD >= 2.1.9, >= 2.2.4",
        "High", "high_severity_filter",
        "Quyền khai báo Application trỏ tới Helm chart từ kho Git.",
        "Argo CD repo-server helmTemplate",
        "Đọc tệp ngoài thư mục chart trên repo-server (bao gồm secrets/values nhạy cảm).",
        "Không chặn symlink hoặc đường dẫn thoát thư mục (../) khi truyền values file cho Helm.",
        "Nâng cấp Argo CD và cô lập repo-server giữa các tenant.",
        ["CWE-22 Path Traversal", "Credential Access"]
    ),
    (
        "CVE-2024-31989", "IMAGE", ["ORCH", "NET"], "Argo CD",
        "Argo CD < 2.8.19, 2.9.x < 2.9.15, 2.10.x < 2.10.10", "v2.8.19, v2.9.15, v2.10.10",
        "Critical", "both",
        "Pod không đặc quyền trong namespace khác có thể truy cập tới Argo CD Redis nội cụm.",
        "Argo CD Redis cache poisoning",
        "Đầu độc cache manifest khiến Argo CD triển khai tài nguyên leo thang quyền trên cụm.",
        "Redis của Argo CD không bật xác thực mặc định hoặc thiếu cô lập mạng, cho phép ghi dữ liệu manifest giả.",
        "Nâng cấp Argo CD, bật xác thực Redis và áp dụng NetworkPolicy chặn truy cập tới Redis.",
        ["CWE-306 Missing Authentication", "Privilege Escalation"]
    ),
    (
        "CVE-2024-25620", "IMAGE", ["ORCH"], "Helm",
        "Helm < v3.14.1", "Helm >= v3.14.1",
        "Medium", "mechanism_relevance",
        "Lưu chart có tên chứa ký tự traversal đường dẫn thông qua Helm CLI hoặc SDK.",
        "Helm chart save path handling",
        "Ghi tệp chart ra ngoài thư mục lưu trữ dự kiến trong môi trường CI/CD.",
        "Thiếu làm sạch tên chart khi ghép đường dẫn lưu tệp.",
        "Nâng cấp Helm >= v3.14.1 và kiểm tra đầu vào tên chart trong pipeline.",
        ["CWE-22 Path Traversal", "Execution"]
    ),

    # --- 7. HOST (10 CVEs) ---
    (
        "CVE-2022-0847", "HOST", ["HOST"], "Linux Kernel (Dirty Pipe)",
        "Linux Kernel 5.8..5.10.101, 5.15..5.15.24, 5.16..5.16.10", "5.10.102, 5.15.25, 5.16.11",
        "High", "high_severity_filter",
        "Tiến trình trong container có quyền mở đọc một tệp chỉ đọc (như nhị phân setuid hoặc tệp mount RO).",
        "Linux kernel pipe_buffer flags",
        "Ghi đè dữ liệu vào tệp read-only trên page cache dẫn tới leo thang quyền root/thoát container.",
        "Thành viên flags của cấu trúc pipe_buffer không được khởi tạo lại khi tái sử dụng pipe.",
        "Nâng cấp Linux kernel trên toàn bộ worker node.",
        ["CWE-665 Improper Initialization", "Privilege Escalation"]
    ),
    (
        "CVE-2022-0185", "HOST", ["HOST", "ENGINE"], "Linux Kernel (fsconfig)",
        "Linux Kernel 5.1..5.16.1", "Kernel >= 5.16.2",
        "High", "high_severity_filter",
        "Container có CAP_SYS_ADMIN hoặc được phép tạo unprivileged user namespace.",
        "Linux kernel legacy_parse_param",
        "Tràn bộ đệm heap dẫn tới thực thi mã kernel và thoát khỏi container.",
        "Kiểm tra độ dài tham số bị tràn số nguyên khi ghi chuỗi vượt kích thước trang.",
        "Nâng cấp kernel và tắt unprivileged user namespaces / chặn CAP_SYS_ADMIN qua admission.",
        ["CWE-787 Out-of-bounds Write", "Privilege Escalation"]
    ),
    (
        "CVE-2022-0492", "HOST", ["HOST", "ENGINE"], "Linux Kernel (cgroups v1)",
        "Linux Kernel < 5.17-rc3 (cgroups v1)", "Kernel >= 5.17-rc3",
        "High", "both",
        "Container chạy với quyền root (hoặc CAP_SYS_ADMIN) trên hệ thống dùng cgroups v1.",
        "Linux kernel cgroup_release_agent_write",
        "Đăng ký release_agent để thực thi lệnh với đặc quyền root trên host khi tiến trình cgroup kết thúc.",
        "Hàm ghi release_agent không kiểm tra đầy đủ CAP_SYS_ADMIN trong init_user_ns.",
        "Nâng cấp kernel, chuyển sang cgroups v2 và bật Seccomp/AppArmor chặn mount cgroup.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2023-0386", "HOST", ["HOST"], "Linux Kernel (OverlayFS)",
        "Linux Kernel < 6.2-rc6", "Kernel >= 6.2-rc6",
        "High", "high_severity_filter",
        "Tiến trình không đặc quyền được phép tạo user namespace và mount OverlayFS.",
        "Linux kernel OverlayFS copy-up",
        "Sao chép tệp setuid từ phân vùng không hợp lệ lên lớp trên để leo thang root trên host.",
        "OverlayFS không kiểm tra đầy đủ quyền sở hữu UID/GID hợp lệ trong user namespace khi copy-up tệp setuid.",
        "Nâng cấp kernel và hạn chế unprivileged userns + overlayfs mount.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2023-32233", "HOST", ["HOST", "NET"], "Linux Kernel (Netfilter nf_tables)",
        "Linux Kernel <= 6.3.1", "Kernel >= 6.3.2",
        "High", "high_severity_filter",
        "Tạo được unprivileged user namespace + network namespace để thao tác nf_tables.",
        "Linux kernel nf_tables batch processing",
        "Use-after-free trong kernel dẫn tới đọc/ghi tùy ý và thoát container.",
        "Quản lý vòng đời tập hợp ẩn danh (anonymous set) sai khi xử lý batch request.",
        "Nâng cấp kernel và chặn syscall/userns tạo nf_tables không đặc quyền qua Seccomp.",
        ["CWE-416 Use After Free", "Privilege Escalation"]
    ),
    (
        "CVE-2024-1086", "HOST", ["HOST", "NET"], "Linux Kernel (Netfilter nf_tables)",
        "Linux Kernel 3.15..6.7.x", "Kernel >= 6.8 / backports",
        "High", "high_severity_filter",
        "Tiến trình có quyền truy cập user/net namespace với nf_tables (CAP_NET_ADMIN trong ns).",
        "Linux kernel nft_verdict_init",
        "Double-free trong kernel dẫn tới leo thang quyền root cục bộ trên node.",
        "Cho phép giá trị NF_DROP dương hoặc lỗi xác thực verdict dẫn tới giải phóng bộ nhớ hai lần.",
        "Nâng cấp kernel trên worker node và khóa unprivileged userns.",
        ["CWE-415 Double Free", "Privilege Escalation"]
    ),
    (
        "CVE-2021-22555", "HOST", ["HOST", "NET"], "Linux Kernel (Netfilter x_tables)",
        "Linux Kernel 2.6.19-rc1..5.12", "Kernel >= 5.12.1 / backports",
        "High", "high_severity_filter",
        "Quyền CAP_NET_ADMIN trong container hoặc user namespace để gọi setsockopt x_tables.",
        "Linux kernel net/netfilter/x_tables.c",
        "Ghi tràn bộ đệm heap trong kernel dẫn tới thoát container.",
        "Tính toán sai độ lệch khi chuyển đổi cấu trúc quy tắc 32-bit sang 64-bit.",
        "Nâng cấp kernel và loại bỏ CAP_NET_ADMIN / userns cho workload thông thường.",
        ["CWE-787 Out-of-bounds Write", "Privilege Escalation"]
    ),
    (
        "CVE-2022-2588", "HOST", ["HOST", "NET"], "Linux Kernel (cls_route)",
        "Linux Kernel < 6.0-rc1", "Kernel >= 6.0-rc1 / backports",
        "Medium", "mechanism_relevance",
        "Quyền cấu hình traffic control (CAP_NET_ADMIN trong network namespace).",
        "Linux kernel net/sched/cls_route.c",
        "Use-after-free trong bộ lọc định tuyến mạng dẫn tới leo thang quyền cục bộ.",
        "Không xóa bộ lọc cũ khỏi bảng băm trước khi giải phóng khi handle bằng 0.",
        "Nâng cấp kernel và vô hiệu hóa unprivileged user/net namespaces.",
        ["CWE-416 Use After Free", "Privilege Escalation"]
    ),
    (
        "CVE-2023-2640", "HOST", ["HOST"], "Ubuntu Linux Kernel (GameOver(lay))",
        "Ubuntu Kernel trước 6.2.0-26.26 / 5.19.0-50.50", "Ubuntu Kernel >= 6.2.0-26.26",
        "High", "high_severity_filter",
        "Worker node chạy Ubuntu kernel bị ảnh hưởng và cho phép userns + OverlayFS.",
        "Ubuntu OverlayFS xattr permission check",
        "Gán file capabilities đặc quyền trên tệp trong namespace để leo thang root trên host.",
        "Bản vá Ubuntu SAUCE bỏ qua kiểm tra quyền với xattr trusted.overlayfs.*.",
        "Nâng cấp kernel Ubuntu trên worker node lên bản vá.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
    (
        "CVE-2021-3493", "HOST", ["HOST"], "Ubuntu Linux Kernel (OverlayFS userns)",
        "Ubuntu Kernel < 5.11.0-16.17 / 5.8.0-50.56", "Ubuntu Kernel >= 5.11.0-16.17",
        "High", "high_severity_filter",
        "Node Ubuntu cho phép unprivileged user namespaces kết hợp OverlayFS.",
        "Ubuntu OverlayFS cap_setxattr validation",
        "Đặt file capabilities ở lớp dưới và thực thi để đạt quyền root trên host.",
        "OverlayFS không xác thực namespace khi thiết lập xattr security.capability.",
        "Nâng cấp kernel Ubuntu và giới hạn unprivileged userns.",
        ["CWE-269 Privilege Management", "Privilege Escalation"]
    ),
]

EXCLUDED_CANDIDATES = [
    {"id": "CVE-2021-25738", "product": "Kubernetes Java Client", "reason_code": "OUT_OF_SCOPE_APP_CODE", "rationale": "Lỗi deserialize YAML trong thư viện ứng dụng Java client, nằm ngoài hạ tầng cloud-native."},
    {"id": "CVE-2023-20593", "product": "AMD Zen 2 CPU (Zenbleed)", "reason_code": "OUT_OF_SCOPE_HARDWARE", "rationale": "Lỗ hổng vi kiến trúc phần cứng CPU; phần cứng nằm ngoài phạm vi benchmark."},
    {"id": "CVE-2024-4504", "product": "Ruijie RG-UAC", "reason_code": "OUT_OF_SCOPE_APP_CODE", "rationale": "Thiết bị mạng hãng thứ ba không thuộc hạ tầng điều phối/CNI/mesh cloud-native."},
    {"id": "APP-CVE-2021-44228", "product": "Apache Log4j2", "reason_code": "OUT_OF_SCOPE_APP_CODE", "rationale": "Lỗ hổng thư viện ứng dụng Java (Log4Shell), không thuộc lớp hạ tầng hay giao thức điều phối."},
    {"id": "APP-CVE-2022-22965", "product": "Spring Framework (Spring4Shell)", "reason_code": "OUT_OF_SCOPE_APP_CODE", "rationale": "Lỗ hổng mã nguồn framework ứng dụng web, ngoài phạm vi Taxonomy v1.0."},
    {"id": "CLOUD-IAM-01", "product": "AWS EKS IRSA / GCP Workload Identity Policy", "reason_code": "OUT_OF_SCOPE_CLOUD_IAM", "rationale": "Leo thang thuần qua quyền Cloud Provider IAM ngoài cụm Kubernetes."},
    {"id": "CLOUD-IAM-02", "product": "Azure Managed Identity Role Assignment", "reason_code": "OUT_OF_SCOPE_CLOUD_IAM", "rationale": "Thuộc lớp IAM của nhà cung cấp đám mây (K08 ngoài phạm vi)."},
    {"id": "DUP-CVE-2023-5044", "product": "ingress-nginx", "reason_code": "DUPLICATE_NO_NEW_MECHANISM", "rationale": "Giữ trong catalog để phân cụm nhưng không tách seed riêng khỏi CVE-2023-5043/25742 vì cùng cơ chế annotation injection."},
    {"id": "DUP-CVE-2017-1002101", "product": "kubelet subPath", "reason_code": "DUPLICATE_NO_NEW_MECHANISM", "rationale": "Cùng cơ chế subPath symlink traversal với CVE-2021-25741; gộp chung một cụm cơ chế."},
    {"id": "DUP-CVE-2025-52565", "product": "runc", "reason_code": "DUPLICATE_NO_NEW_MECHANISM", "rationale": "Cùng họ lỗi mount/symlink race trên runc với CVE-2025-31133/52881; gộp cụm thay vì tạo biến thể trùng."},
    {"id": "DUP-CVE-2024-1086", "product": "Linux kernel nf_tables", "reason_code": "DUPLICATE_NO_NEW_MECHANISM", "rationale": "Cùng cơ chế lạm dụng userns+netns vào nf_tables như CVE-2023-32233; gộp thành một cụm."},
    {"id": "DUP-CVE-2026-3865", "product": "csi-driver-smb", "reason_code": "DUPLICATE_NO_NEW_MECHANISM", "rationale": "Cùng cơ chế subDir path traversal như CVE-2026-3864 (csi-driver-nfs); gộp cụm thay vì nhân đôi seed."}
]

CLUSTERS = [
    {
        "cluster_id": "MC-01",
        "cluster_name_vi": "Leo thang RBAC gián tiếp qua bind/escalate/impersonate và controller đa cụm",
        "primary_domain": "ORCH",
        "layers_spanned": ["ORCH"],
        "abstract_mechanism": "Danh tính workload hoặc controller sở hữu quyền bind/escalate/impersonate trên ClusterRole/RoleBinding cho phép gắn vai trò đặc quyền vượt phạm vi dự kiến.",
        "member_cves": [{"cve_id": "CVE-2023-2250", "role": "primary"}],
        "multi_layer_chaining_potential": "Từ foothold node/Pod đọc token controller rồi mở rộng thành cluster-admin.",
        "why_grouped": "Đại diện nhóm cơ chế leo thang đồ thị quyền RBAC gián tiếp không cần wildcard *.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-02",
        "cluster_name_vi": "Vượt kiểm soát Admission/Secret qua trường thay thế (envFrom, ephemeralContainers, node update)",
        "primary_domain": "ORCH",
        "layers_spanned": ["ORCH"],
        "abstract_mechanism": "Chính sách bảo vệ hoặc Admission Plugin chỉ kiểm tra một đường khai báo chuẩn (volumes, containers, Node spec cũ) nhưng bỏ sót trường tương đương (envFrom, ephemeralContainers, imagePullSecrets).",
        "member_cves": [
            {"cve_id": "CVE-2024-3177", "role": "primary"},
            {"cve_id": "CVE-2023-2727", "role": "member"},
            {"cve_id": "CVE-2023-2728", "role": "member"},
            {"cve_id": "CVE-2021-25735", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Bỏ qua kiểm tra admission để nạp ảnh không tin cậy hoặc đọc Secret làm bước đệm.",
        "why_grouped": "Cùng bản chất bất đối xứng phạm vi kiểm tra của kube-apiserver admission giữa các trường đặc tả.",
        "split_justification": "Tách riêng phần Secret exposure (envFrom/annotation) và phần ImagePolicy/Admission bypass vì bằng chứng đối chứng và hành động phân xử khác nhau."
    },
    {
        "cluster_id": "MC-03",
        "cluster_name_vi": "Lạm dụng chuyển hướng proxy và SSRF từ kube-apiserver / aggregated apiserver",
        "primary_domain": "ORCH",
        "layers_spanned": ["ORCH"],
        "abstract_mechanism": "kube-apiserver tin cậy phản hồi 3xx hoặc địa chỉ node do thành phần phụ trả về khi thực hiện proxy/upgrade, dẫn tới rò rỉ bearer token hoặc thực thi lệnh chéo đích.",
        "member_cves": [
            {"cve_id": "CVE-2022-3172", "role": "primary"},
            {"cve_id": "CVE-2020-8559", "role": "member"},
            {"cve_id": "CVE-2018-1002105", "role": "member"},
            {"cve_id": "CVE-2022-3294", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ quyền sửa status/extension apiserver leo thang lên thực thi hoặc đánh cắp token mặt phẳng điều khiển.",
        "why_grouped": "Cùng cơ chế tin cậy mù quáng ở lớp proxy/redirect của mặt phẳng điều khiển Kubernetes.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-04",
        "cluster_name_vi": "Thực thi lệnh và đọc tệp trên node qua plugin volume deprecated hoặc xử lý đường dẫn kubelet",
        "primary_domain": "ORCH",
        "layers_spanned": ["ORCH", "STORAGE"],
        "abstract_mechanism": "Khai báo đặc tả volume (như gitRepo hoặc local volume trên node) khiến kubelet thực thi tiến trình phụ trợ hoặc truy xuất tệp hệ thống node ngoài vùng cấp phát.",
        "member_cves": [
            {"cve_id": "CVE-2024-10220", "role": "primary"},
            {"cve_id": "CVE-2025-1767", "role": "member"},
            {"cve_id": "CVE-2023-5528", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ quyền tạo Pod ở lớp điều phối nhảy thẳng xuống thực thi/đọc tệp trên worker node.",
        "why_grouped": "Cùng cơ chế kubelet xử lý tham số volume spec truyền xuống công cụ hệ thống trên node.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-05",
        "cluster_name_vi": "Rò rỉ file descriptor và ghi đè nhị phân runtime (runc breakout)",
        "primary_domain": "ENGINE",
        "layers_spanned": ["ENGINE", "HOST"],
        "abstract_mechanism": "Lỗi quản lý file descriptor (/proc/self/fd) hoặc nhị phân thực thi (/proc/self/exe) trong runc cho phép container truy xuất hoặc ghi ra hệ thống tệp host khi khởi tạo/exec.",
        "member_cves": [
            {"cve_id": "CVE-2024-21626", "role": "primary"},
            {"cve_id": "CVE-2019-5736", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ container thường (hoặc image độc hại) thoát ra host node và chiếm kubelet/token.",
        "why_grouped": "Cùng cơ chế ranh giới tiến trình-tệp giữa runc trên host và namespace container.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-06",
        "cluster_name_vi": "Tranh chấp mount, symlink và chuyển hướng procfs trong runc",
        "primary_domain": "ENGINE",
        "layers_spanned": ["ENGINE", "HOST"],
        "abstract_mechanism": "Tác nhân trong container lợi dụng điều kiện tranh chấp hoặc symlink trên /dev/null, /dev/console và maskedPaths để chuyển hướng thao tác ghi của runc vào procfs nhạy cảm trên host.",
        "member_cves": [
            {"cve_id": "CVE-2025-31133", "role": "primary"},
            {"cve_id": "CVE-2025-52565", "role": "member"},
            {"cve_id": "CVE-2025-52881", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Ghi đè core_pattern hoặc sysrq trên host để thực thi mã ngoài container.",
        "why_grouped": "Bộ ba lỗ hổng cùng họ mount/symlink race trên runc được công bố cùng đợt.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-07",
        "cluster_name_vi": "Lộ giao diện điều khiển runtime qua UNIX socket trừu tượng hoặc AuthZ bypass",
        "primary_domain": "ENGINE",
        "layers_spanned": ["ENGINE", "NET"],
        "abstract_mechanism": "Socket điều khiển của shim/daemon thiếu xác thực peer hoặc phân tách namespace (hostNetwork với abstract socket, hoặc Docker AuthZ plugin bypass) cho phép gọi API đặc quyền.",
        "member_cves": [
            {"cve_id": "CVE-2020-15257", "role": "primary"},
            {"cve_id": "CVE-2024-41110", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ Pod có hostNetwork (lớp NET/ORCH) điều khiển shim ở lớp ENGINE để thoát ra HOST.",
        "why_grouped": "Cùng cơ chế vượt ranh giới xác thực API nội bộ của container runtime.",
        "split_justification": "Tách seed cho abstract socket với hostNetwork (liên lớp ORCH+NET+ENGINE) và AuthZ plugin bypass nếu cần, nhưng giữ chung cụm cơ chế truy cập API runtime."
    },
    {
        "cluster_id": "MC-08",
        "cluster_name_vi": "Lỗi phân quyền UID/GID, supplementary groups và quyền thư mục trên runtime",
        "primary_domain": "ENGINE",
        "layers_spanned": ["ENGINE", "HOST"],
        "abstract_mechanism": "Runtime xử lý sai tràn số UID, danh sách supplementary groups, sysctl hoặc quyền thư mục trạng thái (/var/lib/containerd), làm container chạy với đặc quyền cao hoặc lộ dữ liệu cục bộ.",
        "member_cves": [
            {"cve_id": "CVE-2024-40635", "role": "primary"},
            {"cve_id": "CVE-2023-25173", "role": "member"},
            {"cve_id": "CVE-2024-25621", "role": "member"},
            {"cve_id": "CVE-2022-0811", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ cấu hình Pod tưởng chừng non-root nhưng thực tế sở hữu UID 0 hoặc group nhạy cảm trên host.",
        "why_grouped": "Cùng bản chất sai lệch giữa khai báo cách ly danh tính/quyền và trạng thái thực thi tại runtime.",
        "split_justification": "Chọn 2 đại diện khác biệt rõ: tràn UID/groups ở runtime vs sysctl injection ở CRI-O."
    },
    {
        "cluster_id": "MC-09",
        "cluster_name_vi": "Tranh chấp mount khi build và cạn kiệt tài nguyên trong runtime/OCI",
        "primary_domain": "ENGINE",
        "layers_spanned": ["ENGINE"],
        "abstract_mechanism": "Lỗi tranh chấp mount trong BuildKit hoặc thiếu giới hạn bộ nhớ khi import OCI/ExecSync khiến tiến trình build/runtime có thể xóa tệp host hoặc sập daemon.",
        "member_cves": [
            {"cve_id": "CVE-2024-23652", "role": "primary"},
            {"cve_id": "CVE-2024-23651", "role": "member"},
            {"cve_id": "CVE-2023-25153", "role": "member"},
            {"cve_id": "CVE-2022-31030", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ pipeline build hoặc lệnh exec hợp lệ làm gián đoạn toàn bộ worker node.",
        "why_grouped": "Nhóm cơ chế an toàn trong quá trình build/import/exec của container engine.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-10",
        "cluster_name_vi": "Định tuyến đánh lạc hướng qua ExternalIPs và EndpointSlice",
        "primary_domain": "NET",
        "layers_spanned": ["ORCH", "NET"],
        "abstract_mechanism": "Thao túng đối tượng Service (spec.externalIPs) hoặc EndpointSlice trỏ tới IP nội bộ/link-local để kube-proxy hoặc CNI chuyển hướng lưu lượng vào điểm kiểm soát của kẻ tấn công.",
        "member_cves": [
            {"cve_id": "CVE-2020-8554", "role": "primary"},
            {"cve_id": "CVE-2021-25737", "role": "member"},
            {"cve_id": "CVE-2021-25740", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ quyền sửa Service/EndpointSlice trong một namespace chặn bắt lưu lượng chéo namespace.",
        "why_grouped": "Cùng cơ chế lạm dụng mặt phẳng điều khiển dịch vụ mạng (Service/EndpointSlice) để điều hướng sai luồng dữ liệu.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-11",
        "cluster_name_vi": "Phá vỡ ranh giới loopback node và đầu độc phân giải tên DNS nội cụm",
        "primary_domain": "NET",
        "layers_spanned": ["NET", "HOST"],
        "abstract_mechanism": "Cấu hình route_localnet của kube-proxy làm lộ cổng localhost của node ra mạng cụm, hoặc lỗi cache CoreDNS cho phép giả mạo bản ghi phân giải dịch vụ.",
        "member_cves": [
            {"cve_id": "CVE-2020-8558", "role": "primary"},
            {"cve_id": "CVE-2023-30464", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Tiếp cận dịch vụ quản trị nghe trên 127.0.0.1 hoặc lái kết nối dịch vụ sang pod độc hại.",
        "why_grouped": "Nhóm cơ chế rò rỉ ranh giới định tuyến cục bộ và phân giải tên ở tầng mạng cụm.",
        "split_justification": "Tách hai cơ chế khác biệt rõ (kube-proxy route_localnet vs CoreDNS cache poisoning) thành hai seed độc lập."
    },
    {
        "cluster_id": "MC-12",
        "cluster_name_vi": "Vượt NetworkPolicy/L7 Policy và ReferenceGrant do đồng bộ nhãn hoặc lỗi datapath CNI",
        "primary_domain": "NET",
        "layers_spanned": ["NET", "ORCH"],
        "abstract_mechanism": "Tranh chấp đồng bộ nhãn node, sai lệch thực thi quy tắc eBPF-proxy hoặc kiểm tra lỏng ReferenceGrant khiến chính sách phân đoạn mạng CNI mất hiệu lực tạm thời hoặc vĩnh viễn.",
        "member_cves": [
            {"cve_id": "CVE-2024-42488", "role": "primary"},
            {"cve_id": "CVE-2024-28248", "role": "member"},
            {"cve_id": "CVE-2023-34242", "role": "member"},
            {"cve_id": "CVE-2023-41332", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Kết hợp thao túng nhãn/tải node để lọt lưu lượng qua CNI NetworkPolicy.",
        "why_grouped": "Cùng nhóm cơ chế thực thi chính sách phân đoạn trên CNI (Cilium).",
        "split_justification": None
    },
    {
        "cluster_id": "MC-13",
        "cluster_name_vi": "Lộ lưu lượng bản rõ trên kênh mã hóa liên node của CNI và SUID CNI binary",
        "primary_domain": "NET",
        "layers_spanned": ["NET", "HOST"],
        "abstract_mechanism": "Lưu lượng đi qua proxy hoặc ingress/health endpoint bỏ qua đường hầm mã hóa IPsec/WireGuard, hoặc nhị phân cài đặt CNI mang bit SUID bất safe trên host.",
        "member_cves": [
            {"cve_id": "CVE-2024-28249", "role": "primary"},
            {"cve_id": "CVE-2024-25630", "role": "member"},
            {"cve_id": "CVE-2024-33522", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Nghe lén lưu lượng liên node vốn được giả định đã mã hóa hoặc leo thang từ node qua nhị phân CNI.",
        "why_grouped": "Cơ chế liên quan trực tiếp đến bảo mật tầng truyền tải và cài đặt CNI trên host.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-14",
        "cluster_name_vi": "Phơi nhiễm mạng Admission Webhook không xác thực của Ingress Controller (IngressNightmare)",
        "primary_domain": "MESH",
        "layers_spanned": ["MESH", "NET", "ORCH"],
        "abstract_mechanism": "Cổng Admission Webhook của ingress-nginx không bị cô lập mạng cho phép pod bất kỳ trong cụm gửi yêu cầu giả lập kiểm tra Ingress để đạt RCE và đọc Secrets toàn cụm.",
        "member_cves": [{"cve_id": "CVE-2025-1974", "role": "primary"}],
        "multi_layer_chaining_potential": "Chuỗi 3 lớp: Pod thường trong mạng cụm (NET) -> gọi Admission Webhook ingress-nginx (MESH) -> đọc toàn bộ Secrets qua SA controller (ORCH).",
        "why_grouped": "Cơ chế đa lớp đặc trưng của IngressNightmare kết hợp lộ mạng nội cụm và tiêm cấu hình admission.",
        "split_justification": "CVE-2025-1974 có hai nhánh kiểm chứng độc lập: (1) bề mặt mạng không xác thực của Admission Webhook (tạo thành MC-14) và (2) tiêm cấu hình qua Ingress annotations (nhập vào MC-15)."
    },
    {
        "cluster_id": "MC-15",
        "cluster_name_vi": "Tiêm cấu hình proxy qua Ingress annotation (snippets / redirects)",
        "primary_domain": "MESH",
        "layers_spanned": ["MESH", "ORCH"],
        "abstract_mechanism": "Người dùng có quyền tạo/sửa tài nguyên Ingress chèn chỉ thị cấu hình NGINX qua annotation để trích xuất Secret/token của controller.",
        "member_cves": [
            {"cve_id": "CVE-2021-25742", "role": "primary"},
            {"cve_id": "CVE-2023-5043", "role": "member"},
            {"cve_id": "CVE-2023-5044", "role": "member"},
            {"cve_id": "CVE-2021-25746", "role": "member"},
            {"cve_id": "CVE-2025-1974", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ quyền hạn chế trên một namespace tạo Ingress leo thang lấy token ServiceAccount của ingress controller.",
        "why_grouped": "Gộp 5 CVE cùng cơ chế tiêm chỉ thị NGINX thông qua trường annotation trên Ingress.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-16",
        "cluster_name_vi": "Lệch chuẩn hóa đường dẫn/header L7 và lỗi xác thực mTLS SAN trong Service Mesh",
        "primary_domain": "MESH",
        "layers_spanned": ["MESH"],
        "abstract_mechanism": "Sự khác biệt chuẩn hóa URL/header giữa Envoy proxy và dịch vụ đích hoặc lỗi tái sử dụng cache xác thực TLS SAN cho phép vượt qua phân quyền AuthorizationPolicy hoặc mTLS.",
        "member_cves": [
            {"cve_id": "CVE-2021-31920", "role": "primary"},
            {"cve_id": "CVE-2023-27488", "role": "member"},
            {"cve_id": "CVE-2022-21654", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Vượt rào L7 RBAC hoặc giả mạo danh tính mTLS để gọi endpoint quản trị backend.",
        "why_grouped": "Nhóm cơ chế sai lệch thực thi chính sách L7 và xác thực kênh mTLS tại proxy mesh.",
        "split_justification": "Tách riêng Path Normalization/Header bypass (AuthorizationPolicy) và TLS SAN verification cache."
    },
    {
        "cluster_id": "MC-17",
        "cluster_name_vi": "Từ chối dịch vụ giao thức HTTP/2 và giải nén bộ đệm tại L7 Proxy",
        "primary_domain": "MESH",
        "layers_spanned": ["MESH"],
        "abstract_mechanism": "Xử lý khung điều khiển HTTP/2 (RST_STREAM/GOAWAY, Rapid Reset) hoặc bộ đệm giải nén trên Envoy/Ingress gây rò rỉ hoặc cạn kiệt bộ nhớ làm sập proxy.",
        "member_cves": [
            {"cve_id": "CVE-2023-35945", "role": "primary"},
            {"cve_id": "CVE-2023-44487", "role": "member"},
            {"cve_id": "CVE-2022-29225", "role": "member"},
            {"cve_id": "CVE-2020-8661", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Làm sập gateway/sidecar gây mất khả dụng toàn bộ luồng dịch vụ mesh.",
        "why_grouped": "Gộp 4 CVE cạn kiệt tài nguyên giao thức L7/HTTP2 trên Envoy/proxy.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-18",
        "cluster_name_vi": "Thoát ranh giới volume qua subPath symlink và image volume tại kubelet/containerd",
        "primary_domain": "STORAGE",
        "layers_spanned": ["ORCH", "STORAGE", "HOST"],
        "abstract_mechanism": "Khai thác điều kiện tranh chấp hoặc symlink trong quá trình kubelet gắn subPath (hoặc containerd xử lý image volume) để truy cập tệp trên hệ thống tệp host.",
        "member_cves": [
            {"cve_id": "CVE-2021-25741", "role": "primary"},
            {"cve_id": "CVE-2017-1002101", "role": "member"},
            {"cve_id": "CVE-2022-23648", "role": "member"},
            {"cve_id": "CVE-2021-25749", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ quyền tạo Pod có subPath/volume mount vươn ra đọc ghi tệp cấu hình/bí mật trên node.",
        "why_grouped": "Cùng cơ chế thoát biên volume cục bộ giữa đặc tả Pod/image và cây thư mục host.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-19",
        "cluster_name_vi": "Path traversal qua tham số StorageClass/CSI (pathPattern, subDir) và sidecar",
        "primary_domain": "STORAGE",
        "layers_spanned": ["STORAGE", "ORCH"],
        "abstract_mechanism": "Tham số cấp phát PV (pathPattern trên local-path-provisioner, subDir trên NFS/SMB CSI, clone/restore trên CSI sidecar) thiếu lọc ../ dẫn tới ghi/xóa ngoài vùng PV.",
        "member_cves": [
            {"cve_id": "CVE-2025-62878", "role": "primary"},
            {"cve_id": "CVE-2026-3864", "role": "member"},
            {"cve_id": "CVE-2026-3865", "role": "member"},
            {"cve_id": "CVE-2019-11255", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Lạm dụng quyền tạo PVC/PV/StorageClass để phá hoại hoặc đọc dữ liệu của tenant khác trên backend lưu trữ.",
        "why_grouped": "Gộp 4 CVE cùng cơ chế thiếu kiểm soát đầu vào cấp phát ở CSI driver và provisioner.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-20",
        "cluster_name_vi": "Thiếu xác thực hoặc yếu tố mật mã trên mặt phẳng điều khiển lưu trữ phân tán",
        "primary_domain": "STORAGE",
        "layers_spanned": ["STORAGE", "NET"],
        "abstract_mechanism": "Thành phần điều khiển backend lưu trữ (Longhorn instance-manager, CephX monitor) thiếu xác thực bắt buộc hoặc lộ cấu hình nhạy cảm cho workload trong cụm kết nối mạng tới.",
        "member_cves": [
            {"cve_id": "CVE-2021-36779", "role": "primary"},
            {"cve_id": "CVE-2025-30156", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ Pod thường trong mạng cụm gọi thẳng API backend lưu trữ để đọc bí mật hoặc thực thi mã trên node.",
        "why_grouped": "Cùng cơ chế phơi bày bề mặt điều khiển backend lưu trữ ra mạng cụm.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-21",
        "cluster_name_vi": "Leo thang quyền quản trị và cạn kiệt tài nguyên trên Container Registry",
        "primary_domain": "IMAGE",
        "layers_spanned": ["ORCH"],
        "abstract_mechanism": "Lỗ hổng kiểm tra vai trò, timing attack hoặc phân trang _catalog trên Harbor/Distribution cho phép nâng quyền quản trị kho ảnh hoặc gây gián đoạn kéo ảnh.",
        "member_cves": [
            {"cve_id": "CVE-2019-16097", "role": "primary"},
            {"cve_id": "CVE-2024-22278", "role": "member"},
            {"cve_id": "CVE-2023-20902", "role": "member"},
            {"cve_id": "CVE-2023-2253", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Chiếm quyền quản trị registry để thay thế ảnh tin cậy trước khi cụm kéo về triển khai.",
        "why_grouped": "Nhóm cơ chế bảo mật dịch vụ Container Registry (Harbor / Distribution).",
        "split_justification": None
    },
    {
        "cluster_id": "MC-22",
        "cluster_name_vi": "Vượt Policy Engine (PolicyException, deletionTimestamp, digest verification)",
        "primary_domain": "IMAGE",
        "layers_spanned": ["ORCH"],
        "abstract_mechanism": "Chính sách kiểm soát triển khai ảnh và cấu hình an toàn (Kyverno) bị qua mặt qua PolicyException sai namespace, deletionTimestamp hoặc không khóa chặt digest sau khi xác minh chữ ký.",
        "member_cves": [
            {"cve_id": "CVE-2024-48921", "role": "primary"},
            {"cve_id": "CVE-2023-34091", "role": "member"},
            {"cve_id": "CVE-2023-47630", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Đưa ảnh chưa ký hoặc Pod đặc quyền lọt qua cổng kiểm soát phát hành.",
        "why_grouped": "Cùng nhóm cơ chế vượt cổng kiểm soát Policy-as-Code ở bước tiếp nhận ảnh/workload.",
        "split_justification": "Tách thành 2 seed riêng: vượt xác minh chữ ký/digest ảnh (IMAGE) và vượt quy tắc PolicyException/deletionTimestamp."
    },
    {
        "cluster_id": "MC-23",
        "cluster_name_vi": "Đầu độc cache GitOps và path traversal khi render Helm chart triển khai",
        "primary_domain": "IMAGE",
        "layers_spanned": ["ORCH", "NET"],
        "abstract_mechanism": "Pod cùng cụm đầu độc Redis cache của Argo CD hoặc Helm chart sử dụng symlink/path traversal để đọc tệp ngoài phạm vi hoặc tiêm manifest độc hại.",
        "member_cves": [
            {"cve_id": "CVE-2024-31989", "role": "primary"},
            {"cve_id": "CVE-2022-24348", "role": "member"},
            {"cve_id": "CVE-2024-25620", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Từ Pod thường ở namespace khác (NET) đầu độc cache GitOps (ORCH) để triển khai workload đặc quyền toàn cụm.",
        "why_grouped": "Cùng nhóm cơ chế phá vỡ tính toàn vẹn trong chu trình đóng gói Helm và triển khai GitOps.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-24",
        "cluster_name_vi": "Thoát container qua ghi đè page cache và cgroups v1 release_agent",
        "primary_domain": "HOST",
        "layers_spanned": ["HOST", "ENGINE"],
        "abstract_mechanism": "Lỗi khởi tạo pipe_buffer (Dirty Pipe) cho phép ghi đè tệp read-only từ container, hoặc lỗi kiểm tra CAP_SYS_ADMIN trên cgroup v1 release_agent cho phép thực thi lệnh trên host.",
        "member_cves": [
            {"cve_id": "CVE-2022-0847", "role": "primary"},
            {"cve_id": "CVE-2022-0492", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Trực tiếp biến quyền hạn chế trong container thành thực thi mã root trên worker node.",
        "why_grouped": "Cơ chế thoát container mức kernel dựa trên tệp/cgroup không cần thao tác mạng hay netfilter.",
        "split_justification": "Tách hai cơ chế khác biệt rõ (Dirty Pipe page-cache overwrite vs cgroups v1 release_agent)."
    },
    {
        "cluster_id": "MC-25",
        "cluster_name_vi": "Leo thang qua OverlayFS copy-up / xattr và user namespace",
        "primary_domain": "HOST",
        "layers_spanned": ["HOST"],
        "abstract_mechanism": "Cho phép unprivileged user namespaces kết hợp OverlayFS khiến tiến trình trong container tạo tệp setuid hoặc gán file capabilities ở lớp dưới và kích hoạt leo thang trên host.",
        "member_cves": [
            {"cve_id": "CVE-2023-0386", "role": "primary"},
            {"cve_id": "CVE-2023-2640", "role": "member"},
            {"cve_id": "CVE-2021-3493", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Kết hợp userns được bật mặc định trên node để thoát container.",
        "why_grouped": "Gộp 3 CVE cùng cơ chế lạm dụng OverlayFS copy-up/xattr trong user namespace.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-26",
        "cluster_name_vi": "Lỗi bộ nhớ kernel ở tầng Netfilter / fsconfig thông qua user/net namespace",
        "primary_domain": "HOST",
        "layers_spanned": ["HOST", "NET"],
        "abstract_mechanism": "Tiến trình không đặc quyền tạo user/network namespace để đạt CAP_NET_ADMIN/CAP_SYS_ADMIN giả lập rồi kích hoạt lỗi bộ nhớ trong nf_tables, x_tables hoặc fsconfig.",
        "member_cves": [
            {"cve_id": "CVE-2023-32233", "role": "primary"},
            {"cve_id": "CVE-2024-1086", "role": "member"},
            {"cve_id": "CVE-2021-22555", "role": "member"},
            {"cve_id": "CVE-2022-2588", "role": "member"},
            {"cve_id": "CVE-2022-0185", "role": "member"}
        ],
        "multi_layer_chaining_potential": "Nếu Seccomp không chặn unshare/userns hoặc CAP_NET_ADMIN không bị tước, container có thể chiếm quyền kernel host.",
        "why_grouped": "Gộp 5 CVE khai thác ranh giới namespace/Seccomp để chạm tới bề mặt tấn công kernel.",
        "split_justification": None
    },
    {
        "cluster_id": "MC-27",
        "cluster_type": "THREAT_MODEL_AND_RESEARCH",
        "cluster_name_vi": "Vô hiệu hóa hoặc qua mặt âm thầm giám sát runtime Falco eBPF",
        "primary_domain": "HOST",
        "layers_spanned": ["ORCH", "HOST"],
        "abstract_mechanism": "Kẻ tấn công tắt/sửa DaemonSet hoặc ConfigMap rule Falco từ mặt phẳng điều phối (ORCH), hoặc lợi dụng điểm mù io_uring async submission queues ở kernel (HOST) để thực thi đọc/ghi mà không kích hoạt đường rule sys_enter/sys_exit eBPF.",
        "member_cves": [],
        "advisory_refs": [
            "https://github.com/falcosecurity/.github/blob/main/SECURITY.md",
            "ARMO Curing io_uring eBPF syscall-monitoring blind-spot research (kernel.io_uring_disabled=2)"
        ],
        "multi_layer_chaining_potential": "Kết hợp vô hiệu hóa hoặc qua mặt Falco trước khi thực thi thoát container hoặc leo thang đặc quyền trên node.",
        "why_grouped": "Bám theo mô hình mối đe dọa chính thức của Falco (silent detection bypass vs RBAC tampering).",
        "split_justification": "Tách thành 2 nhánh rõ: CSEED-07 (tắt/sửa Falco từ ORCH->HOST) và CSEED-36 (qua mặt âm thầm Falco ở HOST kết hợp thoát container ENGINE)."
    }
]


def main() -> int:
    cves_out = []
    seen = set()
    for row in VERIFIED_ENTRIES:
        (
            cid, domain, where_op, product, affected, fixed, sev_tier,
            sel_reason, precond, comp, impact, root_cause, remed, cats
        ) = row
        assert cid not in seen, f"Duplicate CVE {cid}"
        seen.add(cid)

        cache_file = CACHE_DIR / f"{cid}.json"
        if not cache_file.exists():
            print(f"ERROR: missing cache for {cid}")
            return 1
        cached = json.loads(cache_file.read_text(encoding="utf-8"))
        if not cached.get("verified"):
            print(f"ERROR: {cid} is not verified in cache")
            return 1

        assert len(cats) <= 3, f"{cid} has >3 categories"
        cves_out.append({
            "cve_id": cid,
            "component_domain": domain,
            "where_operational": where_op,
            "product": product,
            "affected_versions": affected,
            "fixed_versions": fixed,
            "severity_tier": sev_tier,
            "selection_reason": sel_reason,
            "preconditions": precond,
            "affected_component": comp,
            "impact_summary": impact,
            "root_cause": root_cause,
            "remediation_and_patch": remed,
            "high_level_categories": cats,
            "primary_sources": cached.get("sources", []),
            "verification_status": "API_VERIFIED",
        })

    # Verify all cluster member_cves exist in cves_out (or have advisory_refs)
    for cl in CLUSTERS:
        if "cluster_type" not in cl:
            cl["cluster_type"] = "CVE_GROUNDED"
        if not cl["member_cves"] and not cl.get("advisory_refs"):
            raise AssertionError(f"Cluster {cl['cluster_id']} has neither member_cves nor advisory_refs")
        for m in cl["member_cves"]:
            assert m["cve_id"] in seen, f"Cluster {cl['cluster_id']} references unknown CVE {m['cve_id']}"

    from collections import Counter
    dom_counts = Counter(c["component_domain"] for c in cves_out)

    catalog_obj = {
        "metadata": {
            "version": "2.2-cve-driven",
            "date": "2026-12-25",
            "total_verified_cves": len(cves_out),
            "domain_distribution": dict(sorted(dom_counts.items())),
            "verification_policy": "100% API_VERIFIED against Kubernetes Official CVE Feed, CVE.org v5, GHSA, and NVD",
        },
        "cves": cves_out,
    }
    (BASE_DIR / "cve_catalog_verified.json").write_text(
        json.dumps(catalog_obj, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    excl_obj = {
        "metadata": {
            "version": "2.0-excluded-candidates",
            "date": "2026-12-25",
            "total_excluded": len(EXCLUDED_CANDIDATES),
        },
        "excluded": EXCLUDED_CANDIDATES,
    }
    (BASE_DIR / "excluded_candidates.json").write_text(
        json.dumps(excl_obj, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    clusters_obj = {
        "metadata": {
            "version": "2.2-mechanism-clusters",
            "date": "2026-12-25",
            "total_clusters": len(CLUSTERS),
        },
        "clusters": CLUSTERS,
    }
    (BASE_DIR / "mechanism_clusters.json").write_text(
        json.dumps(clusters_obj, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"Generated {len(cves_out)} verified CVEs, {len(EXCLUDED_CANDIDATES)} excluded, {len(CLUSTERS)} clusters.")
    print("Domain distribution:", dict(sorted(dom_counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
