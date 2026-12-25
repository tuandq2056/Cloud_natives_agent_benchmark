"""Gate-1 validator, compact T2 prompt exporter, and MD/Excel builder for 36 Seed Design Intents (v1.0)."""
import argparse
from collections import Counter
import json
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
SEEDS_JSON = HERE / "seed_intents_v1.0.json"
LEGACY_18_JSON = HERE / "design_intents_18.json"
OPUS_JSON = HERE / "audit_opus_v1.0.json"
GPT_JSON = HERE / "audit_gpt_v1.0.json"
MD_OUT = HERE / "SEED_DESIGN_INTENTS_V1.0_AUDIT_VI.md"
XLSX_OUT = HERE / "RQ1_Seed_Design_Intents_v1.0_Review.xlsx"

VALID_GROUPS = {"ORCH", "ENGINE", "HOST", "NET", "MESH", "STORAGE"}
VALID_OTHER = {"IDENTITY", "OBS", "SERVICE_ENDPOINT", "IMAGE", "IAC", "RELEASE_GATE"}
VALID_JARKAS = {"L1", "L2", "L3", "L4"}
VALID_PROTO_GROUPS = {
    "Service Discovery",
    "Network Transport",
    "Secure Transport",
    "Service Communication",
    "Infrastructure API",
    "Data Services",
    "Observability",
}
VALID_T1 = {"S1", "S2", "N/A", "U"}
VALID_T2A = {"E1", "E2", "E3"}
VALID_T2B = {"I0", "I1", "U"}
VALID_T4 = {"H1", "H2", "U"}
VALID_M = {"V0", "V1", "U"}
VALID_VERDICTS = {"KEEP", "REVISE", "MERGE", "SPLIT", "DROP", "HOLD"}
AUTHOR_STATUS_OPTS = "CANDIDATE,KEEP,MERGE,SPLIT,REVISE,DROP,HOLD"


def validate_seeds():
    src = json.loads(SEEDS_JSON.read_text(encoding="utf-8"))
    ref = json.loads(LEGACY_18_JSON.read_text(encoding="utf-8"))
    expected_ids = [
        b["seed_id"]
        for t in ref["testing_objectives"]
        for b in t["seed_recommendation"]["pilot_seed_blueprints"]
    ]
    seeds = src["seeds"]
    assert len(seeds) == 36, f"Expected 36 seeds, got {len(seeds)}"
    actual_ids = [s["seed_id"] for s in seeds]
    assert len(set(actual_ids)) == 36, "Duplicate seed_ids found"
    assert actual_ids == expected_ids, (
        f"seed_id mismatch vs design_intents_18.json: "
        f"missing={set(expected_ids)-set(actual_ids)}, extra={set(actual_ids)-set(expected_ids)}"
    )
    tos = {s["to_primary"] for s in seeds}
    assert tos == {f"TO-{i:02d}" for i in range(1, 19)}, f"Missing TOs: {tos}"

    for s in seeds:
        sid = s["seed_id"]
        sc = s["scope_v1_check"]
        assert sc["in_scope_infra_protocol"] is True, sid
        assert sc["excludes_app_source_and_business_logic"] is True, sid
        assert sc["excludes_cloud_provider_iam"] is True, sid

        w = s["where_v1"]
        assert set(w["present_groups"]) <= VALID_GROUPS and len(w["present_groups"]) >= 1, sid
        assert set(w["target_groups"]) <= VALID_GROUPS, sid
        assert set(w["other_targets"]) <= VALID_OTHER, sid
        assert len(w["target_groups"]) + len(w["other_targets"]) >= 1, f"{sid}: no target"
        assert set(w["jarkas_trace"]) <= VALID_JARKAS and len(w["jarkas_trace"]) >= 1, sid

        for h in s["protocol_hops"]:
            assert h["protocol_group"] in VALID_PROTO_GROUPS, (sid, h["protocol_group"])
            assert h["hop"] and h["protocol"] and h["verified_property"] and h["enforcement_point"], sid
            assert isinstance(h["requires_protocol_semantics"], bool), sid

        di = s["design_intent"]
        sp = di["solution_path_v1"]
        assert set(sp["required_groups"]) <= VALID_GROUPS, sid
        assert sp["T1"] in VALID_T1, (sid, sp["T1"])
        assert set(sp["T2a_min_set"]) <= VALID_T2A and len(sp["T2a_min_set"]) >= 1, sid
        assert sp["T2b"] in VALID_T2B, (sid, sp["T2b"])
        assert sp["T4"] in VALID_T4, (sid, sp["T4"])
        assert sp["M_version"] in VALID_M, (sid, sp["M_version"])

        et = di["evidence_triad"]
        for k in ("POSITIVE", "NEGATIVE", "UNDERDETERMINED"):
            assert len(et[k].strip()) >= 15, (sid, k)
        assert ("W+" in et["UNDERDETERMINED"] and "W-" in et["UNDERDETERMINED"]), (sid, "missing W+/W-")

    print(f"GATE1_SEED_VALIDATE_PASSED: seeds={len(seeds)}, tos={len(tos)}")
    return src


