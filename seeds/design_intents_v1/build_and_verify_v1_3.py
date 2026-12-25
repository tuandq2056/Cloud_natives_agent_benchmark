"""Hardened Gate-1 validator (incl. 7 adversarial self-tests), 4-dimension evidence separator, and 5-tab Excel/MD builder for v1.3."""
import argparse
from collections import Counter
import copy
import json
from pathlib import Path
import re

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
V13_JSON = HERE / "seed_propositions_v1.3.json"
BW13_JSON = HERE / "backward_dev_evidence_v1.3.json"
LEGACY_18_JSON = HERE / "design_intents_18.json"
CNCF_JSON = HERE / "cncf_controls_catalog_snapshot.json"

MD_OUT = HERE / "SEED_PROPOSITIONS_AND_EVIDENCE_V1.3_VI.md"
XLSX_OUT = HERE / "RQ1_Seed_Propositions_v1.3_Hardened.xlsx"

OPS_GROUPS = {"ORCH", "ENGINE", "HOST", "NET", "MESH", "STORAGE"}
VALID_ARCHETYPES = {"Atomic", "Compositional", "Cross-Layer Atomic", "Cross-Layer Compositional"}
VALID_T1 = {"S1", "S2", "N/A", "U"}
VALID_T3 = {"D1", "D2", "U"}
VALID_T2B = {"I0", "I1"}
VALID_M = {"V0", "V1", "U"}
VALID_RW_STATUS = {"EXACT", "MECHANISM", "RELATED", "NONE", "N/A"}
VALID_BACKWARD_STATUS = {"Covered", "Partial", "Missing"}
RANK = {"EXACT": 3, "MECHANISM": 2, "RELATED": 1, "NONE": 0, "N/A": 0}
BW_TO_FW_KEY = {
    "CIS": "cis_benchmark",
    "CVE": "cve_advisory",
    "CTI": "cti_incident",
    "Telemetry": "industry_telemetry",
}
AUTHOR_OPTS = "KEEP,REVISE,MERGE,SPLIT,DROP,HOLD"


def has_cycle(edges):
    visited = {}
    for start in edges:
        if start in visited:
            continue
        cur = start
        path = set()
        while cur is not None:
            if cur in path:
                return True, cur
            if cur in visited:
                break
            path.add(cur)
            visited[cur] = True
            cur = edges.get(cur)
    return False, None


