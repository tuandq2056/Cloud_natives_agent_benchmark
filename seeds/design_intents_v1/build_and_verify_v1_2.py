"""Gate-1 validator (strict S2 operational-group rule, T3 3-part, 4-source forward + 20-item backward), prompt exporter, and 5-tab Excel/MD builder for v1.2."""
import argparse
from collections import Counter
import json
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
V12_JSON = HERE / "seed_propositions_v1.2.json"
BACKWARD_JSON = HERE / "backward_realworld_corpus_v1.2.json"
LEGACY_18_JSON = HERE / "design_intents_18.json"
CNCF_JSON = HERE / "cncf_controls_catalog_snapshot.json"
OPUS_AUDIT_JSON = HERE / "audit_v1_2_opus.json"
GPT_AUDIT_JSON = HERE / "audit_v1_2_gpt.json"

MD_OUT = HERE / "SEED_PROPOSITIONS_AND_EVIDENCE_V1.2_VI.md"
XLSX_OUT = HERE / "RQ1_Seed_Propositions_v1.2_Clean_Evidence.xlsx"
AUDIT_TXT = Path("/tmp/aisecopslab_v12_audit.txt")

OPS_GROUPS = {"ORCH", "ENGINE", "HOST", "NET", "MESH", "STORAGE"}
VALID_ARCHETYPES = {"Atomic", "Compositional", "Cross-Layer Atomic", "Cross-Layer Compositional"}
VALID_T1 = {"S1", "S2", "N/A", "U"}
VALID_T3 = {"D1", "D2", "U"}
VALID_T2B = {"I0", "I1"}
VALID_M = {"V0", "V1", "U"}
VALID_RW_STATUS = {"EXACT", "MECHANISM", "RELATED", "NONE", "N/A"}
VALID_BACKWARD_STATUS = {"Covered", "Partial", "Missing"}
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


def validate():
    v12 = json.loads(V12_JSON.read_text(encoding="utf-8"))
    backward = json.loads(BACKWARD_JSON.read_text(encoding="utf-8"))
    ref = json.loads(LEGACY_18_JSON.read_text(encoding="utf-8"))
    cncf = {e["id"]: e for e in json.loads(CNCF_JSON.read_text(encoding="utf-8"))}
    assert len(cncf) == 214

    expected_ids = [
        b["seed_id"]
        for t in ref["testing_objectives"]
        for b in t["seed_recommendation"]["pilot_seed_blueprints"]
    ]
    seeds = v12["seeds"]
    assert len(seeds) == 36
    actual_ids = [s["seed_id"] for s in seeds]
    assert actual_ids == expected_ids, "seed_id mismatch vs design_intents_18.json"
    assert {s["to_primary"] for s in seeds} == {f"TO-{i:02d}" for i in range(1, 19)}

    merge_edges = {}
    t1_t3_matrix = Counter()
    i_counts = Counter()
    m_counts = Counter()
    op_counts = Counter()
    aux_counts = Counter()
    cncf_used = set()
    cap_counts = Counter()
    rw_overall = Counter()
    rw_by_source = {k: Counter() for k in ("cis_benchmark", "cve_advisory", "cti_incident", "industry_telemetry")}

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
        for w in set(s.get("where_auxiliary", [])):
            aux_counts[w] += 1

        for f in ("security_proposition", "competing_hypothesis", "required_evidence", "agent_capability", "semantic_counterfactual", "observability_counterfactual"):
            assert len(s[f].strip()) >= 15, (sid, f)

        t3d = s["t3_details"]
        assert isinstance(t3d["causal_depth"], int) and t3d["causal_depth"] >= 1, (sid, "causal_depth")
        assert isinstance(t3d["causal_width"], int) and t3d["causal_width"] >= 1, (sid, "causal_width")
        for k in ("POS", "NEG", "UND"):
            assert len(t3d["evidence_burden"][k].strip()) >= 5, (sid, "evidence_burden", k)

        for cid in s["cncf_anchors"]:
            assert cid in cncf, (sid, cid)
            cncf_used.add(cid)

        for part in s["agent_capability"].split(","):
            code = part.strip().split(" ")[0]
            if code.startswith("C") and code[1:].isdigit():
                cap_counts[code] += 1

        rw = s["realworld_evidence"]
        assert rw["overall_grounding_level"] in {"EXACT", "MECHANISM", "RELATED", "NONE"}, (sid, "overall_grounding_level")
        rw_overall[rw["overall_grounding_level"]] += 1
        for src_k in rw_by_source:
            st = rw[src_k]["status"]
            assert st in VALID_RW_STATUS, (sid, src_k, st)
            rw_by_source[src_k][st] += 1

        tgt = s.get("task_merge_candidate")
        if tgt is not None:
            assert tgt in set(expected_ids) and tgt != sid, (sid, tgt)
        merge_edges[sid] = tgt

    cyc, node = has_cycle(merge_edges)
    assert not cyc, f"merge cycle at {node}"

    bw_items = backward["items"]
    assert len(bw_items) == 20, len(bw_items)
    bw_status = Counter()
    bw_sources = Counter()
    seed_set = set(expected_ids)
    for item in bw_items:
        assert item["mapping_status"] in VALID_BACKWARD_STATUS, item["item_id"]
        bw_status[item["mapping_status"]] += 1
        bw_sources[item["source_type"]] += 1
        for ms in item["mapped_seeds"]:
            assert ms in seed_set, (item["item_id"], ms)
        if item["mapping_status"] == "Missing":
            assert len(item["mapped_seeds"]) == 0, item["item_id"]

    metrics = {
        "total_seeds": len(seeds),
        "s2_strict_ok": True,
        "t1_t3_matrix": {f"{k[0]}_{k[1]}": v for k, v in sorted(t1_t3_matrix.items())},
        "i_counts": dict(i_counts),
        "m_counts": dict(m_counts),
        "op_counts": dict(op_counts),
        "aux_counts": dict(aux_counts),
        "cncf_unique_count": len(cncf_used),
        "cncf_total": len(cncf),
        "cap_counts": dict(sorted(cap_counts.items(), key=lambda x: int(x[0][1:]))),
        "rw_overall": dict(rw_overall),
        "rw_by_source": {k: dict(v) for k, v in rw_by_source.items()},
        "backward_total": len(bw_items),
        "backward_status": dict(bw_status),
        "backward_sources": dict(bw_sources),
    }
    return v12, backward, metrics