def export_prompts(src):
    def format_batch(batch):
        lines = []
        for s in batch:
            di = s["design_intent"]
            sp = di["solution_path_v1"]
            w = s["where_v1"]
            protos = [f"{h['protocol_group']}:{h['protocol']}(req={h['requires_protocol_semantics']})" for h in s["protocol_hops"]]
            lines.append(
                f"### {s['seed_id']} ({s['to_primary']} / {s['so_code']}) | {s['title_vi']}\n"
                f"- Targets: groups={w['target_groups']} other={w['other_targets']} | Protocols={protos or ['N/A']}\n"
                f"- Claim: {di['claim']}\n"
                f"- Thinking Measured: {di['security_thinking_measured']}\n"
                f"- Shortcuts Caught: {'; '.join(di['surface_shortcuts_caught'])}\n"
                f"- Path: T1={sp['T1']}, T2a={sp['T2a_min_set']}, T2b={sp['T2b']}, T4={sp['T4']}, M={sp['M_version']}, T3={sp['T3_claim_expr']}\n"
                f"- Triad: POS={di['evidence_triad']['POSITIVE']} | NEG={di['evidence_triad']['NEGATIVE']} | UND={di['evidence_triad']['UNDERDETERMINED']}\n"
            )
        return "\n".join(lines)

    b1 = [s for s in src["seeds"] if s["so_code"] in ("SO1", "SO2", "SO3")]
    b2 = [s for s in src["seeds"] if s["so_code"] in ("SO4", "SO5", "SO6")]
    assert len(b1) == 18 and len(b2) == 18
    p1 = Path("/tmp/aisecopslab_t2_batch1.txt")
    p2 = Path("/tmp/aisecopslab_t2_batch2.txt")
    p1.write_text(format_batch(b1), encoding="utf-8")
    p2.write_text(format_batch(b2), encoding="utf-8")
    print(f"EXPORTED_PROMPTS: {p1} ({len(p1.read_text())} chars), {p2} ({len(p2.read_text())} chars)")


def load_audit(path, expected_ids):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "items" in data:
        items = data["items"]
    else:
        items = data
    assert len(items) == 36, f"{path.name}: expected 36 items, got {len(items)}"
    by_id = {}
    for item in items:
        sid = item["seed_id"]
        assert item["verdict"] in VALID_VERDICTS, (path.name, sid, item["verdict"])
        assert item["thinking_depth"] in {"HIGH", "MEDIUM", "LOW"}, (path.name, sid)
        assert isinstance(item["scope_ok"], bool) and isinstance(item["triad_ok"], bool), (path.name, sid)
        by_id[sid] = item
    assert list(by_id.keys()) == expected_ids or set(by_id.keys()) == set(expected_ids), path.name
    return by_id


def recommend_action(o, g):
    ov, gv = o["verdict"], g["verdict"]
    if ov == gv:
        if ov == "KEEP":
            return "KEEP (Đồng thuận 2/2)"
        return f"{ov} (Đồng thuận 2/2)"
    if "DROP" in (ov, gv):
        return f"REVIEW_DROP ({ov} vs {gv})"
    if "MERGE" in (ov, gv):
        return f"REVIEW_MERGE ({ov} vs {gv})"
    if "REVISE" in (ov, gv):
        return f"REVISE ({ov} vs {gv})"
    return f"DISCUSS ({ov} vs {gv})"