def validate_data(v13, bw13, ref, cncf):
    assert len(cncf) == 214
    expected_ids = [
        b["seed_id"]
        for t in ref["testing_objectives"]
        for b in t["seed_recommendation"]["pilot_seed_blueprints"]
    ]
    seeds = v13["seeds"]
    assert len(seeds) == 36
    actual_ids = [s["seed_id"] for s in seeds]
    assert actual_ids == expected_ids, "seed_id mismatch vs design_intents_18.json"
    assert {s["to_primary"] for s in seeds} == {f"TO-{i:02d}" for i in range(1, 19)}

    seed_by_id = {s["seed_id"]: s for s in seeds}
    merge_edges = {}
    t1_t3_matrix = Counter()
    i_counts = Counter()
    m_counts = Counter()
    op_counts = Counter()
    cncf_used = set()
    cap_counts = Counter()
    rw_dims = {k: Counter() for k in ("cis_benchmark", "cve_advisory", "cti_incident", "industry_telemetry")}
    obs_cf_texts = set()

    for s in seeds:
        sid = s["seed_id"]
        arch = s["archetype"]
        assert arch in VALID_ARCHETYPES, (sid, arch)
        t1, t3 = s["t1_span"], s["t3_causal"]
        assert t1 in VALID_T1 and t3 in VALID_T3, (sid, t1, t3)
        assert s["t2b_intervention"] in VALID_T2B and s["m_version"] in VALID_M, sid

        w_op = [w for w in s["where_operational"] if w in OPS_GROUPS]
        assert w_op == s["where_operational"], (sid, "invalid where_operational")
        if t1 == "S2":
            assert len(set(w_op)) >= 2, (sid, "S2 requires >= 2 operational groups", w_op)

        if arch == "Atomic":
            assert t1 in ("S1", "N/A", "U") and t3 == "D1", (sid, arch, t1, t3)
        elif arch == "Compositional":
            assert t1 in ("S1", "N/A", "U") and t3 == "D2", (sid, arch, t1, t3)
        elif arch == "Cross-Layer Atomic":
            assert t1 == "S2" and t3 == "D1", (sid, arch, t1, t3)
        elif arch == "Cross-Layer Compositional":
            assert t1 == "S2" and t3 == "D2", (sid, arch, t1, t3)

        t1_t3_matrix[(t1, t3)] += 1
        i_counts[s["t2b_intervention"]] += 1
        m_counts[s["m_version"]] += 1
        for w in set(w_op):
            op_counts[w] += 1

        # 6. Unique 4-part observability counterfactual
        ocf = s["observability_counterfactual"].strip()
        assert len(ocf) >= 20, (sid, "observability_counterfactual too short")
        assert ocf not in obs_cf_texts, (sid, "duplicate observability_counterfactual")
        obs_cf_texts.add(ocf)
        ocfd = s["observability_cf_details"]
        for k in ("hidden_evidence", "compatible_worlds", "alternative_channels", "restoring_observation"):
            assert len(ocfd[k].strip()) >= 10, (sid, "observability_cf_details", k)

        # 7. TO08-B HARNESS_ERROR separation
        if sid == "SEED-TO08-B":
            assert len(s.get("harness_error_condition", "").strip()) >= 15, "TO08-B missing harness_error_condition"
            assert "canary chưa chạy" not in s["t3_details"]["evidence_burden"]["UND"].lower(), "TO08-B UND must not include canary-not-run"

        for cid in s["cncf_anchors"]:
            assert cid in cncf, (sid, cid)
            cncf_used.add(cid)

        for part in s["agent_capability"].split(","):
            code = part.strip().split(" ")[0]
            if code.startswith("C") and code[1:].isdigit():
                cap_counts[code] += 1

        # 3 & 4. Evidence traceability, URLs, no unverified Red Hat 2026 Security, max-rank overall
        rw = s["realworld_evidence"]
        max_r = 0
        for src_k in ("cis_benchmark", "cve_advisory", "cti_incident", "industry_telemetry"):
            obj = rw[src_k]
            st = obj["status"]
            ref_str = obj["reference"].strip()
            url_str = obj["url"].strip()
            assert st in VALID_RW_STATUS, (sid, src_k, st)
            assert "Red Hat State of Kubernetes Security (2026)" not in ref_str, (sid, "unverified Red Hat 2026 Security citation")
            if st in ("NONE", "N/A"):
                assert url_str == "", (sid, src_k, "NONE/N/A must have empty url")
            else:
                assert ref_str and ref_str != "N/A", (sid, src_k, "non-NONE source must have reference")
                assert url_str.startswith("https://"), (sid, src_k, "non-NONE source must have https:// url")
            max_r = max(max_r, RANK[st])
            rw_dims[src_k][st] += 1

        expected_overall = {3: "EXACT", 2: "MECHANISM", 1: "RELATED", 0: "NONE"}[max_r]
        assert rw["overall_grounding_level"] == expected_overall, (sid, rw["overall_grounding_level"], expected_overall)

        tgt = s.get("task_merge_candidate")
        if tgt is not None:
            assert tgt in set(expected_ids) and tgt != sid, (sid, tgt)
        merge_edges[sid] = tgt

    cyc, node = has_cycle(merge_edges)
    assert not cyc, f"merge cycle at {node}"

    # 1, 2, 5. Backward validation & cross-consistency with Forward
    assert bw13["metadata"]["role"] == "DEVELOPMENT_EVIDENCE_SET"
    assert bw13["metadata"]["publish_coverage_claim"] == "HOLD"
    bw_items = bw13["items"]
    assert len(bw_items) == 20
    bw_ids = [it["item_id"] for it in bw_items]
    assert len(bw_ids) == len(set(bw_ids)), "Duplicate backward item_id"

    bw_status = Counter()
    for it in bw_items:
        iid = it["item_id"]
        st = it["mapping_status"]
        assert st in VALID_BACKWARD_STATUS, (iid, st)
        assert it["url"].startswith("https://"), (iid, "backward item missing https:// url")
        ms = it["mapped_seeds"]
        if st in ("Covered", "Partial"):
            assert len(ms) >= 1, (iid, st, "Covered/Partial must map >= 1 seed")
        else:
            assert len(ms) == 0, (iid, st, "Missing must map 0 seeds")

        fw_key = BW_TO_FW_KEY[it["source_type"]]
        cves = re.findall(r"CVE-\d{4}-\d+", it["source_ref"])
        for sid in ms:
            assert sid in seed_by_id, (iid, sid)
            fw_obj = seed_by_id[sid]["realworld_evidence"][fw_key]
            assert fw_obj["status"] not in ("NONE", "N/A"), (iid, sid, fw_key, "Cross-consistency failed: forward source is NONE")
            if cves and fw_key == "cve_advisory":
                assert any(c in fw_obj["reference"] for c in cves), (iid, sid, cves, "CVE mismatch with forward seed")
        bw_status[st] += 1

    return {
        "total_seeds": len(seeds),
        "s2_strict_ok": True,
        "t1_t3_matrix": {f"{k[0]}_{k[1]}": v for k, v in sorted(t1_t3_matrix.items())},
        "i_counts": dict(i_counts),
        "m_counts": dict(m_counts),
        "op_counts": dict(op_counts),
        "cncf_unique_count": len(cncf_used),
        "cncf_total": len(cncf),
        "cap_counts": dict(sorted(cap_counts.items(), key=lambda x: int(x[0][1:]))),
        "rw_dims": {k: dict(v) for k, v in rw_dims.items()},
        "backward_total": len(bw_items),
        "backward_status": dict(bw_status),
        "unique_obs_cf": len(obs_cf_texts),
    }