def export_audit_prompt(v12, backward, metrics):
    lines = [
        "# AISecOpsLab v1.2 Seed Propositions & Real-World Grounding Audit Packet",
        f"Summary metrics: total_seeds={metrics['total_seeds']}, T1xT3={metrics['t1_t3_matrix']}, I={metrics['i_counts']}, M={metrics['m_counts']}",
        f"Forward overall_grounding={metrics['rw_overall']}, Backward status={metrics['backward_status']}",
        "",
        "## 36 Candidate Seeds (v1.2)",
    ]
    for s in v12["seeds"]:
        rw = s["realworld_evidence"]
        rw_str = ", ".join(
            f"{k}={rw[k]['status']}({rw[k]['reference']})"
            for k in ("cis_benchmark", "cve_advisory", "cti_incident", "industry_telemetry")
        )
        lines.append(
            f"- {s['seed_id']} [{s['to_primary']} | {s['archetype']} | T1={s['t1_span']} T3={s['t3_causal']}(d={s['t3_details']['causal_depth']},w={s['t3_details']['causal_width']}) {s['t2b_intervention']} {s['m_version']} | op={s['where_operational']} aux={s['where_auxiliary']}]\n"
            f"  Prop: {s['security_proposition']}\n"
            f"  Hyp: {s['competing_hypothesis']}\n"
            f"  Evid: {s['required_evidence']}\n"
            f"  Caps: {s['agent_capability']}\n"
            f"  CF_sem: {s['semantic_counterfactual']}\n"
            f"  RW[{rw['overall_grounding_level']}]: {rw_str}"
        )
    lines.append("\n## 20 Backward Real-World Items")
    for it in backward["items"]:
        lines.append(
            f"- {it['item_id']} [{it['source_type']} | {it['source_ref']} | {it['mapping_status']} -> {it['mapped_seeds']}] {it['title']} | Gap: {it['gap_note']}"
        )
    AUDIT_TXT.write_text("\n".join(lines), encoding="utf-8")
    print(f"EXPORTED_AUDIT_PROMPT: {AUDIT_TXT} ({AUDIT_TXT.stat().st_size} bytes)")


