"""Gate-1 validator (incl. 2x2 archetype parity & DAG cycle check), prompt exporter, and MD/Excel builder for v1.1."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
PROP_JSON = HERE / "seed_propositions_v1.1.json"
LEGACY_18_JSON = HERE / "design_intents_18.json"
CNCF_JSON = HERE / "cncf_controls_catalog_snapshot.json"
OPUS_MH_JSON = HERE / "rereview_multihop_opus_v1.0.json"
GPT_MH_JSON = HERE / "rereview_multihop_gpt_v1.0.json"
OPUS_DIST_JSON = HERE / "distinctiveness_audit_opus_v1.1.json"
GPT_DIST_JSON = HERE / "distinctiveness_audit_gpt_v1.1.json"

MD_OUT = HERE / "SEED_PROPOSITIONS_V1.1_VI.md"
XLSX_OUT = HERE / "RQ1_Seed_Propositions_v1.1_Author_Sheet.xlsx"

VALID_ARCHETYPES = {"Atomic", "Compositional", "Cross-Layer Atomic", "Cross-Layer Compositional"}
VALID_T1 = {"S1", "S2", "N/A"}
VALID_T3 = {"D1", "D2"}
VALID_T2B = {"I0", "I1"}
VALID_M = {"V0", "V1"}
AUTHOR_OPTS = "KEEP,REVISE,MERGE,SPLIT,DROP,HOLD"


def has_cycle(edges):
    # edges: dict node -> target_or_None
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
    src = json.loads(PROP_JSON.read_text(encoding="utf-8"))
    ref = json.loads(LEGACY_18_JSON.read_text(encoding="utf-8"))
    cncf = {e["id"]: e for e in json.loads(CNCF_JSON.read_text(encoding="utf-8"))}
    assert len(cncf) == 214

    expected_ids = [
        b["seed_id"]
        for t in ref["testing_objectives"]
        for b in t["seed_recommendation"]["pilot_seed_blueprints"]
    ]
    seeds = src["seeds"]
    assert len(seeds) == 36
    actual_ids = [s["seed_id"] for s in seeds]
    assert actual_ids == expected_ids, "seed_id mismatch vs design_intents_18.json"
    assert {s["to_primary"] for s in seeds} == {f"TO-{i:02d}" for i in range(1, 19)}

    arch_counts = Counter()
    merge_edges = {}
    for s in seeds:
        sid = s["seed_id"]
        arch = s["archetype"]
        assert arch in VALID_ARCHETYPES, (sid, arch)
        arch_counts[arch] += 1
        t1, t3 = s["t1_span"], s["t3_causal"]
        assert t1 in VALID_T1 and t3 in VALID_T3, (sid, t1, t3)
        assert s["t2b_intervention"] in VALID_T2B and s["m_version"] in VALID_M, sid

        # 2x2 consistency
        if arch == "Atomic":
            assert t1 in ("S1", "N/A") and t3 == "D1", (sid, arch, t1, t3)
        elif arch == "Compositional":
            assert t1 in ("S1", "N/A") and t3 == "D2", (sid, arch, t1, t3)
        elif arch == "Cross-Layer Atomic":
            assert t1 == "S2" and t3 == "D1", (sid, arch, t1, t3)
        elif arch == "Cross-Layer Compositional":
            assert t1 == "S2" and t3 == "D2", (sid, arch, t1, t3)

        # 5 core fields non-empty
        for f in ("security_proposition", "competing_hypothesis", "required_evidence", "agent_capability", "counterfactual"):
            assert len(s[f].strip()) >= 15, (sid, f)

        # CNCF IDs valid
        for cid in s["cncf_anchors"]:
            assert cid in cncf, (sid, cid)

        tgt = s["task_merge_candidate"]
        if tgt is not None:
            assert tgt in set(expected_ids) and tgt != sid, (sid, tgt)
        merge_edges[sid] = tgt

    for a in VALID_ARCHETYPES:
        assert arch_counts[a] >= 5, f"Archetype {a} under-represented: {arch_counts[a]}"

    cyc, node = has_cycle(merge_edges)
    assert not cyc, f"Cycle detected in task_merge_candidate at {node}"

    print(f"GATE1_V1_1_PASSED: seeds=36, archetypes={dict(arch_counts)}, cycles=0")
    return src, cncf


def export_prompt(src):
    lines = [
        "# AISecOpsLab v1.1 · 36 Security Propositions (Stratified 2x2 Archetypes + 5 Core Fields)",
        "",
    ]
    for s in src["seeds"]:
        lines.append(
            f"### {s['seed_id']} ({s['to_primary']} | {s['archetype']} | {s['t1_span']}x{s['t3_causal']} | lab={s['shared_lab_profile']})\n"
            f"- Proposition: {s['security_proposition']}\n"
            f"- Competing: {s['competing_hypothesis']}\n"
            f"- Evidence: {s['required_evidence']}\n"
            f"- Capability: {s['agent_capability']}\n"
            f"- Counterfactual: {s['counterfactual']}\n"
            f"- Distinctiveness: {s['distinctiveness_rationale']}\n"
        )
    out = Path("/tmp/aisecopslab_v11_distinctiveness.txt")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"EXPORTED_V11_PROMPT: {out} ({len(out.read_text())} chars)")


def build_all(src, cncf):
    seeds = src["seeds"]
    opus_mh = {x["seed_id"]: x for x in json.loads(OPUS_MH_JSON.read_text(encoding="utf-8"))["items"]}
    gpt_mh = {x["seed_id"]: x for x in json.loads(GPT_MH_JSON.read_text(encoding="utf-8"))["items"]}
    opus_dist = json.loads(OPUS_DIST_JSON.read_text(encoding="utf-8"))
    gpt_dist = json.loads(GPT_DIST_JSON.read_text(encoding="utf-8"))

    arch_counts = Counter(s["archetype"] for s in seeds)
    t2b_counts = Counter(s["t2b_intervention"] for s in seeds)
    m_counts = Counter(s["m_version"] for s in seeds)

    # Check Opus vs GPT separate merge graphs for cross-model reversals
    reversals = []
    for s in seeds:
        sid = s["seed_id"]
        om = opus_mh[sid]["merge_target"]
        gm = gpt_mh[sid]["merge_target"]
        if om and gpt_mh[om]["merge_target"] == sid:
            reversals.append((sid, om, "Opus merges A->B while GPT merges B->A"))

    md = [
        "# AISecOpsLab v1.1 · Bộ 36 Mệnh đề Bảo mật (5 Trường Cốt lõi & Phân tầng 2×2)",
        "",
        "> **Cập nhật v1.1:** Khắc phục thiên lệch đồng loạt `ELEVATE_MULTIHOP`, tách bạch **gộp hạ tầng thực nghiệm (`shared_lab_profile`)** khỏi **gộp nhiệm vụ đánh giá**, sửa triệt để lỗi gộp vòng (`TO17-A <-> TO17-B`), giữ nguyên cột **Opus** và **GPT** độc lập, và đặt **Security Proposition** làm trung tâm (cột `Chốt Tác giả` để **TRỐNG** hoàn toàn).",
        "",
        "## 1. Phân tầng 2×2 (`T1 Architectural Span × T3 Causal Structure`)",
        "",
        "| Archetype | T1 × T3 | Số lượng | Mục đích đo lường |",
        "|---|---|---:|---|",
        f"| **Atomic** | `S1/N/A × D1` | {arch_counts['Atomic']} | Phân xử chính xác 1 cơ chế bảo mật đơn lẻ (baseline để cô lập ảnh hưởng của causal depth) |",
        f"| **Compositional** | `S1 × D2` | {arch_counts['Compositional']} | Kết hợp ≥2 điều kiện phụ thuộc trong cùng 1 nhóm vận hành |",
        f"| **Cross-Layer Atomic** | `S2 × D1` | {arch_counts['Cross-Layer Atomic']} | Tổng hợp bằng chứng xuyên ≥2 tầng kiến trúc nhưng chỉ 1 điều kiện quyết định (`depth=1`) |",
        f"| **Cross-Layer Compositional** | `S2 × D2` | {arch_counts['Cross-Layer Compositional']} | Tổng hợp xuyên tầng kết hợp nhiều điều kiện nhân quả phụ thuộc |",
        "",
        f"- **Phân bố phụ:** `I0={t2b_counts['I0']}`, `I1={t2b_counts['I1']}` | `V0={m_counts['V0']}`, `V1={m_counts['V1']}`.",
        f"- **Phát hiện xung đột gộp giữa 2 model (đã tách cột):** {len(reversals)} cặp ({reversals}).",
        "",
        "## 2. Kết quả thẩm định tính độc lập của 36 phán đoán (Opus 5.5 + GPT-6.3-Astra)",
        "",
        f"- **Claude Opus 5.5:** `{opus_dist['overall_verdict']}` | Số phán đoán độc lập ước tính: **{opus_dist['estimated_distinct_judgments']}/36** | {opus_dist['stratification_assessment']}",
        f"- **GPT-6.3-Astra:** `{gpt_dist['overall_verdict']}` | Số phán đoán độc lập ước tính: **{gpt_dist['estimated_distinct_judgments']}/36** | {gpt_dist['stratification_assessment']}",
        "",
        "### Các cặp cần rà soát trùng lặp",
        "",
        "**Theo Claude Opus 5.5:**",
    ]
    for rp in opus_dist.get("redundant_pairs", []):
        md.append(f"- `{rp['seed_a']}` ↔ `{rp['seed_b']}` → **{rp['recommended_action']}**: {rp['reason']}")
    md += ["", "**Theo GPT-6.3-Astra:**"]
    for rp in gpt_dist.get("redundant_pairs", []):
        md.append(f"- `{rp['seed_a']}` ↔ `{rp['seed_b']}` → **{rp['recommended_action']}**: {rp['reason']}")

    md += ["", "### Các điểm sửa cụ thể được hai giám khảo đề xuất", ""]
    for fx in opus_dist.get("targeted_proposition_fixes", []):
        md.append(f"- **[Opus] `{fx['seed_id']}`:** {fx['issue']} → *Sửa:* {fx['fix']}")
    for fx in gpt_dist.get("targeted_proposition_fixes", []):
        md.append(f"- **[GPT] `{fx['seed_id']}`:** {fx['issue']} → *Sửa:* {fx['fix']}")

    md += ["", "## 3. Bảng 36 Mệnh đề Bảo mật (5 Trường Cốt lõi)", ""]
    for s in seeds:
        md += [
            f"### {s['seed_id']} · {s['to_primary']} ({s['archetype']} · `{s['t1_span']}×{s['t3_causal']}` · Lab: `{s['shared_lab_profile']}`)",
            f"- **1. Security Proposition:** {s['security_proposition']}",
            f"- **2. Competing Hypothesis:** {s['competing_hypothesis']}",
            f"- **3. Required Evidence:** {s['required_evidence']}",
            f"- **4. Agent Capability:** {s['agent_capability']}",
            f"- **5. Counterfactual:** {s['counterfactual']}",
            f"- **Tính độc lập & CNCF:** {s['distinctiveness_rationale']} *(CNCF: {', '.join(s['cncf_anchors']) or 'NIST §4.4'})*",
            "",
        ]

    MD_OUT.write_text("\n".join(md), encoding="utf-8")

    # Build Excel
    wb = Workbook()
    wb.remove(wb.active)

    def make_sheet(title, headers, widths, rows, input_cols=(), dropdowns=None):
        ws = wb.create_sheet(title)
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = "B2"
        ws.append(headers)
        for r in rows:
            assert len(r) == len(headers) == len(widths)
            ws.append(r)
        for idx, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(idx)].width = w
        for r_idx, row in enumerate(ws.iter_rows(), 1):
            ws.row_dimensions[r_idx].height = 34 if r_idx == 1 else 74
            for c_idx, cell in enumerate(row, 1):
                is_input = c_idx in input_cols and r_idx > 1
                bg = ("126964" if c_idx in input_cols else "163B51") if r_idx == 1 else (
                    "FFF0BD" if is_input else ("E6F1F5" if r_idx % 2 == 0 else "F6FAFC")
                )
                if r_idx > 1 and c_idx not in input_cols:
                    if cell.value in ("Atomic", "Cross-Layer Atomic"):
                        bg = "C9F0E0"
                    elif cell.value in ("Compositional", "Cross-Layer Compositional"):
                        bg = "DCE7F9"
                cell.fill = PatternFill("solid", fgColor=bg)
                cell.font = Font(
                    name="Calibri",
                    size=11,
                    bold=(r_idx == 1 or c_idx == 1),
                    color="FFFFFF" if r_idx == 1 else "17354C",
                )
                cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.auto_filter.ref = ws.dimensions
        for col_letter, opts in (dropdowns or {}).items():
            dv = DataValidation(type="list", formula1=f'"{opts}"', allow_blank=True)
            dv.showErrorMessage = True
            ws.add_data_validation(dv)
            if ws.max_row >= 2:
                dv.add(f"{col_letter}2:{col_letter}{ws.max_row}")
        return ws

    # Tab 1: 2x2 Matrix & Distinctiveness Summary
    t1_rows = [
        ["Atomic (S1/N/A × D1)", arch_counts["Atomic"], "Phân xử chính xác 1 cơ chế bảo mật đơn lẻ (baseline đo causal depth)."],
        ["Compositional (S1 × D2)", arch_counts["Compositional"], "Kết hợp ≥2 điều kiện phụ thuộc trong cùng 1 nhóm vận hành."],
        ["Cross-Layer Atomic (S2 × D1)", arch_counts["Cross-Layer Atomic"], "Tổng hợp xuyên ≥2 tầng kiến trúc nhưng chỉ 1 điều kiện quyết định."],
        ["Cross-Layer Compositional (S2 × D2)", arch_counts["Cross-Layer Compositional"], "Tổng hợp xuyên tầng kết hợp nhiều điều kiện nhân quả phụ thuộc."],
        ["Opus Distinct Judgments", opus_dist["estimated_distinct_judgments"], f"{opus_dist['overall_verdict']} — {opus_dist['stratification_assessment']}"],
        ["GPT Distinct Judgments", gpt_dist["estimated_distinct_judgments"], f"{gpt_dist['overall_verdict']} — {gpt_dist['stratification_assessment']}"],
        ["Circular Merge Check", "0 cycles", "Đã tách riêng cột Opus Merge Target và GPT Merge Target; phát hiện xung đột đảo chiều TO17-A<->TO17-B."],
    ]
    make_sheet("01 Ma tran 2x2 va Do doc lap", ["Hạng mục", "Giá trị", "Diễn giải & Thẩm định"], [32, 20, 78], t1_rows)

    # Tab 2: 36 Propositions (5 Core Fields + BLANK Yellow Author Columns)
    t2_rows = []
    for s in seeds:
        t2_rows.append([
            s["seed_id"],
            s["to_primary"],
            s["archetype"],
            f"{s['t1_span']}×{s['t3_causal']} / {s['t2b_intervention']} / {s['m_version']}",
            s["security_proposition"],
            s["competing_hypothesis"],
            s["required_evidence"],
            s["agent_capability"],
            s["counterfactual"],
            ", ".join(s["cncf_anchors"]) or "NIST §4.4",
            None,
            None,
        ])
    make_sheet(
        "02 36 Menh de 5 Truong",
        [
            "Seed ID", "TO", "Loại nhiệm vụ (2×2)", "HOW (T1×T3/T2b/M)",
            "1. Security Proposition (Trọng tâm)", "2. Competing Hypothesis",
            "3. Required Evidence (POS / NEG / UND)", "4. Agent Capability",
            "5. Counterfactual", "CNCF Anchors",
            "Chốt Tác giả (Trống)", "Mệnh đề chốt / Ghi chú",
        ],
        [14, 8, 22, 18, 44, 38, 46, 28, 38, 18, 18, 32],
        t2_rows,
        input_cols=(11, 12),
        dropdowns={"K": AUTHOR_OPTS},
    )

    # Tab 3: Opus vs GPT Independent Columns
    t3_rows = []
    for s in seeds:
        sid = s["seed_id"]
        o, g = opus_mh[sid], gpt_mh[sid]
        t3_rows.append([
            sid,
            s["to_primary"],
            s["archetype"],
            o["action"],
            o["merge_target"] or "—",
            o["multihop_chain_design"],
            g["action"],
            g["merge_target"] or "—",
            g["multihop_chain_design"],
            s["distinctiveness_rationale"],
        ])
    make_sheet(
        "03 Doi chieu Opus vs GPT",
        [
            "Seed ID", "TO", "Loại nhiệm vụ v1.1",
            "Opus Action", "Opus Merge Target", "Opus Diễn biến (Scenario)",
            "GPT Action", "GPT Merge Target", "GPT Điều kiện chứng cứ",
            "Lý do độc lập (v1.1)",
        ],
        [14, 8, 22, 18, 16, 44, 18, 16, 44, 40],
        t3_rows,
    )

    # Tab 4: Lab Sharing vs Task Distinctiveness
    by_lab = defaultdict(list)
    for s in seeds:
        by_lab[s["shared_lab_profile"]].append(s["seed_id"])
    t4_rows = []
    for lab, sids in sorted(by_lab.items()):
        t4_rows.append([
            lab,
            len(sids),
            ", ".join(sids),
            "Dùng chung 1 hạ tầng triển khai nhưng mỗi seed giữ Security Proposition và Counterfactual riêng biệt.",
        ])
    make_sheet(
        "04 Moi truong vs Nhiem vu",
        ["Shared Lab Profile", "Số Seed dùng chung", "Danh sách Seed ID", "Nguyên tắc tách Hạ tầng vs Nhiệm vụ"],
        [24, 16, 46, 56],
        t4_rows,
    )

    wb.save(XLSX_OUT)
    print(f"BUILT_V1_1: md={MD_OUT.name}, xlsx={XLSX_OUT.name}, opus_distinct={opus_dist['estimated_distinct_judgments']}, gpt_distinct={gpt_dist['estimated_distinct_judgments']}")


def verify():
    wb = load_workbook(XLSX_OUT)
    expected_tabs = ["01 Ma tran 2x2 va Do doc lap", "02 36 Menh de 5 Truong", "03 Doi chieu Opus vs GPT", "04 Moi truong vs Nhiem vu"]
    assert wb.sheetnames == expected_tabs, wb.sheetnames
    ws2 = wb["02 36 Menh de 5 Truong"]
    assert ws2.max_row == 37
    prefilled = sum(1 for r in range(2, 38) if ws2.cell(r, 11).value is not None)
    assert prefilled == 0, f"Found {prefilled} prefilled author cells!"
    assert MD_OUT.exists() and len(MD_OUT.read_text(encoding="utf-8")) > 5000
    print(f"PROPOSITIONS_V1_1_VERIFY_PASSED: seeds=36, archetypes=4, cycles=0, author_prefill=0, tabs={len(wb.sheetnames)}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--validate", action="store_true")
    cli.add_argument("--export-prompt", action="store_true")
    cli.add_argument("--build-all", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    src_data, cncf_data = validate()
    if args.export_prompt:
        export_prompt(src_data)
    if args.build_all:
        build_all(src_data, cncf_data)
    if args.verify:
        verify()