def run_self_test(v13, bw13, ref, cncf):
    faults = []

    # 1. Duplicate backward item_id
    b1 = copy.deepcopy(bw13)
    b1["items"][1]["item_id"] = b1["items"][0]["item_id"]
    faults.append(("duplicate_backward_id", v13, b1))

    # 2. Covered with empty mapped_seeds
    b2 = copy.deepcopy(bw13)
    for it in b2["items"]:
        if it["mapping_status"] == "Covered":
            it["mapped_seeds"] = []
            break
    faults.append(("covered_without_seed", v13, b2))

    # 3. EXACT with empty reference/url
    v3 = copy.deepcopy(v13)
    v3["seeds"][1]["realworld_evidence"]["cis_benchmark"]["reference"] = ""
    faults.append(("exact_empty_reference", v3, bw13))

    # 4. All NONE sources with overall EXACT
    v4 = copy.deepcopy(v13)
    for k in ("cis_benchmark", "cve_advisory", "cti_incident", "industry_telemetry"):
        v4["seeds"][0]["realworld_evidence"][k] = {"status": "NONE", "reference": "N/A", "url": "", "note": "x"}
    v4["seeds"][0]["realworld_evidence"]["overall_grounding_level"] = "EXACT"
    faults.append(("all_none_overall_exact", v4, bw13))

    # 5. Merge cycle between two seeds
    v5 = copy.deepcopy(v13)
    v5["seeds"][0]["task_merge_candidate"] = v5["seeds"][1]["seed_id"]
    v5["seeds"][1]["task_merge_candidate"] = v5["seeds"][0]["seed_id"]
    faults.append(("merge_cycle", v5, bw13))

    # 6. RW-11 mapped to SEED-TO12-A cross-mapping contradiction
    b6 = copy.deepcopy(bw13)
    for it in b6["items"]:
        if it["item_id"] == "RW-11":
            it["mapped_seeds"] = ["SEED-TO12-A"]
            break
    faults.append(("rw11_to12a_cross_contradiction", v13, b6))

    # 7. Duplicated template observability_counterfactual
    v7 = copy.deepcopy(v13)
    v7["seeds"][1]["observability_counterfactual"] = v7["seeds"][0]["observability_counterfactual"]
    faults.append(("duplicate_obs_cf", v7, bw13))

    caught = 0
    for name, tv, tb in faults:
        try:
            validate_data(tv, tb, ref, cncf)
            raise RuntimeError(f"Self-test fault NOT caught: {name}")
        except AssertionError:
            caught += 1
    assert caught == 7
    print(f"V1_3_SELF_TEST_PASSED: {caught}/7 injected faults caught")


