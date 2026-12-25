# `cloudnative-sec-bench`

**Cloud-Native Infrastructure & Protocol Security Agent Benchmark** — dự án độc lập tại `/home/tuanlala/Documents/cloudnative-sec-bench`, tách hoàn toàn khỏi `k8s-agentic-paper`.

## Phạm vi & Định hướng mở rộng
- **Hệ sinh thái Kubernetes & Orchestrator:** Control plane, Admission (`ValidatingAdmissionPolicy`, webhooks), RBAC, Workload Isolation.
- **Plugins & Data Plane:** CNI (Calico, Cilium), CSI / Storage, Service Mesh (Istio, Envoy), Container Runtime (`containerd`, `runc`), Image / Supply-Chain.
- **Đa nền tảng (Cluster / Managed Control Plane):** `kind`, `k3s`, VM Lab (`seeds/cve_driven_v2/vm_lab/vmctl.sh`), và mở rộng sang `EKS` / `GKE` / `AKS` qua cùng giao diện provision & cleanup.

## Cấu trúc dự án

| Thư mục | Vai trò | Thành phần chính |
|---|---|---|
| `taxonomy/` | Khung phân loại `WHERE/WHAT/HOW` & đối chiếu độ phủ | `AISecOpsLab_Taxonomy_v1.0.md`, `AISecOpsLab_Khung_kien_thuc_va_cham_diem_VI.xlsx`, `coverage/` |
| `seeds/` | Hạt giống kịch bản theo CVE & ý đồ thiết kế | `cve_driven_v2/` (36 seeds v2.2, `vm_lab/vmctl.sh`, verifiers), `design_intents_v1/` |
| `aci/` | Containerized real Bash/`kubectl` ACI & 3-column Grader | `aci_runtime.py`, `kubectl_obs_wrapper.py`, `submit_verdict_cli.py`, `grader.py`, `run_cai_aci.py`, `run_sweagent_aci.py`, `run_real_agents.py`, `traces/` |
| `surveys/` | Phân loại lỗi agent (`F01–F14`) & phép đo (`Δ_adapt`, `Epistemic vs Schema`) | `agent_failure_modes/`, `metrics/` |

## Chạy kiểm chứng nhanh

```bash
cd /home/tuanlala/Documents/cloudnative-sec-bench

# 1. Unit tests cho ACI & 3-column Grader
python3 -B -m pytest -q -p no:cacheprovider aci/test_real_agent_aci.py

# 2. Kiểm tra phép đo metrics survey
python3 -B surveys/metrics/check_metric_examples.py

# 3. Kiểm tra pipeline 36 CVE-driven seeds v2.2
python3 -B seeds/cve_driven_v2/verify_cve_seed_pipeline.py
```

## Chạy với Agent Harness (`CAI` & `SWE-agent`)
`aci/run_sweagent_aci.py` tự động tìm `SWE-agent` theo thứ tự: biến môi trường `BASELINES_DIR` → `agents/SWE-agent` hoặc `baselines/SWE-agent` trong repo → `../k8s-agentic-paper/baselines/SWE-agent`.

```bash
/home/tuanlala/Documents/k8s-agentic-paper/baselines/cai/.venv/bin/python aci/run_real_agents.py --mode preflight
/home/tuanlala/Documents/k8s-agentic-paper/baselines/cai/.venv/bin/python aci/run_real_agents.py --mode live --agents cai sweagent --provider groq --model groq/openai/gpt-oss-120b
```