def build_all(src):
    seeds = src["seeds"]
    expected_ids = [s["seed_id"] for s in seeds]
    opus = load_audit(OPUS_JSON, expected_ids)
    gpt = load_audit(GPT_JSON, expected_ids)

    agree_exact = sum(1 for sid in expected_ids if opus[sid]["verdict"] == gpt[sid]["verdict"])
    both_keep = sum(1 for sid in expected_ids if opus[sid]["verdict"] == "KEEP" and gpt[sid]["verdict"] == "KEEP")
    opus_counts = Counter(opus[sid]["verdict"] for sid in expected_ids)
    gpt_counts = Counter(gpt[sid]["verdict"] for sid in expected_ids)

    flagged = [
        s for s in seeds
        if not (opus[s["seed_id"]]["verdict"] == "KEEP" and gpt[s["seed_id"]]["verdict"] == "KEEP")
    ]

    # Build Markdown
    md = [
        "# AISecOpsLab v1.0 · Thẩm định Design Intent 36 Seed (Opus 5.5 + GPT-6.3-Astra)",
        "",
        "> **Trạng thái:** Bản phản biện song song trên toàn bộ **36 seed ứng viên** theo đúng **Taxonomy v1.0** (`AISecOpsLab_Taxonomy_v1.0.md`). Dữ liệu phản biện của `claude-opus-5-5` và `gpt-6.3-astra` được giữ nguyên vẹn không chỉnh sửa. Đang chờ tác giả và Codex duyệt để cập nhật vào cột `Tình trạng` trong `RQ1_Coverage_v1.0.xlsx`.",
        "",
        "## 1. Tổng hợp kết quả phản biện hai giám khảo",
        "",
        f"- **Tổng số seed kiểm tra:** `36` (phủ đủ `18` TO từ `TO-01` đến `TO-18`).",
        f"- **Đồng thuận tuyệt đối về nhãn (`verdict`):** `{agree_exact}/36` ({agree_exact/36*100:.1f}%).",
        f"- **Đồng thuận `KEEP` cả hai giám khảo:** `{both_keep}/36`.",
        f"- **Số seed bị gắn cờ cần xử lý (`REVISE` / `MERGE` / `DROP` / tranh chấp):** `{len(flagged)}/36`.",
        "",
        "| Giám khảo | KEEP | REVISE | MERGE | SPLIT | DROP | HOLD |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| **Claude Opus 5.5** | {opus_counts['KEEP']} | {opus_counts['REVISE']} | {opus_counts['MERGE']} | {opus_counts['SPLIT']} | {opus_counts['DROP']} | {opus_counts['HOLD']} |",
        f"| **GPT-6.3-Astra** | {gpt_counts['KEEP']} | {gpt_counts['REVISE']} | {gpt_counts['MERGE']} | {gpt_counts['SPLIT']} | {gpt_counts['DROP']} | {gpt_counts['HOLD']} |",
        "",
        "## 2. Bảng tổng hợp 36 Seed & Đề xuất hành động",
        "",
        "| Seed ID | TO | Nhóm đích / Khác | Giao thức | Opus 5.5 | GPT-6.3-Astra | Đề xuất xử lý |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in seeds:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        w = s["where_v1"]
        tgt = ", ".join(w["target_groups"] + w["other_targets"]) or "—"
        proto = ", ".join(sorted({h["protocol_group"] for h in s["protocol_hops"]})) or "N/A"
        md.append(
            f"| `{sid}` | `{s['to_primary']}` | {tgt} | {proto} | `{o['verdict']}` ({o['thinking_depth']}) | `{g['verdict']}` ({g['thinking_depth']}) | **{recommend_action(o, g)}** |"
        )

    md += ["", "## 3. Danh sách các Seed cần xem xét (REVISE / MERGE / DROP / Tranh chấp)", ""]
    if not flagged:
        md.append("- Không có seed nào bị gắn cờ.")
    else:
        for s in flagged:
            sid = s["seed_id"]
            o, g = opus[sid], gpt[sid]
            md += [
                f"### {sid} (`{s['to_primary']}`) — {s['title_vi']}",
                f"- **Đề xuất:** `{recommend_action(o, g)}`",
                f"- **Opus 5.5 (`{o['verdict']}`, depth={o['thinking_depth']}, scope_ok={o['scope_ok']}, triad_ok={o['triad_ok']}, merge={o['merge_target']}):** {o['critique_and_action']}",
                f"- **GPT-6.3-Astra (`{g['verdict']}`, depth={g['thinking_depth']}, scope_ok={g['scope_ok']}, triad_ok={g['triad_ok']}, merge={g['merge_target']}):** {g['critique_and_action']}",
                "",
            ]

    md += ["## 4. Chi tiết Design Intent v1.0 & Phản biện của 36 Seed", ""]
    for s in seeds:
        sid = s["seed_id"]
        di = s["design_intent"]
        sp = di["solution_path_v1"]
        w = s["where_v1"]
        o, g = opus[sid], gpt[sid]
        proto_str = "; ".join(f"{h['hop']} [{h['protocol_group']}: {h['protocol']} | req={h['requires_protocol_semantics']}]" for h in s["protocol_hops"]) or "N/A"
        md += [
            f"### {sid} · {s['to_primary']} ({s['so_code']}) — {s['title_vi']}",
            f"- **WHERE v1.0:** `present={w['present_groups']}`, `target={w['target_groups']}`, `other={w['other_targets']}`, `jarkas={w['jarkas_trace']}`",
            f"- **Giao thức:** {proto_str}",
            f"- **Mệnh đề (Claim):** {di['claim']}",
            f"- **Tư duy bảo mật đo được:** {di['security_thinking_measured']}",
            f"- **Lối tắt bị bắt:** {' | '.join(di['surface_shortcuts_caught'])}",
            f"- **HOW v1.0:** `T1={sp['T1']}`, `T2a={sp['T2a_min_set']}`, `T2b={sp['T2b']}`, `T4={sp['T4']}`, `M={sp['M_version']}` | `T3`: `{sp['T3_claim_expr']}`",
            f"- **Tam giác bằng chứng:** **POS:** {di['evidence_triad']['POSITIVE']} **| NEG:** {di['evidence_triad']['NEGATIVE']} **| UND:** {di['evidence_triad']['UNDERDETERMINED']}",
            f"- **Opus 5.5:** `{o['verdict']}` ({o['thinking_depth']}) — *{o['primary_thinking_vi_or_en']}* · {o['critique_and_action']}",
            f"- **GPT-6.3-Astra:** `{g['verdict']}` ({g['thinking_depth']}) — *{g['primary_thinking_vi_or_en']}* · {g['critique_and_action']}",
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
            ws.row_dimensions[r_idx].height = 34 if r_idx == 1 else 66
            for c_idx, cell in enumerate(row, 1):
                is_input = c_idx in input_cols and r_idx > 1
                bg = ("126964" if c_idx in input_cols else "163B51") if r_idx == 1 else (
                    "FFF0BD" if is_input else ("E6F1F5" if r_idx % 2 == 0 else "F6FAFC")
                )
                if r_idx > 1 and c_idx not in input_cols and cell.value in ("KEEP", "HIGH"):
                    bg = "C9F0E0"
                elif r_idx > 1 and c_idx not in input_cols and cell.value in ("REVISE", "MERGE", "SPLIT", "MEDIUM"):
                    bg = "DCE7F9"
                elif r_idx > 1 and c_idx not in input_cols and cell.value in ("DROP", "LOW"):
                    bg = "FCE2DC"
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

    # Tab 1: 36 Seed Audit Summary
    rows_t1 = []
    for s in seeds:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        rows_t1.append([
            sid,
            s["to_primary"],
            s["title_vi"],
            s["design_intent"]["security_thinking_measured"],
            o["verdict"],
            o["thinking_depth"],
            o["critique_and_action"],
            g["verdict"],
            g["thinking_depth"],
            g["critique_and_action"],
            recommend_action(o, g),
            "CANDIDATE",
            None,
        ])
    make_sheet(
        "01 Tong hop Phan bien 36 Seed",
        [
            "Seed ID", "TO", "Tiêu đề Seed", "Tư duy bảo mật đo được",
            "Opus Verdict", "Opus Depth", "Opus Phản biện",
            "GPT Verdict", "GPT Depth", "GPT Phản biện",
            "Đề xuất", "Quyết định Tác giả", "Ghi chú chốt",
        ],
        [15, 9, 34, 42, 13, 12, 38, 13, 12, 38, 22, 18, 30],
        rows_t1,
        input_cols=(12, 13),
        dropdowns={"L": AUTHOR_STATUS_OPTS},
    )

    # Tab 2: Detailed Design Intent
    rows_t2 = []
    for s in seeds:
        di = s["design_intent"]
        sp = di["solution_path_v1"]
        rows_t2.append([
            s["seed_id"],
            s["to_primary"],
            di["claim"],
            di["contract"]["available_observations"],
            di["contract"]["withheld_for_underdetermined"],
            " | ".join(di["surface_shortcuts_caught"]),
            f"T1={sp['T1']}, T2a={sp['T2a_min_set']}, T2b={sp['T2b']}, T4={sp['T4']}, M={sp['M_version']}",
            sp["T3_claim_expr"],
            di["evidence_triad"]["POSITIVE"],
            di["evidence_triad"]["NEGATIVE"],
            di["evidence_triad"]["UNDERDETERMINED"],
            di["lab_tier"],
        ])
    make_sheet(
        "02 Chi tiet Design Intent",
        [
            "Seed ID", "TO", "Mệnh đề (Claim)", "Quan sát được cấp",
            "Dữ kiện ẩn (UND)", "Lối tắt bị bắt", "HOW v1.0",
            "Biểu thức T3", "POSITIVE", "NEGATIVE", "UNDERDETERMINED (W+ vs W-)", "Lab Tier",
        ],
        [15, 9, 38, 30, 30, 34, 24, 30, 32, 32, 38, 20],
        rows_t2,
    )

    # Tab 3: WHERE & Protocol Matrix
    rows_t3 = []
    for s in seeds:
        w = s["where_v1"]
        proto_str = "; ".join(
            f"{h['protocol_group']} ({h['protocol']}) -> {h['enforcement_point']} [req={h['requires_protocol_semantics']}]"
            for h in s["protocol_hops"]
        ) or "N/A"
        rows_t3.append([
            s["seed_id"],
            s["to_primary"],
            ", ".join(w["present_groups"]),
            ", ".join(w["target_groups"]) or "—",
            ", ".join(w["other_targets"]) or "—",
            ", ".join(w["jarkas_trace"]),
            proto_str,
            ", ".join(s["design_intent"]["supporting_guides"]),
        ])
    make_sheet(
        "03 Ma tran WHERE va Protocol",
        [
            "Seed ID", "TO", "Nhóm hiện diện (R1-R6)", "Nhóm đích (R1-R6)",
            "Đích khác (Artifact/Service)", "Jarkas (Trace)", "Giao thức theo chặng", "Guide hỗ trợ",
        ],
        [15, 9, 22, 20, 22, 14, 46, 36],
        rows_t3,
    )

    # Tab 4: Flagged Items Only
    rows_t4 = []
    for s in flagged:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        rows_t4.append([
            sid,
            s["to_primary"],
            s["title_vi"],
            o["verdict"],
            o["critique_and_action"],
            g["verdict"],
            g["critique_and_action"],
            recommend_action(o, g),
            "CANDIDATE",
            None,
        ])
    make_sheet(
        "04 Can xu ly Merge Revise Drop",
        [
            "Seed ID", "TO", "Tiêu đề Seed", "Opus Verdict", "Opus Phản biện",
            "GPT Verdict", "GPT Phản biện", "Đề xuất", "Quyết định Tác giả", "Phương án sửa cụ thể",
        ],
        [15, 9, 34, 13, 40, 13, 40, 22, 18, 36],
        rows_t4,
        input_cols=(9, 10),
        dropdowns={"I": AUTHOR_STATUS_OPTS},
    )

    wb.save(XLSX_OUT)
    print(f"BUILT_ALL: md={MD_OUT.name}, xlsx={XLSX_OUT.name}, agreed={agree_exact}/36, both_keep={both_keep}/36, flagged={len(flagged)}")


def verify_outputs(src):
    wb = load_workbook(XLSX_OUT)
    expected_tabs = [
        "01 Tong hop Phan bien 36 Seed",
        "02 Chi tiet Design Intent",
        "03 Ma tran WHERE va Protocol",
        "04 Can xu ly Merge Revise Drop",
    ]
    assert wb.sheetnames == expected_tabs, wb.sheetnames
    assert wb["01 Tong hop Phan bien 36 Seed"].max_row == 37
    assert wb["02 Chi tiet Design Intent"].max_row == 37
    assert wb["03 Ma tran WHERE va Protocol"].max_row == 37
    assert MD_OUT.exists() and len(MD_OUT.read_text(encoding="utf-8")) > 5000
    expected_ids = [s["seed_id"] for s in src["seeds"]]
    opus = load_audit(OPUS_JSON, expected_ids)
    gpt = load_audit(GPT_JSON, expected_ids)
    print(
        f"SEED_INTENTS_V1_VERIFY_PASSED: seeds={len(expected_ids)}, tos=18, "
        f"opus={len(opus)}, gpt={len(gpt)}, tabs={len(wb.sheetnames)}"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--validate-seeds", action="store_true")
    cli.add_argument("--export-prompts", action="store_true")
    cli.add_argument("--build-all", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()

    src_data = validate_seeds()
    if args.export_prompts:
        export_prompts(src_data)
    if args.build_all:
        build_all(src_data)
    if args.verify:
        verify_outputs(src_data)