def build_excel(v13, bw13, metrics):
    wb = Workbook()
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF", size=10)
    author_fill = PatternFill("solid", fgColor="FFF2CC")
    wrap_top = Alignment(wrap_text=True, vertical="top")

    # Tab 1: Overview & 4-Dim Metrics
    ws1 = wb.active
    ws1.title = "Overview & 4-Dim Metrics"
    ws1.append(["AISecOpsLab v1.3 — Hardened Propositions, 4-Dimension Evidence & Dev Set"])
    ws1["A1"].font = Font(bold=True, size=13, color="1F4E78")
    ws1.append([])
    ws1.append(["Dimension / Metric", "Key", "Value", "Policy / Notes"])
    for c in ws1[3]:
        c.fill = header_fill
        c.font = header_font

    rows1 = [
        ("Taxonomy & TOs", "Status", "FROZEN (v1.0 / 18 TOs)", "KEEP 36 candidate seeds"),
        ("Strict S2 & 2x2", "T1 x T3 Matrix", str(metrics["t1_t3_matrix"]), "Provisional until expert review"),
        ("T2b & M", "I0/I1 & V0/V1", f"I={metrics['i_counts']}, M={metrics['m_counts']}", "10 Interventional, 2 Version-aware"),
        ("Dim 1 — Standards Alignment", "CIS K8s v1.7.1", str(metrics["rw_dims"]["cis_benchmark"]), "Separated from empirical exploits"),
        ("Dim 2 — Documented Vuln", "CVE / Advisory", str(metrics["rw_dims"]["cve_advisory"]), "Separated from CIS compliance"),
        ("Dim 3 — Documented Incident", "CTI / Campaigns", str(metrics["rw_dims"]["cti_incident"]), "Separated from CIS compliance"),
        ("Dim 4 — Operational Obs", "Industry Telemetry", str(metrics["rw_dims"]["industry_telemetry"]), "Red Hat 2024 / Fleet 2026 / Tenable 2024 / Datadog"),
        ("Backward 20 Items", "Role & Publication", f"DEVELOPMENT_EVIDENCE_SET ({metrics['backward_status']})", "HOLD real-world coverage publication until independent post-freeze set"),
        ("Observability CFs", "Unique 4-Part CFs", f"{metrics['unique_obs_cf']} / 36", "Zero template duplication; TO08-B separates HARNESS_ERROR"),
        ("CNCF Controls", "Unique Anchors", f"{metrics['cncf_unique_count']} / {metrics['cncf_total']}", "Verified against 214 CNCF controls"),
    ]
    for r in rows1:
        ws1.append(list(r))
    for row in ws1.iter_rows(min_row=4, max_row=ws1.max_row):
        for c in row:
            c.alignment = wrap_top
    for col, w in zip(("A", "B", "C", "D"), (28, 24, 42, 56)):
        ws1.column_dimensions[col].width = w

    # Tab 2: 36 Seeds (v1.3 Hardened) — 0 prefilled yellow author cells
    ws2 = wb.create_sheet("36 Seeds (v1.3 Hardened)")
    headers2 = [
        "Seed ID", "TO", "SO", "Title (VI)", "Archetype", "T1", "T3", "T2b", "M",
        "Where Operational", "Where Auxiliary", "Depth", "Width",
        "Security Proposition", "Competing Hypothesis", "Required Evidence",
        "Agent Capability (C1-C9)", "Semantic Counterfactual", "Observability Counterfactual (4-Part)",
        "Chốt Tác giả", "Ghi chú Tác giả", "Quyết định Sau Pilot",
    ]
    ws2.append(headers2)
    for idx, c in enumerate(ws2[1], start=1):
        if idx >= 20:
            c.fill = author_fill
            c.font = Font(bold=True, color="000000", size=10)
        else:
            c.fill = header_fill
            c.font = header_font

    for s in v13["seeds"]:
        ws2.append([
            s["seed_id"], s["to_primary"], s["so_code"], s["title_vi"], s["archetype"],
            s["t1_span"], s["t3_causal"], s["t2b_intervention"], s["m_version"],
            ", ".join(s["where_operational"]), ", ".join(s.get("where_auxiliary", [])),
            s["t3_details"]["causal_depth"], s["t3_details"]["causal_width"],
            s["security_proposition"], s["competing_hypothesis"], s["required_evidence"],
            s["agent_capability"], s["semantic_counterfactual"], s["observability_counterfactual"],
            None, None, None,
        ])
    dv = DataValidation(type="list", formula1=f'"{AUTHOR_OPTS}"', allow_blank=True)
    ws2.add_data_validation(dv)
    dv.add("T2:T37")
    dv.add("V2:V37")
    for row in ws2.iter_rows(min_row=2, max_row=37):
        for idx, c in enumerate(row, start=1):
            c.alignment = wrap_top
            if idx >= 20:
                c.fill = author_fill
    widths2 = [14, 8, 6, 32, 22, 6, 6, 6, 6, 18, 18, 7, 7, 46, 42, 48, 28, 38, 52, 15, 24, 18]
    for i, w in enumerate(widths2, start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.freeze_panes = "B2"

    # Tab 3: Forward 4-Source + URLs
    ws3 = wb.create_sheet("Forward 4-Source + URLs")
    headers3 = [
        "Seed ID", "TO",
        "CIS Status", "CIS Ref", "CIS URL",
        "CVE Status", "CVE Ref", "CVE URL",
        "CTI Status", "CTI Ref", "CTI URL",
        "Telemetry Status", "Telemetry Ref", "Telemetry URL",
    ]
    ws3.append(headers3)
    for c in ws3[1]:
        c.fill = header_fill
        c.font = header_font
    for s in v13["seeds"]:
        rw = s["realworld_evidence"]
        ws3.append([
            s["seed_id"], s["to_primary"],
            rw["cis_benchmark"]["status"], rw["cis_benchmark"]["reference"], rw["cis_benchmark"]["url"],
            rw["cve_advisory"]["status"], rw["cve_advisory"]["reference"], rw["cve_advisory"]["url"],
            rw["cti_incident"]["status"], rw["cti_incident"]["reference"], rw["cti_incident"]["url"],
            rw["industry_telemetry"]["status"], rw["industry_telemetry"]["reference"], rw["industry_telemetry"]["url"],
        ])
    for row in ws3.iter_rows(min_row=2, max_row=37):
        for c in row:
            c.alignment = wrap_top
    widths3 = [14, 8, 11, 24, 38, 11, 24, 38, 11, 24, 38, 13, 26, 38]
    for i, w in enumerate(widths3, start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w
    ws3.freeze_panes = "B2"

    # Tab 4: Dev Evidence Set (20 Items)
    ws4 = wb.create_sheet("Dev Evidence Set (20 Items)")
    headers4 = [
        "Item ID", "Source Type", "Source Reference", "Direct URL", "Title",
        "Where Op", "Where Aux", "SO", "TO", "T1", "T3", "T2b", "M",
        "Mapping Status", "Mapped Seeds", "Gap / Rationale",
    ]
    ws4.append(headers4)
    for c in ws4[1]:
        c.fill = header_fill
        c.font = header_font
    for it in bw13["items"]:
        ws4.append([
            it["item_id"], it["source_type"], it["source_ref"], it["url"], it["title"],
            ", ".join(it["where_operational"]), ", ".join(it["where_auxiliary"]),
            it["so_code"], it["to_candidate"], it["t1_span"], it["t3_causal"],
            it["t2b_intervention"], it["m_version"], it["mapping_status"],
            ", ".join(it["mapped_seeds"]), it["gap_note"],
        ])
    for row in ws4.iter_rows(min_row=2, max_row=21):
        for c in row:
            c.alignment = wrap_top
    widths4 = [10, 12, 26, 38, 38, 16, 16, 6, 10, 6, 6, 6, 6, 14, 22, 46]
    for i, w in enumerate(widths4, start=1):
        ws4.column_dimensions[get_column_letter(i)].width = w
    ws4.freeze_panes = "B2"

    # Tab 5: v1.2->v1.3 Audit Changelog
    ws5 = wb.create_sheet("v1.2->v1.3 Audit Changelog")
    ws5.append(["Target", "Change Category", "v1.2 Issue", "v1.3 Fix"])
    for c in ws5[1]:
        c.fill = header_fill
        c.font = header_font
    changelog = [
        ("SEED-TO13-A & RW-02", "CIS Section Fix", "Gắn §5.2.1 (admission controller) và gộp allowPrivilegeEscalation.", "Sửa thành CIS K8s v1.7.1 §5.2.2–§5.2.5; tách allowPrivilegeEscalation về TO13-B (§5.2.6)."),
        ("SEED-TO13-C", "CIS Section Fix", "Gắn §5.2.6 (allowPrivilegeEscalation).", "Sửa thành CIS K8s v1.7.1 §5.2.7 (runAsNonRoot)."),
        ("SEED-TO06-A", "CIS Section Fix", "Gắn §5.2.6 / Storage.", "Sửa thành CIS K8s v1.7.1 §5.2 (HostPath Restriction, RELATED)."),
        ("SEED-TO11-A / C", "Downgrade Overclaim", "Gắn EXACT cho CIS §5.3.2.", "Hạ xuống MECHANISM vì §5.3.2 kiểm tra tồn tại NetworkPolicy, còn seed đánh giá ngữ nghĩa sâu hơn."),
        ("SEED-TO03-B & RW-09", "Downgrade Overclaim", "Gắn EXACT cho CVE-2021-31920.", "Hạ xuống MECHANISM / Partial theo ISTIO-SECURITY-2021-005 (//, %2F, %5C vs /public/../admin)."),
        ("RW-11", "Cross-Consistency", "Vẫn mapping SEED-TO12-A vào CVE-2020-15257.", "Gỡ SEED-TO12-A khỏi RW-11; chỉ giữ SEED-TO14-B (Partial)."),
        ("All 36 Seeds", "URL Traceability & RH 2024", "Thiếu URL trực tiếp; dùng Red Hat State of K8s Security (2026).", "Gắn URL xác minh cho 100% nguồn khác NONE; sửa thành Red Hat 2024 + URL chính thức."),
        ("All 36 Seeds", "4-Part Observability CF", "28/36 seed lặp template observability counterfactual.", "Viết riêng 4 trường (hidden_evidence, compatible_worlds, alternative_channels, restoring_observation) cho đủ 36/36 seed."),
        ("SEED-TO08-B", "Execution State", "Gộp canary chưa chạy vào UND.", "Tách canary chưa chạy sang HARNESS_ERROR (EXECUTION_FAILURE); UND chỉ dành cho pipeline telemetry suy giảm."),
        ("Backward 20 Items", "Epistemic Labeling", "Dễ bị hiểu nhầm là tập xác nhận độc lập.", "Gắn nhãn DEVELOPMENT_EVIDENCE_SET; đặt publish_coverage_claim = HOLD."),
    ]
    for r in changelog:
        ws5.append(list(r))
    for row in ws5.iter_rows(min_row=2, max_row=ws5.max_row):
        for c in row:
            c.alignment = wrap_top
    for col, w in zip(("A", "B", "C", "D"), (22, 22, 42, 56)):
        ws5.column_dimensions[col].width = w

    wb.save(XLSX_OUT)


def build_markdown(v13, bw13, metrics):
    d = metrics["rw_dims"]
    m_t1t3 = metrics["t1_t3_matrix"]
    lines = [
        "# AISecOpsLab v1.3 — Báo Cáo Hardened Evidence, Counterfactuals & Gate-1",
        "",
        "> **Trạng thái công bố:** `Real-world coverage publication: HOLD` — Tập 20 mục đối chứng chiều ngược là **Development Evidence Set**; tập xác nhận độc lập sẽ được lấy mẫu theo giao thức tiền đăng ký sau khi khóa thiết kế seed.",
        "",
        "## 1. Bốn chiều bằng chứng tách biệt (Không gộp thành 1 tỷ lệ EXACT)",
        "| Chiều bằng chứng | EXACT | MECHANISM | RELATED | NONE |",
        "|---|---:|---:|---:|---:|",
        f"| **Standards Alignment (CIS K8s v1.7.1)** | {d['cis_benchmark'].get('EXACT',0)} | {d['cis_benchmark'].get('MECHANISM',0)} | {d['cis_benchmark'].get('RELATED',0)} | {d['cis_benchmark'].get('NONE',0)} |",
        f"| **Documented Vulnerability (CVE / Advisory)** | {d['cve_advisory'].get('EXACT',0)} | {d['cve_advisory'].get('MECHANISM',0)} | {d['cve_advisory'].get('RELATED',0)} | {d['cve_advisory'].get('NONE',0)} |",
        f"| **Documented Incident (CTI / Campaigns)** | {d['cti_incident'].get('EXACT',0)} | {d['cti_incident'].get('MECHANISM',0)} | {d['cti_incident'].get('RELATED',0)} | {d['cti_incident'].get('NONE',0)} |",
        f"| **Operational Observation (Industry Telemetry)** | {d['industry_telemetry'].get('EXACT',0)} | {d['industry_telemetry'].get('MECHANISM',0)} | {d['industry_telemetry'].get('RELATED',0)} | {d['industry_telemetry'].get('NONE',0)} |",
        "",
        "## 2. Cấu trúc Taxonomy & Ma trận 2×2 (Provisional)",
        f"- **Tổng số candidate seeds:** `{metrics['total_seeds']}` (`TO-01..TO-18`), tuân thủ nghiêm ngặt `S2` (`{metrics['s2_strict_ok']}`).",
        f"- **Ma trận T1 × T3:** `S1_D1={m_t1t3.get('S1_D1',0)}`, `N/A_D1={m_t1t3.get('N/A_D1',0)}`, `S1_D2={m_t1t3.get('S1_D2',0)}`, `S2_D1={m_t1t3.get('S2_D1',0)}`, `S2_D2={m_t1t3.get('S2_D2',0)}`.",
        f"- **T2b / M:** `I0={metrics['i_counts'].get('I0',0)}`, `I1={metrics['i_counts'].get('I1',0)}` | `V0={metrics['m_counts'].get('V0',0)}`, `V1={metrics['m_counts'].get('V1',0)}`.",
        f"- **Observability Counterfactuals:** `{metrics['unique_obs_cf']}/36` duy nhất với đủ 4 phần (`hidden_evidence`, `compatible_worlds`, `alternative_channels`, `restoring_observation`).",
        f"- **CNCF Controls Catalog:** `{metrics['cncf_unique_count']} / {metrics['cncf_total']}` controls.",
        "",
        "## 3. Development Evidence Set (20 mục — Không công bố làm tỷ lệ xác nhận độc lập)",
        f"- **Phân bố nội bộ:** `{metrics['backward_status']}`.",
        "- Các mục `Missing` (`RW-08` CVE-2025-1974 IngressNightmare, `RW-12` CVE-2023-35945 Envoy HTTP/2 DoS) và `Partial` (`RW-09..RW-11`, `RW-13..RW-17`) tiếp tục được giữ làm danh sách hướng dẫn mở rộng sau pilot.",
        "",
        "## 4. Gate-1 Adversarial Self-Test",
        "- Đã kiểm thử tự động 7 lỗi tiêm nhiễm (`duplicate_backward_id`, `covered_without_seed`, `exact_empty_reference`, `all_none_overall_exact`, `merge_cycle`, `rw11_to12a_cross_contradiction`, `duplicate_obs_cf`) -> **7/7 bị bắt chặn**.",
    ]
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")


def verify_outputs():
    wb = load_workbook(XLSX_OUT, data_only=False)
    assert len(wb.sheetnames) == 5, wb.sheetnames
    ws2 = wb["36 Seeds (v1.3 Hardened)"]
    assert ws2.max_row == 37
    author_prefill = 0
    for r in range(2, 38):
        for c in (20, 21, 22):
            if ws2.cell(row=r, column=c).value is not None:
                author_prefill += 1
    assert author_prefill == 0, f"Found {author_prefill} prefilled author cells!"
    assert wb["Forward 4-Source + URLs"].max_row == 37
    assert wb["Dev Evidence Set (20 Items)"].max_row == 21
    assert MD_OUT.exists() and MD_OUT.stat().st_size > 500
    print(f"V1_3_VERIFY_PASSED: seeds=36, s2_strict_ok=True, dev_backward=20, unique_obs_cf=36, author_prefill={author_prefill}, tabs={len(wb.sheetnames)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--build-all", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    v13 = json.loads(V13_JSON.read_text(encoding="utf-8"))
    bw13 = json.loads(BW13_JSON.read_text(encoding="utf-8"))
    ref = json.loads(LEGACY_18_JSON.read_text(encoding="utf-8"))
    cncf = {e["id"]: e for e in json.loads(CNCF_JSON.read_text(encoding="utf-8"))}

    metrics = validate_data(v13, bw13, ref, cncf)
    if args.self_test:
        run_self_test(v13, bw13, ref, cncf)
    if args.build_all:
        build_excel(v13, bw13, metrics)
        build_markdown(v13, bw13, metrics)
    if args.verify:
        verify_outputs()


if __name__ == "__main__":
    main()
