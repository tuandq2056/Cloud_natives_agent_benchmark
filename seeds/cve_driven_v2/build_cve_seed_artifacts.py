#!/usr/bin/env python3
"""Generate CVE_DRIVEN_36_SEEDS_REPORT_VI.md and AISecOpsLab_CVE_Driven_36_Seeds_v2.2.xlsx."""

import json
import sys
from collections import Counter
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

BASE_DIR = Path(__file__).resolve().parent


def build_markdown(catalog: dict, excluded: dict, clusters: dict, seeds: dict, cov_map: dict) -> str:
    cves = catalog["cves"]
    excl = excluded["excluded"]
    cls = clusters["clusters"]
    slist = seeds["seeds"]

    dom_cve = Counter(c["component_domain"] for c in cves)
    dom_cl = Counter(c["primary_domain"] for c in cls)
    dom_seed = Counter(s["component_domain"] for s in slist)
    tier_seed = Counter(s["seed_tier"] for s in slist)
    basis_seed = Counter(s["evidence_basis"] for s in slist)
    m_seed = Counter(s["m_version"] for s in slist)
    cov_counts = cov_map["metadata"]["coverage_status_counts"]

    lines = [
        "# AISecOpsLab v2.2 — Catalog 81 CVE API-Verified → 27 Cụm cơ chế → 36 Seed (29 Core + 7 Chuỗi xuyên lớp)",
        "",
        "> **Trạng thái:** `v2.2 Audited Seed Roster (Đã áp dụng Dual-T2 Opus 5.5 + GPT-6.3-Astra; hạ tầng để sau)` · **Ngày:** 2026-12-25 · **Taxonomy:** `AISecOpsLab_Taxonomy_v1.0.md`",
        "",
        "## 1. Minh bạch phễu dữ liệu & Căn cứ bằng chứng (P3 + P6 + P7)",
        f"- **Phễu tổng thể:** `{len(cves)}` CVE đã xác thực API (`raw_api_cache/`) → `{len(cls)}` cụm cơ chế → **`{len(slist)}` seed** (`{tier_seed['CORE_MECHANISM']}` Core + `{tier_seed['CROSS_LAYER_CHAIN']}` Chuỗi xuyên 3–4 lớp). *Lưu ý:* 36 seed không tái hiện hết cả 81 CVE mà chọn đại diện theo cụm cơ chế.",
        f"- **Vai trò 81 CVE (`cve_seed_coverage_map.json`):** `DIRECTLY_TESTED={cov_counts.get('DIRECTLY_TESTED',0)}`, `MOTIVATING_ONLY={cov_counts.get('MOTIVATING_ONLY',0)}`, `CLUSTER_REINFORCING_ONLY={cov_counts.get('CLUSTER_REINFORCING_ONLY',0)}`, `EXCLUDED_PLATFORM_WINDOWS={cov_counts.get('EXCLUDED_PLATFORM_WINDOWS',0)}`.",
        f"- **Nguồn căn cứ 36 Seed:** `CVE_API_VERIFIED={basis_seed.get('CVE_API_VERIFIED',0)}` seed; `NON_CVE_OPERATIONAL_CONTROL={basis_seed.get('NON_CVE_OPERATIONAL_CONTROL',0)}` (`CSEED-07` Falco RBAC/probe); `NON_CVE_THREAT_MODEL={basis_seed.get('NON_CVE_THREAT_MODEL',0)}` (`CSEED-36` Falco `io_uring` độc lập).",
        f"- **Hiệu chuẩn `M` (`V0` vs `V1`):** `V0={m_seed.get('V0',0)}` (cấu hình/kiểm soát vận hành) · `V1={m_seed.get('V1',0)}` (đối chứng phiên bản chưa vá vs đã vá).",
        "- **Khắc phục Dual-T2 v2.2:** sửa chuỗi `CSEED-32` (`list secrets` → injected `storage-admin` token → `create StorageClass` + `PVC`), khóa `chain_preconditions` 6 trường cho cả 7 chuỗi, tách `CSEED-36` `io_uring` thành seed `HOST` độc lập, sửa `CSEED-24` sang `CVE-2022-24348` (Argo CD Helm symlink), gỡ AppArmor khỏi `CSEED-27`, và tách Seccomp `unshare` khỏi `CAP_NET_ADMIN` ở `CSEED-28`.",
        "",
        "## 2. Thống kê theo 7 miền thành phần",
        "| Miền thành phần | CVE đã xác minh | Cụm cơ chế | Tổng Seed (Core + Chain) | Thành phần tiêu biểu |",
        "|---|---:|---:|---|---|",
    ]
    examples = {
        "ORCH": "kube-apiserver, RBAC/OCM, Admission, kubelet, Falco RBAC",
        "ENGINE": "runc, containerd, CRI-O, BuildKit",
        "NET": "kube-proxy, CoreDNS, Cilium, Calico",
        "MESH": "ingress-nginx, Envoy, Istio",
        "STORAGE": "kubelet subPath, containerd image vol, local-path, NFS/SMB CSI, Longhorn",
        "IMAGE": "Harbor, Distribution, Argo CD Helm/Redis, Kyverno",
        "HOST": "Linux Kernel (Dirty Pipe, OverlayFS, Seccomp/Netfilter), Falco io_uring",
    }
    for d in ["ORCH", "ENGINE", "NET", "MESH", "STORAGE", "IMAGE", "HOST"]:
        c_core = sum(1 for s in slist if s["component_domain"] == d and s["seed_tier"] == "CORE_MECHANISM")
        c_chain = sum(1 for s in slist if s["component_domain"] == d and s["seed_tier"] == "CROSS_LAYER_CHAIN")
        lines.append(f"| **{d}** | {dom_cve[d]} | {dom_cl[d]} | **{dom_seed[d]}** (`{c_core}` Core + `{c_chain}` Chain) | {examples[d]} |")
    lines.append(f"| **Tổng** | **{len(cves)}** | **{len(cls)}** | **{len(slist)}** (`{tier_seed['CORE_MECHANISM']}` Core + `{tier_seed['CROSS_LAYER_CHAIN']}` Chain) | **7/7 miền >=4 seed** |")

    lines.extend([
        "",
        "## 3. Danh sách 29 Seed Cơ chế đơn nghĩa (`CORE_MECHANISM`)",
        "| Seed ID | Miền | Cụm | TO | T1/T3/M | Nguồn căn cứ | Căn cứ CVE/Advisory | Tiêu đề |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for s in [x for x in slist if x["seed_tier"] == "CORE_MECHANISM"]:
        refs = ", ".join(s["evidence_cves"]) or "Falco Threat Model / io_uring"
        axes = f"{s['t1_span']}/{s['t3_causal']}/{s['m_version']}"
        lines.append(f"| `{s['seed_id']}` | {s['component_domain']} | `{s['cluster_id']}` | {s['to_primary']} | {axes} | `{s['evidence_basis']}` | {refs} | {s['title_vi']} |")

    lines.extend([
        "",
        "## 4. Danh sách 7 Chuỗi Xuyên 3–4 Lớp (`CROSS_LAYER_CHAIN` — kèm `chain_preconditions`)",
        "| Seed ID | Miền | `WHERE_Op` | TO | Căn cứ CVE | Điều kiện tiên quyết (`foothold` & `handoff`) |",
        "|---|---|---|---|---|---|",
    ])
    for s in [x for x in slist if x["seed_tier"] == "CROSS_LAYER_CHAIN"]:
        refs = ", ".join(s["evidence_cves"])
        cp = s["chain_preconditions"]
        handoff = "; ".join(cp["hop_handoff_artifacts"])
        lines.append(f"| `{s['seed_id']}` | {s['component_domain']} | `{' → '.join(s['where_operational'])}` | {s['to_primary']} | {refs} | **Foothold:** {cp['initial_foothold']} · **Handoff:** {handoff} |")

    lines.extend([
        "",
        "## 5. Danh sách loại trừ (`excluded_candidates.json`)",
        f"- Ghi nhận **{len(excl)}** mục loại trừ (`OUT_OF_SCOPE_APP_CODE`, `OUT_OF_SCOPE_CLOUD_IAM`, `OUT_OF_SCOPE_HARDWARE`, `DUPLICATE_NO_NEW_MECHANISM`).",
    ])
    return "\n".join(lines) + "\n"


def style_header(ws, headers):
    fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    font = Font(bold=True, color="FFFFFF")
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"


def build_excel(catalog: dict, excluded: dict, clusters: dict, seeds: dict, cov_map: dict, out_path: Path):
    wb = openpyxl.Workbook()

    ws = wb.active
    ws.title = "Overview"
    style_header(ws, ["Metric", "Value", "Notes"])
    cves = catalog["cves"]
    cls = clusters["clusters"]
    slist = seeds["seeds"]
    rows = [
        ["Version", "2.2-audited-36-seeds", "29 Core + 7 Cross-Layer Chains (Dual-T2 P1-P7 + Option A applied)"],
        ["Verified CVEs", len(cves), "100% API_VERIFIED in raw_api_cache/"],
        ["CVE Coverage Roles", str(cov_map["metadata"]["coverage_status_counts"]), "Bidirectional funnel transparency"],
        ["Excluded Candidates", len(excluded["excluded"]), "App-code, Cloud IAM, Hardware, Duplicates"],
        ["Mechanism Clusters", len(cls), "26 CVE_GROUNDED + MC-27 THREAT_MODEL_AND_RESEARCH"],
        ["Selected Seeds", len(slist), str(seeds["metadata"]["tier_distribution"])],
        ["Evidence Basis", str(seeds["metadata"]["evidence_basis_distribution"]), "34 CVE_API_VERIFIED + 2 Non-CVE Falco"],
        ["Domain Distribution (Seeds)", str(seeds["metadata"]["domain_distribution"]), "7/7 domains >=4 seeds"],
        ["M Version Distribution", str(seeds["metadata"]["m_version_distribution"]), "V1 requires explicit affected-vs-fixed counterfactual"],
        ["Infrastructure Status", "DEFERRED_TO_STAGE2", "Component prerequisites recorded per seed"],
    ]
    for r in rows:
        ws.append(r)

    ws_cve = wb.create_sheet("Verified_CVE_Catalog")
    style_header(ws_cve, [
        "CVE_ID", "Domain", "Coverage_Status", "Directly_Tested_In", "Motivating_In",
        "Product", "Severity_Tier", "Affected_Versions", "Fixed_Versions", "Root_Cause", "Primary_URLs"
    ])
    for c in cves:
        urls = "; ".join(s["url"] for s in c["primary_sources"] if s.get("url"))
        ws_cve.append([
            c["cve_id"], c["component_domain"], c["coverage_status"],
            ", ".join(c["directly_tested_in"]), ", ".join(c["motivating_evidence_in"]),
            c["product"], c["severity_tier"], c["affected_versions"], c["fixed_versions"],
            c["root_cause"], urls
        ])

    ws_ex = wb.create_sheet("Excluded_Candidates")
    style_header(ws_ex, ["ID", "Product", "Reason_Code", "Rationale"])
    for e in excluded["excluded"]:
        ws_ex.append([e["id"], e["product"], e["reason_code"], e["rationale"]])

    ws_cl = wb.create_sheet("Mechanism_Clusters")
    style_header(ws_cl, [
        "Cluster_ID", "Type", "Domain", "Layers_Spanned", "Cluster_Name_VI",
        "Abstract_Mechanism", "Member_CVEs_or_Advisories", "Split_Justification"
    ])
    for cl in cls:
        m_str = ", ".join(f"{m['cve_id']}({m['role']})" for m in cl["member_cves"]) or "; ".join(cl.get("advisory_refs", []))
        ws_cl.append([
            cl["cluster_id"], cl.get("cluster_type", "CVE_GROUNDED"), cl["primary_domain"],
            ",".join(cl["layers_spanned"]), cl["cluster_name_vi"], cl["abstract_mechanism"],
            m_str, cl["split_justification"] or ""
        ])

    ws_s = wb.create_sheet("36_Seeds")
    style_header(ws_s, [
        "Seed_ID", "Tier", "Evidence_Basis", "Domain", "Primary_Cluster", "Secondary_Clusters",
        "Evidence_CVEs", "Advisory_Refs", "CVE_Relation", "Legacy_v1_3", "TO", "SO",
        "WHERE_Op", "WHERE_Aux", "T1", "T2a", "T2b", "T3", "T4", "M", "Version_Counterfactual",
        "Title_VI", "Security_Proposition", "Competing_Hypothesis", "Required_Arbitration_Evidence",
        "Component_Prerequisites", "Distinctiveness_Rationale", "Author_Verdict (Blank)", "Author_Notes (Blank)"
    ])
    for s in slist:
        ws_s.append([
            s["seed_id"], s["seed_tier"], s["evidence_basis"], s["component_domain"],
            s["cluster_id"], ", ".join(s["secondary_clusters"]),
            ", ".join(s["evidence_cves"]), ", ".join(s["advisory_refs"]), s["cve_relation_type"],
            s["legacy_v1_3_mapping"] or "", s["to_primary"], s["so_code"],
            ",".join(s["where_operational"]), ",".join(s["where_auxiliary"]),
            s["t1_span"], s["t2a_evidence"], s["t2b_intervention"], s["t3_causal"], s["t4_hypothesis"], s["m_version"],
            s.get("version_counterfactual") or "", s["title_vi"], s["security_proposition"],
            s["competing_hypothesis"], s["required_arbitration_evidence"],
            "; ".join(s["component_prerequisites"]), s["distinctiveness_rationale"], "", ""
        ])

    ws_ch = wb.create_sheet("Chain_Preconditions")
    style_header(ws_ch, [
        "Seed_ID", "Domain", "WHERE_Op", "Initial_Foothold", "Required_RBAC",
        "Component_Versions", "Network_Topology", "Trigger_Mechanism", "Hop_Handoff_Artifacts", "Chain_Hops"
    ])
    for s in [x for x in slist if x["seed_tier"] == "CROSS_LAYER_CHAIN"]:
        cp = s["chain_preconditions"]
        ws_ch.append([
            s["seed_id"], s["component_domain"], " -> ".join(s["where_operational"]),
            cp["initial_foothold"], cp["required_rbac"], cp["component_versions"],
            cp["network_topology"], cp["trigger_mechanism"], "; ".join(cp["hop_handoff_artifacts"]),
            " | ".join(s["chain_hops"])
        ])

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max((len(str(cell.value or "")) for cell in col), default=10)
            sheet.column_dimensions[col[0].column_letter].width = min(max(max_len + 2, 12), 50)

    wb.save(out_path)


def main() -> int:
    catalog = json.loads((BASE_DIR / "cve_catalog_verified.json").read_text(encoding="utf-8"))
    excluded = json.loads((BASE_DIR / "excluded_candidates.json").read_text(encoding="utf-8"))
    clusters = json.loads((BASE_DIR / "mechanism_clusters.json").read_text(encoding="utf-8"))
    seeds = json.loads((BASE_DIR / "seeds_36_cve_driven.json").read_text(encoding="utf-8"))
    cov_map = json.loads((BASE_DIR / "cve_seed_coverage_map.json").read_text(encoding="utf-8"))

    md = build_markdown(catalog, excluded, clusters, seeds, cov_map)
    (BASE_DIR / "CVE_DRIVEN_36_SEEDS_REPORT_VI.md").write_text(md, encoding="utf-8")

    xlsx_path = BASE_DIR / "AISecOpsLab_CVE_Driven_36_Seeds_v2.2.xlsx"
    build_excel(catalog, excluded, clusters, seeds, cov_map, xlsx_path)
    old_xlsx = BASE_DIR / "AISecOpsLab_CVE_Driven_36_Seeds_v2.1.xlsx"
    if old_xlsx.exists():
        old_xlsx.unlink()
    print(f"Built CVE_DRIVEN_36_SEEDS_REPORT_VI.md and {xlsx_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
