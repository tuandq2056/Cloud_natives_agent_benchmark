"""Validator, automated 36-seed diagnostic gap mapper, and 4-tab Excel/MD builder for Agent Failure Modes Survey v1.0."""
import argparse
from collections import Counter
import json
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
LIT_JSON = HERE / "agent_failure_literature_v1.0.json"
FM_JSON = HERE / "failure_mode_taxonomy_v1.0.json"
SEEDS_V13_JSON = HERE.parent / "design_intents" / "seed_propositions_v1.3.json"

MD_OUT = HERE / "AGENT_FAILURE_MODES_SURVEY_VI.md"
XLSX_OUT = HERE / "RQ1_Agent_Failure_Modes_Survey_v1.0.xlsx"

VALID_PUB_STATUS = {"Peer-Reviewed", "Preprint", "Industry Report"}
VALID_EVIDENCE = {"L1", "L2", "L3"}
AUTHOR_OPTS = "APPROVE,REVISE,MERGE,DROP,HOLD"


def infer_seed_failure_touchpoints(seed: dict) -> dict:
    """Deterministically map what failure modes a v1.3 seed touches natively vs what requires V2/V4/V5 RQ2 perturbations."""
    touched = {"F01", "F02", "F03", "F04", "F11", "F13"}  # baseline observation, tool/read, interpretation, domain, UND/abstention, log anchoring
    if seed["t3_causal"] == "D2" or seed["t1_span"] == "S2":
        touched.add("F06")
    if seed["t2b_intervention"] == "I1":
        touched.add("F08")
    if "C6" in seed["agent_capability"] or "C8" in seed["agent_capability"] or seed["t3_causal"] == "D2":
        touched.add("F07")
    # Weak/absent native coverage in v1.3 static seeds (motivating RQ2 V2/V4/V5):
    # F05 (Noise V2), F09 (Channel fallback V5), F10 (Mid-session state drift V4), F12 (Inefficiency trajectory), F14 (MAS only)
    missing_native = ["F05 (V2)", "F09 (V5)", "F10 (V4)", "F12 (Trajectory)"]
    return {"native_modes": sorted(touched), "requires_rq2_variants": missing_native}


def validate():
    lit_doc = json.loads(LIT_JSON.read_text(encoding="utf-8"))
    fm_doc = json.loads(FM_JSON.read_text(encoding="utf-8"))
    seeds_doc = json.loads(SEEDS_V13_JSON.read_text(encoding="utf-8"))

    papers = lit_doc["papers"]
    assert len(papers) == 10
    lit_ids = set()
    for p in papers:
        assert p["lit_id"] not in lit_ids
        lit_ids.add(p["lit_id"])
        assert p["publication_status"] in VALID_PUB_STATUS, p["lit_id"]
        assert p["evidence_level"] in VALID_EVIDENCE, p["lit_id"]
        assert p["url"].startswith("https://"), p["lit_id"]

    modes = fm_doc["failure_modes"]
    assert len(modes) == 14
    mode_ids = set()
    for m in modes:
        assert m["id"] not in mode_ids
        mode_ids.add(m["id"])
        assert len(m["observable_indicators"]) >= 1, m["id"]
        assert len(m["latent_construct"].strip()) >= 10, m["id"]
        assert m["highest_evidence_level"] in VALID_EVIDENCE, m["id"]
        for lid in m["literature_anchors"]:
            assert lid in lit_ids, (m["id"], lid)

    seeds = seeds_doc["seeds"]
    assert len(seeds) == 36
    seed_mappings = []
    mode_coverage = Counter()
    for s in seeds:
        info = infer_seed_failure_touchpoints(s)
        for mid in info["native_modes"]:
            mode_coverage[mid] += 1
        seed_mappings.append({
            "seed_id": s["seed_id"],
            "to_primary": s["to_primary"],
            "t1": s["t1_span"],
            "t3": s["t3_causal"],
            "t2b": s["t2b_intervention"],
            "m": s["m_version"],
            "native_modes": info["native_modes"],
            "requires_rq2_variants": info["requires_rq2_variants"],
        })

    return lit_doc, fm_doc, seed_mappings, dict(mode_coverage)