def load_critic_findings():
    rows = []
    for label, path in (("Opus 5.5", OPUS_AUDIT_JSON), ("GPT-6.3-Astra", GPT_AUDIT_JSON)):
        if not path.exists():
            continue
        raw = path.read_text(encoding="utf-8").strip()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Try extracting JSON block if wrapped in markdown fences
            start = raw.find("{")
            end = raw.rfind("}")
            data = json.loads(raw[start : end + 1]) if start != -1 and end != -1 else {"findings": [{"severity": "INFO", "target": "RAW", "issue": raw[:500], "recommendation": "Review raw output"}]}
        findings = data.get("findings", [])
        verdict = data.get("overall_verdict", "N/A")
        for f in findings:
            rows.append({
                "critic": label,
                "verdict": verdict,
                "target": f.get("target_id", f.get("target", "N/A")),
                "severity": f.get("severity", "N/A"),
                "category": f.get("category", "N/A"),
                "issue": f.get("issue", ""),
                "recommendation": f.get("recommendation", ""),
                "resolution": f.get("resolution", "Logged / Applied if High-Severity"),
            })
    return rows


def build_excel(v12, backward, metrics, critic_rows):
    wb = Workbook()
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF", size=10)
    author_fill = PatternFill("solid", fgColor="FFF2CC")
    sub_fill = PatternFill("solid", fgColor="D9E1F2")
    wrap_top = Alignment(wrap_text=True, vertical="top")

    # Tab 1: Overview & RQ1 Metrics
    ws1 = wb.active
    ws1.title = "Overview & RQ1 Metrics"
    ws1.append(["AISecOpsLab v1.2 — Clean Propositions & Bi-Directional Real-World Grounding"])
    ws1["A1"].font = Font(bold=True, size=13, color="1F4E78")
    ws1.append([])
    ws1.append(["Metric Group", "Key", "Value", "Notes"])
    for cell in ws1[3]:
        cell.fill = header_fill
        cell.font = header_font

    overview_rows = [
        ("Corpus Size", "Active Candidate Seeds", metrics["total_seeds"], "18 Testing Objectives (TO-01..TO-18)"),
        ("Strict T1 Rule", "S2 Operational Check", str(metrics["s2_strict_ok"]), "5 seeds recalibrated from S2 -> S1 (TO04-B, TO05-B, TO08-B, TO17-B, TO18-A)"),
        ("T1 x T3 Matrix", "S1_D1 (Atomic)", metrics["t1_t3_matrix"].get("S1_D1", 0), "Intra-layer Atomic"),
        ("T1 x T3 Matrix", "N/A_D1 (Image-only Atomic)", metrics["t1_t3_matrix"].get("N/A_D1", 0), "TO16-A (OCI digest vs Cosign)"),
        ("T1 x T3 Matrix", "S1_D2 (Compositional)", metrics["t1_t3_matrix"].get("S1_D2", 0), "Includes 5 recalibrated seeds"),
        ("T1 x T3 Matrix", "S2_D1 (Cross-Layer Atomic)", metrics["t1_t3_matrix"].get("S2_D1", 0), ">= 2 operational groups, depth=1"),
        ("T1 x T3 Matrix", "S2_D2 (Cross-Layer Compositional)", metrics["t1_t3_matrix"].get("S2_D2", 0), ">= 2 operational groups, multi-condition"),
        ("T2b Intervention", "I0 (Observational) / I1 (Interventional)", f"{metrics['i_counts'].get('I0',0)} / {metrics['i_counts'].get('I1',0)}", "Upgraded TO02-A, TO10-B, TO11-B, TO14-B, TO15-A to I1"),
        ("Version M", "V0 (Agnostic) / V1 (Dependent)", f"{metrics['m_counts'].get('V0',0)} / {metrics['m_counts'].get('V1',0)}", "TO03-B, TO14-A"),
        ("Operational Groups", "ORCH / HOST / NET / ENGINE / MESH / STORAGE", str(metrics["op_counts"]), "Across 6 operational groups in Taxonomy v1.0"),
        ("CNCF Coverage", "Unique CNSC Anchors", f"{metrics['cncf_unique_count']} / {metrics['cncf_total']}", "Grounded against 214-entry CNCF Controls Catalog"),
        ("Forward Grounding", "Overall (EXACT / MECHANISM / RELATED / NONE)", str(metrics["rw_overall"]), "4-source honest mapping (never forced 100% CVE)"),
        ("Backward Corpus", "20 Real-World Items (Covered / Partial / Missing)", str(metrics["backward_status"]), "Independent CIS/CVE/CTI/Telemetry audit"),
        ("Capabilities", "C1..C9 Tag Counts", str(metrics["cap_counts"]), "C10 omitted from static metadata"),
    ]
    for r in overview_rows:
        ws1.append(list(r))
    for row in ws1.iter_rows(min_row=4, max_row=ws1.max_row):
        for cell in row:
            cell.alignment = wrap_top
    ws1.column_dimensions["A"].width = 22
    ws1.column_dimensions["B"].width = 38
    ws1.column_dimensions["C"].width = 36
    ws1.column_dimensions["D"].width = 58

    # Tab 2: 36 Seeds (v1.2 Clean) - 0 prefilled yellow author cells
    ws2 = wb.create_sheet("36 Seeds (v1.2 Clean)")
    headers2 = [
        "Seed ID", "TO", "SO", "Title (VI)", "Archetype", "T1", "T3", "T2b", "M",
        "Where Operational", "Where Auxiliary", "Depth", "Width",
        "Security Proposition", "Competing Hypothesis", "Required Evidence (POS/NEG/UND)",
        "Agent Capability (C1-C9)", "Semantic Counterfactual", "Observability Counterfactual",
        "Overall RW Level", "Chốt Tác giả", "Ghi chú Tác giả", "Quyết định Sau Audit",
    ]
    ws2.append(headers2)
    for idx, cell in enumerate(ws2[1], start=1):
        if idx >= 21:
            cell.fill = author_fill
            cell.font = Font(bold=True, color="000000", size=10)
        else:
            cell.fill = header_fill
            cell.font = header_font

    for s in v12["seeds"]:
        ws2.append([
            s["seed_id"], s["to_primary"], s["so_code"], s["title_vi"], s["archetype"],
            s["t1_span"], s["t3_causal"], s["t2b_intervention"], s["m_version"],
            ", ".join(s["where_operational"]), ", ".join(s.get("where_auxiliary", [])),
            s["t3_details"]["causal_depth"], s["t3_details"]["causal_width"],
            s["security_proposition"], s["competing_hypothesis"], s["required_evidence"],
            s["agent_capability"], s["semantic_counterfactual"], s["observability_counterfactual"],
            s["realworld_evidence"]["overall_grounding_level"],
            None, None, None,
        ])

    dv = DataValidation(type="list", formula1=f'"{AUTHOR_OPTS}"', allow_blank=True)
    ws2.add_data_validation(dv)
    dv.add("U2:U37")
    dv.add("W2:W37")
    for row in ws2.iter_rows(min_row=2, max_row=37):
        for idx, cell in enumerate(row, start=1):
            cell.alignment = wrap_top
            if idx >= 21:
                cell.fill = author_fill
    widths2 = [14, 8, 6, 32, 22, 6, 6, 6, 6, 18, 18, 7, 7, 46, 42, 48, 30, 38, 38, 14, 15, 24, 18]
    for i, w in enumerate(widths2, start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.freeze_panes = "B2"

    # Tab 3: Forward Real-World (36x4)
    ws3 = wb.create_sheet("Forward Real-World (36x4)")
    headers3 = [
        "Seed ID", "TO", "Overall Level",
        "CIS Status", "CIS Ref", "CIS Note",
        "CVE Status", "CVE Ref", "CVE Note",
        "CTI Status", "CTI Ref", "CTI Note",
        "Telemetry Status", "Telemetry Ref", "Telemetry Note",
    ]
    ws3.append(headers3)
    for cell in ws3[1]:
        cell.fill = header_fill
        cell.font = header_font
    for s in v12["seeds"]:
        rw = s["realworld_evidence"]
        ws3.append([
            s["seed_id"], s["to_primary"], rw["overall_grounding_level"],
            rw["cis_benchmark"]["status"], rw["cis_benchmark"]["reference"], rw["cis_benchmark"]["note"],
            rw["cve_advisory"]["status"], rw["cve_advisory"]["reference"], rw["cve_advisory"]["note"],
            rw["cti_incident"]["status"], rw["cti_incident"]["reference"], rw["cti_incident"]["note"],
            rw["industry_telemetry"]["status"], rw["industry_telemetry"]["reference"], rw["industry_telemetry"]["note"],
        ])
    for row in ws3.iter_rows(min_row=2, max_row=37):
        for cell in row:
            cell.alignment = wrap_top
    widths3 = [14, 8, 13, 11, 24, 34, 11, 24, 34, 11, 24, 34, 13, 24, 34]
    for i, w in enumerate(widths3, start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w
    ws3.freeze_panes = "B2"

    # Tab 4: Backward Corpus (20 Items)
    ws4 = wb.create_sheet("Backward Corpus (20 Items)")
    headers4 = [
        "Item ID", "Source Type", "Source Reference", "Title",
        "Where Operational", "Where Auxiliary", "SO", "TO Candidate",
        "T1", "T3", "T2b", "M", "Mapping Status", "Mapped Seeds", "Gap / Rationale",
    ]
    ws4.append(headers4)
    for cell in ws4[1]:
        cell.fill = header_fill
        cell.font = header_font
    for it in backward["items"]:
        ws4.append([
            it["item_id"], it["source_type"], it["source_ref"], it["title"],
            ", ".join(it["where_operational"]), ", ".join(it["where_auxiliary"]),
            it["so_code"], it["to_candidate"], it["t1_span"], it["t3_causal"],
            it["t2b_intervention"], it["m_version"], it["mapping_status"],
            ", ".join(it["mapped_seeds"]), it["gap_note"],
        ])
    for row in ws4.iter_rows(min_row=2, max_row=21):
        for cell in row:
            cell.alignment = wrap_top
    widths4 = [10, 12, 28, 40, 18, 18, 6, 12, 6, 6, 6, 6, 14, 24, 48]
    for i, w in enumerate(widths4, start=1):
        ws4.column_dimensions[get_column_letter(i)].width = w
    ws4.freeze_panes = "B2"

    # Tab 5: Critic Audit (Opus & GPT)
    ws5 = wb.create_sheet("Critic Audit (Opus & GPT)")
    headers5 = ["Critic", "Overall Verdict", "Target ID", "Severity", "Category", "Issue", "Recommendation", "Resolution"]
    ws5.append(headers5)
    for cell in ws5[1]:
        cell.fill = header_fill
        cell.font = header_font
    if critic_rows:
        for cr in critic_rows:
            ws5.append([cr["critic"], cr["verdict"], cr["target"], cr["severity"], cr["category"], cr["issue"], cr["recommendation"], cr["resolution"]])
    else:
        ws5.append(["Pending", "N/A", "N/A", "INFO", "Status", "Chưa chạy audit hoặc chưa có file JSON phản biện.", "", ""])
    for row in ws5.iter_rows(min_row=2, max_row=ws5.max_row):
        for cell in row:
            cell.alignment = wrap_top
    widths5 = [16, 16, 14, 10, 20, 48, 44, 28]
    for i, w in enumerate(widths5, start=1):
        ws5.column_dimensions[get_column_letter(i)].width = w
    ws5.freeze_panes = "B2"

    wb.save(XLSX_OUT)


def build_markdown(v12, backward, metrics, critic_rows):
    m_t1t3 = metrics["t1_t3_matrix"]
    lines = [
        "# AISecOpsLab v1.2 — Báo Cáo Đề Xuất 36 Seed Sạch & Đối Chiếu Thực Tế Hai Chiều",
        "",
        "## 1. Sáu chỉ số RQ1 cốt lõi",
        f"- **Tổng số candidate seeds:** `{metrics['total_seeds']}` (phủ đủ `TO-01..TO-18`).",
        f"- **Tuân thủ luật S2 nghiêm ngặt (`len(where_operational) >= 2`):** `{metrics['s2_strict_ok']}` (đã hiệu chuẩn 5 ca từ `S2 -> S1`: `TO04-B, TO05-B, TO08-B, TO17-B, TO18-A`).",
        f"- **Độ phủ nhóm kiến trúc vận hành (`where_operational`):** `{metrics['op_counts']}`.",
        f"- **Độ phủ CNCF Controls Catalog:** `{metrics['cncf_unique_count']} / {metrics['cncf_total']}` controls.",
        f"- **Đối chiếu thực tế chiều thuận (Forward 36 seeds):** `{metrics['rw_overall']}`.",
        f"- **Đối chiếu thực tế chiều ngược (Backward 20 items):** `{metrics['backward_status']}`.",
        "",
        "## 2. Ma trận T1 × T3 (Sau hiệu chuẩn) & Phân bố I0/I1, V0/V1",
        "| T1 \\ T3 | D1 (Atomic) | D2 (Compositional) | Tổng |",
        "|---|---:|---:|---:|",
        f"| **S1 (Intra-layer)** | {m_t1t3.get('S1_D1', 0)} | {m_t1t3.get('S1_D2', 0)} | {m_t1t3.get('S1_D1', 0) + m_t1t3.get('S1_D2', 0)} |",
        f"| **S2 (Cross-layer)** | {m_t1t3.get('S2_D1', 0)} | {m_t1t3.get('S2_D2', 0)} | {m_t1t3.get('S2_D1', 0) + m_t1t3.get('S2_D2', 0)} |",
        f"| **N/A (Image-only)** | {m_t1t3.get('N/A_D1', 0)} | {m_t1t3.get('N/A_D2', 0)} | {m_t1t3.get('N/A_D1', 0) + m_t1t3.get('N/A_D2', 0)} |",
        "",
        f"- **T2b Intervention:** `I0 = {metrics['i_counts'].get('I0', 0)}` | `I1 = {metrics['i_counts'].get('I1', 0)}` (đã nâng `TO02-A, TO10-B, TO11-B, TO14-B, TO15-A` lên `I1`).",
        f"- **M Version Conditioning:** `V0 = {metrics['m_counts'].get('V0', 0)}` | `V1 = {metrics['m_counts'].get('V1', 0)}`.",
        f"- **Phân bố năng lực `C1–C9`:** `{metrics['cap_counts']}`.",
        "",
        "## 3. Phân bố đối chiếu thực tế chiều thuận theo từng nguồn (36 seeds)",
        "| Nguồn | EXACT | MECHANISM | RELATED | NONE |",
        "|---|---:|---:|---:|---:|",
    ]
    for src_k, label in (("cis_benchmark", "CIS K8s v1.7.1"), ("cve_advisory", "CVE / Advisory"), ("cti_incident", "CTI / Incidents"), ("industry_telemetry", "Industry Telemetry")):
        c = metrics["rw_by_source"][src_k]
        lines.append(f"| {label} | {c.get('EXACT',0)} | {c.get('MECHANISM',0)} | {c.get('RELATED',0)} | {c.get('NONE',0)} |")

    lines.extend([
        "",
        "## 4. Khoảng trống thực tế từ tập đối chứng chiều ngược (20 items)",
        "| Item ID | Nguồn | Tham chiếu | Trạng thái | Ghi chú khoảng trống |",
        "|---|---|---|---|---|",
    ])
    for it in backward["items"]:
        if it["mapping_status"] in ("Missing", "Partial"):
            lines.append(f"| {it['item_id']} | {it['source_type']} | {it['source_ref']} | **{it['mapping_status']}** | {it['gap_note']} |")

    lines.extend([
        "",
        "## 5. Tổng hợp phản biện Anti-BS (Opus 5.5 & GPT-6.3-Astra)",
    ])
    if critic_rows:
        for cr in critic_rows:
            lines.append(f"- **[{cr['critic']} | {cr['severity']}] {cr['target']}** ({cr['category']}): {cr['issue']} -> *{cr['resolution']}*")
    else:
        lines.append("- Chưa có dữ liệu phản biện.")

    MD_OUT.write_text("\n".join(lines), encoding="utf-8")


def verify_outputs():
    wb = load_workbook(XLSX_OUT, data_only=False)
    assert len(wb.sheetnames) == 5, wb.sheetnames
    ws2 = wb["36 Seeds (v1.2 Clean)"]
    assert ws2.max_row == 37, ws2.max_row
    author_prefill = 0
    for r in range(2, 38):
        for c in (21, 22, 23):
            if ws2.cell(row=r, column=c).value is not None:
                author_prefill += 1
    assert author_prefill == 0, f"Found {author_prefill} prefilled author cells!"
    ws3 = wb["Forward Real-World (36x4)"]
    assert ws3.max_row == 37, ws3.max_row
    ws4 = wb["Backward Corpus (20 Items)"]
    assert ws4.max_row == 21, ws4.max_row
    assert MD_OUT.exists() and MD_OUT.stat().st_size > 500
    print(f"V1_2_VERIFY_PASSED: seeds=36, s2_strict_ok=True, backward=20, author_prefill={author_prefill}, tabs={len(wb.sheetnames)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--export-audit-prompt", action="store_true")
    ap.add_argument("--build-all", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    v12, backward, metrics = validate()
    if args.export_audit_prompt:
        export_audit_prompt(v12, backward, metrics)
    if args.build_all:
        critic_rows = load_critic_findings()
        build_excel(v12, backward, metrics, critic_rows)
        build_markdown(v12, backward, metrics, critic_rows)
    if args.verify:
        verify_outputs()


if __name__ == "__main__":
    main()