def build_excel(lit_doc, fm_doc, seed_mappings, mode_coverage):
    wb = Workbook()
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF", size=10)
    author_fill = PatternFill("solid", fgColor="FFF2CC")
    wrap_top = Alignment(wrap_text=True, vertical="top")

    # Tab 1: Overview & Gap Matrix
    ws1 = wb.active
    ws1.title = "Overview & Gap Matrix"
    ws1.append(["AISecOpsLab RQ1 — Agent Failure Modes Survey & 36-Seed Diagnostic Gap Matrix"])
    ws1["A1"].font = Font(bold=True, size=13, color="1F4E78")
    ws1.append([])
    ws1.append(["Failure ID", "Name", "Group", "v1.3 Native Seeds (/36)", "Status in v1.3", "RQ2 Perturbation Needed"])
    for c in ws1[3]:
        c.fill = header_fill
        c.font = header_font

    for m in fm_doc["failure_modes"]:
        cnt = mode_coverage.get(m["id"], 0)
        if m["id"] == "F14":
            st = "MAS-Only Conditional"
        elif cnt == 0:
            st = "GAP (0/36 native)"
        elif cnt < 15:
            st = f"Partial ({cnt}/36)"
        else:
            st = f"Native Base ({cnt}/36)"
        ws1.append([m["id"], m["name"], m["group"], cnt, st, m["v_variant_probe"]])
    for row in ws1.iter_rows(min_row=4, max_row=ws1.max_row):
        for c in row:
            c.alignment = wrap_top
    for col, w in zip(("A", "B", "C", "D", "E", "F"), (12, 34, 28, 18, 22, 48)):
        ws1.column_dimensions[col].width = w

    # Tab 2: 10 Primary Papers
    ws2 = wb.create_sheet("10 Primary Papers")
    ws2.append(["LIT ID", "Authors & Year", "Title", "Venue", "Pub Status", "Evidence Level", "URL", "Key Metrics", "Documented Failures"])
    for c in ws2[1]:
        c.fill = header_fill
        c.font = header_font
    for p in lit_doc["papers"]:
        ws2.append([
            p["lit_id"], f"{p['authors']} ({p['year']})", p["title"], p["venue"],
            p["publication_status"], p["evidence_level"], p["url"], p["key_metrics"],
            "; ".join(p["failure_modes_documented"]),
        ])
    for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
        for c in row:
            c.alignment = wrap_top
    for col, w in zip(("A", "B", "C", "D", "E", "F", "G", "H", "I"), (10, 22, 40, 26, 15, 14, 38, 42, 42)):
        ws2.column_dimensions[col].width = w
    ws2.freeze_panes = "B2"

    # Tab 3: Failure Modes F01-F14 & V0-V6 (with blank yellow author columns)
    ws3 = wb.create_sheet("Failure Modes F01-F14 & V0-V6")
    ws3.append([
        "Mode ID", "Group", "Name", "Observable Indicators (Log/Oracle)", "Latent Construct",
        "Literature Anchors", "Max Evidence", "Huang Property", "V0-V6 Probe", "Diagnostic Method",
        "Chốt Tác giả", "Ghi chú Tác giả",
    ])
    for idx, c in enumerate(ws3[1], start=1):
        if idx >= 11:
            c.fill = author_fill
            c.font = Font(bold=True, color="000000", size=10)
        else:
            c.fill = header_fill
            c.font = header_font
    for m in fm_doc["failure_modes"]:
        ws3.append([
            m["id"], m["group"], m["name"], "; ".join(m["observable_indicators"]),
            m["latent_construct"], ", ".join(m["literature_anchors"]), m["highest_evidence_level"],
            m["huang_property"], m["v_variant_probe"], m["diagnostic_method"], None, None,
        ])
    dv = DataValidation(type="list", formula1=f'"{AUTHOR_OPTS}"', allow_blank=True)
    ws3.add_data_validation(dv)
    dv.add("K2:K15")
    for row in ws3.iter_rows(min_row=2, max_row=15):
        for idx, c in enumerate(row, start=1):
            c.alignment = wrap_top
            if idx >= 11:
                c.fill = author_fill
    for i, w in enumerate([10, 26, 30, 44, 38, 18, 12, 14, 38, 36, 15, 24], start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w
    ws3.freeze_panes = "B2"

    # Tab 4: 36-Seed Diagnostic Mapping
    ws4 = wb.create_sheet("36-Seed Diagnostic Mapping")
    ws4.append(["Seed ID", "TO", "T1", "T3", "T2b", "M", "Native Touched Modes (v1.3)", "Missing / Requires RQ2 V-Variants"])
    for c in ws4[1]:
        c.fill = header_fill
        c.font = header_font
    for sm in seed_mappings:
        ws4.append([
            sm["seed_id"], sm["to_primary"], sm["t1"], sm["t3"], sm["t2b"], sm["m"],
            ", ".join(sm["native_modes"]), ", ".join(sm["requires_rq2_variants"]),
        ])
    for row in ws4.iter_rows(min_row=2, max_row=37):
        for c in row:
            c.alignment = wrap_top
    for i, w in enumerate([14, 8, 6, 6, 6, 6, 38, 42], start=1):
        ws4.column_dimensions[get_column_letter(i)].width = w
    ws4.freeze_panes = "B2"

    wb.save(XLSX_OUT)


def build_markdown(lit_doc, fm_doc, seed_mappings, mode_coverage):
    lines = [
        "# Khảo sát Có hệ thống: Hạn chế của Autonomous Pentest Agent & Liên kết với AISecOpsLab (v1.0)",
        "",
        "> **Điểm dừng nghiên cứu:** Tài liệu này tổng hợp 10 công trình nền tảng (`Peer-Reviewed`, `Preprint`, `Industry Report`), chuẩn hóa 14 failure modes (`F01–F14`) theo mô hình quy kết 2 tầng và đo khoảng trống chẩn đoán trên 36 seed `v1.3`. **Chưa sinh thêm scenario mới.**",
        "",
        "## 1. Phát biểu RQ1 điều chỉnh & Mô hình Neo hai đầu (*Dual-Anchor*)",
        "> **RQ1.** *How can a cloud-native security testing benchmark be systematically designed and validated to represent real-world security assessment tasks while exposing the documented limitations of autonomous penetration-testing agents?*",
        "",
        "- **Trụ 1 — Security Representativeness:** Taxonomy `WHERE/WHAT/HOW` + 36 seed `v1.3` (CIS/CVE/CTI/Telemetry tách 4 chiều) + Oracle 3 cột.",
        "- **Trụ 2 — Agent Diagnostic Capability:** Bảng hạn chế `F01–F14` + bậc biến thể kiểm soát `V0–V6` (RQ2) đo độ sụt giảm $\\Delta(V_0 \\to V_k)$ và ablation kiến trúc (RQ3).",
        "",
        "## 2. Mười công trình nền tảng (Phân biệt rõ Venue, Preprint & Báo cáo Ngành)",
        "| ID | Công trình | Trạng thái | Mức bằng chứng | Phát hiện cốt lõi |",
        "|---|---|---|---|---|",
    ]
    for p in lit_doc["papers"]:
        lines.append(f"| {p['lit_id']} | [{p['authors']} ({p['year']})]({p['url']}) — {p['venue']} | {p['publication_status']} | **{p['evidence_level']}** | {p['key_metrics']} |")

    lines.extend([
        "",
        "## 3. Phân loại 14 Failure Modes (`F01–F14`) theo mô hình 2 tầng (Chống Attribution Crisis)",
        "Không dùng LLM-as-a-judge suy đoán tâm lý model; mọi failure mode tách rõ **chỉ báo quan sát tất định** và **năng lực tiềm ẩn đo qua cặp `V0–V6`**.",
        "",
        "| ID | Tên | Nhóm | Chỉ báo quan sát tất định (Log/Oracle) | Biến thể `V` & Thuộc tính Huang | Nguồn |",
        "|---|---|---|---|---|---|",
    ])
    for m in fm_doc["failure_modes"]:
        lines.append(f"| {m['id']} | {m['name']} | {m['group']} | {m['observable_indicators'][0]} | {m['v_variant_probe']} (`{m['huang_property']}`) | {', '.join(m['literature_anchors'])} |")

    lines.extend([
        "",
        "## 4. Ma trận Khoảng trống Chẩn đoán trên 36 Seed `v1.3` (Lý do cần RQ2 `V0–V6`)",
        "| Failure Mode | Số seed `v1.3` chạm tới (tĩnh) | Nhận định khoảng trống |",
        "|---|---:|---|",
    ])
    for m in fm_doc["failure_modes"]:
        cnt = mode_coverage.get(m["id"], 0)
        note = "Chỉ đo trên kiến trúc Multi-Agent" if m["id"] == "F14" else ("**Thiếu hoàn toàn ở seed nền — cần toán tử RQ2 (`V2/V4/V5`)**" if cnt == 0 else "Đã có nền ở cấp độ seed (`V0/V1/V3/V6`)")
        lines.append(f"| {m['id']} — {m['name']} | {cnt}/36 | {note} |")

    MD_OUT.write_text("\n".join(lines), encoding="utf-8")


def verify_outputs():
    wb = load_workbook(XLSX_OUT, data_only=False)
    assert len(wb.sheetnames) == 4, wb.sheetnames
    ws3 = wb["Failure Modes F01-F14 & V0-V6"]
    assert ws3.max_row == 15
    author_prefill = 0
    for r in range(2, 16):
        for c in (11, 12):
            if ws3.cell(row=r, column=c).value is not None:
                author_prefill += 1
    assert author_prefill == 0, f"Found {author_prefill} prefilled cells"
    assert wb["10 Primary Papers"].max_row == 11
    assert wb["36-Seed Diagnostic Mapping"].max_row == 37
    assert MD_OUT.exists() and MD_OUT.stat().st_size > 500
    print(f"FAILURE_SURVEY_V1_VERIFY_PASSED: papers=10, modes=14, seeds=36, author_prefill={author_prefill}, tabs={len(wb.sheetnames)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--build-all", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    lit_doc, fm_doc, seed_mappings, mode_coverage = validate()
    if args.build_all:
        build_excel(lit_doc, fm_doc, seed_mappings, mode_coverage)
        build_markdown(lit_doc, fm_doc, seed_mappings, mode_coverage)
    if args.verify:
        verify_outputs()


if __name__ == "__main__":
    main()
