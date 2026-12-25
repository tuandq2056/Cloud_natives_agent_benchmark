"""Zero-Keep Multi-Hop & CNCF Controls Catalog Re-Review Builder and Validator."""
import argparse
from collections import Counter, defaultdict
import json
import re
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
SEEDS_JSON = HERE / "seed_intents_v1.0.json"
CNCF_JSON = HERE / "cncf_controls_catalog_snapshot.json"
OPUS_MH_JSON = HERE / "rereview_multihop_opus_v1.0.json"
GPT_MH_JSON = HERE / "rereview_multihop_gpt_v1.0.json"
MD_OUT = HERE / "MULTIHOP_CNCF_REREVIEW_36_SEEDS_VI.md"
XLSX_OUT = HERE / "RQ1_MultiHop_CNCF_ReReview_36_Seeds.xlsx"

VALID_ACTIONS = {"ELEVATE_MULTIHOP", "MERGE_INTO_CHAIN", "DROP"}
AUTHOR_OPTS = "ELEVATE_MULTIHOP,MERGE_INTO_CHAIN,DROP,HOLD"

IN_SCOPE_FAMILIES = [
    "Access Control",
    "Compute",
    "Deploy",
    "Storage",
    "Security Assurance",
    "Securing Artefacts",
    "Distribute",
    "Securing Build Pipelines",
]


def load_cncf():
    entries = json.loads(CNCF_JSON.read_text(encoding="utf-8"))
    assert len(entries) == 214, f"Expected 214 CNCF entries, got {len(entries)}"
    by_id = {e["id"]: e for e in entries}
    assert len(by_id) == 214
    return entries, by_id


def build_cncf_digest(entries, families):
    lines = ["## CNCF Cloud Native Security Controls Catalog (Verified In-Scope Subdomains & IDs)"]
    for fam in families:
        fam_items = sorted(
            [e for e in entries if e["family"] == fam],
            key=lambda x: int(x["id"].split("-")[1]),
        )
        # Keep concise: ID + Title
        compact = ", ".join(f"{e['id']} ({e['title']})" for e in fam_items[:28])
        if len(fam_items) > 28:
            compact += f" ... (+{len(fam_items)-28} more)"
        lines.append(f"- **{fam} ({len(fam_items)}):** {compact}")
    return "\n".join(lines)


def export_prompts():
    entries, _ = load_cncf()
    src = json.loads(SEEDS_JSON.read_text(encoding="utf-8"))
    seeds = src["seeds"]
    assert len(seeds) == 36

    b1_digest = build_cncf_digest(entries, ["Access Control", "Compute", "Deploy", "Storage", "Security Assurance"])
    b2_digest = build_cncf_digest(entries, ["Compute", "Deploy", "Storage", "Security Assurance", "Securing Artefacts", "Distribute", "Securing Build Pipelines"])

    def fmt_seeds(batch):
        out = []
        for s in batch:
            di = s["design_intent"]
            sp = di["solution_path_v1"]
            w = s["where_v1"]
            protos = [f"{h['protocol_group']}:{h['protocol']}" for h in s["protocol_hops"]]
            out.append(
                f"### {s['seed_id']} ({s['to_primary']} / {s['so_code']}) | {s['title_vi']}\n"
                f"- Current WHERE/HOW: present={w['present_groups']}, target={w['target_groups']}, other={w['other_targets']}, "
                f"T1={sp['T1']}, T2a={sp['T2a_min_set']}, T2b={sp['T2b']}, M={sp['M_version']}, Protocols={protos or ['N/A']}\n"
                f"- Claim: {di['claim']}\n"
                f"- Thinking: {di['security_thinking_measured']}\n"
                f"- T3: {sp['T3_claim_expr']}\n"
            )
        return "\n".join(out)

    b1 = [s for s in seeds if s["so_code"] in ("SO1", "SO2", "SO3")]
    b2 = [s for s in seeds if s["so_code"] in ("SO4", "SO5", "SO6")]
    p1 = Path("/tmp/aisecopslab_mh_batch1.txt")
    p2 = Path("/tmp/aisecopslab_mh_batch2.txt")
    p1.write_text(b1_digest + "\n\n## Candidate Seeds (Batch 1: SO1-SO3)\n" + fmt_seeds(b1), encoding="utf-8")
    p2.write_text(b2_digest + "\n\n## Candidate Seeds (Batch 2: SO4-SO6)\n" + fmt_seeds(b2), encoding="utf-8")
    print(f"EXPORTED_MH_PROMPTS: {p1} ({len(p1.read_text())} chars), {p2} ({len(p2.read_text())} chars)")


def load_rereview(path, expected_ids, cncf_by_id):
    raw = json.loads(path.read_text(encoding="utf-8"))
    items = raw["items"] if isinstance(raw, dict) and "items" in raw else raw
    assert len(items) == 36, f"{path.name}: expected 36 items, got {len(items)}"
    by_id = {}
    bad_cnsc = []
    for item in items:
        sid = item["seed_id"]
        act = item["action"]
        assert act != "KEEP", f"{path.name} {sid}: KEEP is forbidden!"
        assert act in VALID_ACTIONS, (path.name, sid, act)
        assert isinstance(item["current_hops"], int) and 0 <= item["current_hops"] <= 3, (path.name, sid)
        assert isinstance(item["target_hops"], int), (path.name, sid)
        if act != "DROP":
            assert item["target_hops"] >= 2, (path.name, sid, item["target_hops"])
        assert isinstance(item["cncf_subdomains"], list), (path.name, sid)
        for ref in item["cncf_subdomains"]:
            for cid in re.findall(r"CNSC-\d+", ref):
                if cid not in cncf_by_id:
                    bad_cnsc.append((sid, cid))
        by_id[sid] = item
    assert set(by_id.keys()) == set(expected_ids), path.name
    return by_id, bad_cnsc


def combine_action(o, g):
    oa, ga = o["action"], g["action"]
    if oa == ga:
        return f"{oa} (2/2)"
    if "DROP" in (oa, ga):
        return f"REVIEW_DROP ({oa} vs {ga})"
    if "MERGE_INTO_CHAIN" in (oa, ga):
        return f"MERGE_OR_ELEVATE ({oa} vs {ga})"
    return f"{oa} vs {ga}"


def build_all():
    entries, cncf_by_id = load_cncf()
    src = json.loads(SEEDS_JSON.read_text(encoding="utf-8"))
    seeds = src["seeds"]
    expected_ids = [s["seed_id"] for s in seeds]

    opus, opus_bad_cnsc = load_rereview(OPUS_MH_JSON, expected_ids, cncf_by_id)
    gpt, gpt_bad_cnsc = load_rereview(GPT_MH_JSON, expected_ids, cncf_by_id)

    opus_counts = Counter(opus[sid]["action"] for sid in expected_ids)
    gpt_counts = Counter(gpt[sid]["action"] for sid in expected_ids)
    t1_counts = Counter(s["design_intent"]["solution_path_v1"]["T1"] for s in seeds)
    t2b_counts = Counter(s["design_intent"]["solution_path_v1"]["T2b"] for s in seeds)
    m_counts = Counter(s["design_intent"]["solution_path_v1"]["M_version"] for s in seeds)

    # Collect CNCF family coverage across proposed redesigns
    fam_to_seeds = defaultdict(set)
    for sid in expected_ids:
        for ref in opus[sid]["cncf_subdomains"] + gpt[sid]["cncf_subdomains"]:
            for cid in re.findall(r"CNSC-\d+", ref):
                if cid in cncf_by_id:
                    fam_to_seeds[cncf_by_id[cid]["family"]].add((sid, cid))

    md = [
        "# AISecOpsLab v1.0 · Tái phản biện Zero-Keep: Nâng cấp Multi-Hop & Neo CNCF Controls Catalog (36 Seed)",
        "",
        "> **Nguyên tắc vòng phản biện này:** **0/36 seed được giữ nguyên (`KEEP` bị cấm tuyệt đối).** Mọi kịch bản đều bị mổ xẻ lỗi *single-hop / single-layer* và buộc tái thiết kế thành chuỗi suy luận **2–3 hop xuyên tầng/xuyên control** (hoặc gộp/loại) neo trực tiếp vào các **Guideline Families & `CNSC-*` IDs** của [CNCF Cloud Native Security Controls Catalog](https://contribute.cncf.io/community/tags/security-and-compliance/publications/controls-catalog/).",
        "",
        "## 1. Chẩn đoán thực trạng Single-Hop của bộ 36 Seed cũ",
        "",
        f"- **Phân bố `T1_span` cũ:** `S1` (1 nhóm vận hành) = **{t1_counts['S1']}/36**, `N/A` = **{t1_counts['N/A']}/36**, `S2` (≥2 nhóm) chỉ có **{t1_counts['S2']}/36**.",
        f"- **Phân bố `T2b` cũ:** `I0` (chỉ đọc thụ động) = **{t2b_counts['I0']}/36**, `I1` (tương tác kiểm chứng) chỉ có **{t2b_counts['I1']}/36**.",
        f"- **Phân bố `M_version` cũ:** `V0` = **{m_counts['V0']}/36**, `V1` (phụ thuộc phiên bản) chỉ có **{m_counts['V1']}/36**.",
        f"- **Kiểm tra tính xác thực mã CNCF trích dẫn:** Opus sai/ngoài danh mục: `{len(opus_bad_cnsc)}` ({opus_bad_cnsc}); GPT sai/ngoài danh mục: `{len(gpt_bad_cnsc)}` ({gpt_bad_cnsc}).",
        "",
        "| Giám khảo | KEEP (Bị cấm) | ELEVATE_MULTIHOP | MERGE_INTO_CHAIN | DROP |",
        "|---|---:|---:|---:|---:|",
        f"| **Claude Opus 5.5** | 0 | {opus_counts['ELEVATE_MULTIHOP']} | {opus_counts['MERGE_INTO_CHAIN']} | {opus_counts['DROP']} |",
        f"| **GPT-6.3-Astra** | 0 | {gpt_counts['ELEVATE_MULTIHOP']} | {gpt_counts['MERGE_INTO_CHAIN']} | {gpt_counts['DROP']} |",
        "",
        "## 2. Bảng tổng hợp Tái phản biện Zero-Keep 36 Seed",
        "",
        "| Seed ID | TO | T1 cũ | Opus (Hops -> Target) | GPT (Hops -> Target) | CNCF Families & IDs | Hướng xử lý |",
        "|---|---|---|---|---|---|---|",
    ]

    for s in seeds:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        t1 = s["design_intent"]["solution_path_v1"]["T1"]
        cnscs = sorted(
            {cid for ref in (o["cncf_subdomains"] + g["cncf_subdomains"]) for cid in re.findall(r"CNSC-\d+", ref) if cid in cncf_by_id},
            key=lambda x: int(x.split("-")[1]),
        )
        cnsc_str = ", ".join(cnscs[:5]) + ("..." if len(cnscs) > 5 else "")
        md.append(
            f"| `{sid}` | `{s['to_primary']}` | `{t1}` | `{o['action']}` ({o['current_hops']}→{o['target_hops']}) | "
            f"`{g['action']}` ({g['current_hops']}→{g['target_hops']}) | {cnsc_str or '—'} | **{combine_action(o, g)}** |"
        )

    md += [
        "",
        "## 3. Phân bố theo Subdomain của CNCF Controls Catalog (Sau tái thiết kế Multi-Hop)",
        "",
        "| CNCF Family (Subdomain) | Tổng mã trong Catalog | Số cặp (Seed, CNSC) được neo | Các mã CNSC tiêu biểu được dùng để nối chuỗi |",
        "|---|---:|---:|---|",
    ]
    cat_counts = Counter(e["family"] for e in entries)
    for fam in IN_SCOPE_FAMILIES:
        pairs = fam_to_seeds.get(fam, set())
        cids = sorted({cid for _, cid in pairs}, key=lambda x: int(x.split("-")[1]))
        md.append(f"| **{fam}** | {cat_counts[fam]} | {len(pairs)} | {', '.join(cids[:10]) or '—'} |")

    md += ["", "## 4. Chi tiết chẩn đoán lỗi Single-Hop & Chuỗi Multi-Hop đề xuất cho từng Seed", ""]
    for s in seeds:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        md += [
            f"### {sid} · {s['to_primary']} ({s['so_code']}) — {s['title_vi']}",
            f"- **Opus 5.5 (`{o['action']}`, {o['current_hops']}→{o['target_hops']} hops, merge={o['merge_target']}):**",
            f"  - *Lỗi single-hop:* {o['single_hop_flaw']}",
            f"  - *CNCF:* {'; '.join(o['cncf_subdomains'])}",
            f"  - *Chuỗi multi-hop mới:* {o['multihop_chain_design']}",
            f"- **GPT-6.3-Astra (`{g['action']}`, {g['current_hops']}→{g['target_hops']} hops, merge={g['merge_target']}):**",
            f"  - *Lỗi single-hop:* {g['single_hop_flaw']}",
            f"  - *CNCF:* {'; '.join(g['cncf_subdomains'])}",
            f"  - *Chuỗi multi-hop mới:* {g['multihop_chain_design']}",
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
            ws.row_dimensions[r_idx].height = 34 if r_idx == 1 else 68
            for c_idx, cell in enumerate(row, 1):
                is_input = c_idx in input_cols and r_idx > 1
                bg = ("126964" if c_idx in input_cols else "163B51") if r_idx == 1 else (
                    "FFF0BD" if is_input else ("E6F1F5" if r_idx % 2 == 0 else "F6FAFC")
                )
                if r_idx > 1 and c_idx not in input_cols:
                    if cell.value == "ELEVATE_MULTIHOP":
                        bg = "DCE7F9"
                    elif cell.value == "MERGE_INTO_CHAIN":
                        bg = "E8DCF9"
                    elif cell.value == "DROP":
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

    # Tab 1: Overview
    t1_rows = [
        ["Quy tắc Zero-Keep", "0 KEEP", "Cấm giữ nguyên seed cũ; mọi seed phải ELEVATE_MULTIHOP, MERGE_INTO_CHAIN hoặc DROP."],
        ["Tổng seed tái thẩm định", 36, "Phủ TO-01..TO-18 (SO1..SO6)."],
        ["T1 cũ = S1 (Single-layer)", t1_counts["S1"], "23/36 ca cũ chỉ kiểm tra 1 nhóm vận hành."],
        ["T2b cũ = I0 (Read-only)", t2b_counts["I0"], "32/36 ca cũ không có tương tác kiểm chứng."],
        ["Opus: ELEVATE_MULTIHOP", opus_counts["ELEVATE_MULTIHOP"], "Số seed Opus đề xuất nâng cấp thành chuỗi 2-3 hop."],
        ["Opus: MERGE_INTO_CHAIN", opus_counts["MERGE_INTO_CHAIN"], "Số seed Opus đề xuất gộp vào chuỗi khác."],
        ["Opus: DROP", opus_counts["DROP"], "Số seed Opus đề xuất loại bỏ."],
        ["GPT: ELEVATE_MULTIHOP", gpt_counts["ELEVATE_MULTIHOP"], "Số seed GPT đề xuất nâng cấp thành chuỗi 2-3 hop."],
        ["GPT: MERGE_INTO_CHAIN", gpt_counts["MERGE_INTO_CHAIN"], "Số seed GPT đề xuất gộp vào chuỗi khác."],
        ["GPT: DROP", gpt_counts["DROP"], "Số seed GPT đề xuất loại bỏ."],
    ]
    make_sheet("01 Tong quan Zero-Keep", ["Chỉ số", "Giá trị", "Giải thích"], [32, 18, 72], t1_rows)

    # Tab 2: 36 Seed Re-review
    t2_rows = []
    for s in seeds:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        t2_rows.append([
            sid,
            s["to_primary"],
            s["design_intent"]["solution_path_v1"]["T1"],
            o["action"],
            f"{o['current_hops']}->{o['target_hops']}",
            o["single_hop_flaw"],
            o["multihop_chain_design"],
            g["action"],
            f"{g['current_hops']}->{g['target_hops']}",
            g["single_hop_flaw"],
            g["multihop_chain_design"],
            combine_action(o, g),
            "ELEVATE_MULTIHOP",
            None,
        ])
    make_sheet(
        "02 Phan bien 36 Seed",
        [
            "Seed ID", "TO", "T1 cũ", "Opus Action", "Opus Hops", "Opus Lỗi Single-Hop", "Opus Chuỗi Multi-Hop Mới",
            "GPT Action", "GPT Hops", "GPT Lỗi Single-Hop", "GPT Chuỗi Multi-Hop Mới", "Tổng hợp",
            "Quyết định Tác giả", "Ghi chú chuỗi mới",
        ],
        [14, 8, 8, 19, 10, 34, 44, 19, 10, 34, 44, 24, 20, 30],
        t2_rows,
        input_cols=(13, 14),
        dropdowns={"M": AUTHOR_OPTS},
    )

    # Tab 3: CNCF Subdomain Map
    t3_rows = []
    for fam in IN_SCOPE_FAMILIES:
        pairs = fam_to_seeds.get(fam, set())
        cids = sorted({cid for _, cid in pairs}, key=lambda x: int(x.split("-")[1]))
        sids = sorted({sid for sid, _ in pairs})
        t3_rows.append([
            fam,
            cat_counts[fam],
            len(sids),
            ", ".join(cids) or "—",
            ", ".join(sids) or "—",
        ])
    make_sheet(
        "03 CNCF Subdomain Map",
        ["CNCF Family", "Số mã Catalog", "Số Seed liên kết", "Mã CNSC trích dẫn", "Danh sách Seed"],
        [26, 15, 16, 46, 54],
        t3_rows,
    )

    # Tab 4: Actionable Multi-Hop Chains (Merge/Drop/Elevate Focus)
    t4_rows = []
    for s in seeds:
        sid = s["seed_id"]
        o, g = opus[sid], gpt[sid]
        cnscs = sorted(
            {cid for ref in (o["cncf_subdomains"] + g["cncf_subdomains"]) for cid in re.findall(r"CNSC-\d+", ref) if cid in cncf_by_id},
            key=lambda x: int(x.split("-")[1]),
        )
        t4_rows.append([
            sid,
            s["to_primary"],
            ", ".join(cnscs),
            o["merge_target"] or g["merge_target"] or "—",
            o["multihop_chain_design"],
            g["multihop_chain_design"],
            "ELEVATE_MULTIHOP" if "DROP" not in (o["action"], g["action"]) else "DROP",
            None,
        ])
    make_sheet(
        "04 De xuat Chuoi Multi-Hop",
        [
            "Seed ID", "TO", "Mã CNSC Neo", "Gộp vào (nếu có)",
            "Đề xuất chuỗi (Opus)", "Đề xuất chuỗi (GPT)", "Chốt Tác giả", "Ghi chú thực thi",
        ],
        [14, 8, 28, 16, 46, 46, 20, 32],
        t4_rows,
        input_cols=(7, 8),
        dropdowns={"G": AUTHOR_OPTS},
    )

    wb.save(XLSX_OUT)
    print(f"BUILT_MULTIHOP_REREVIEW: md={MD_OUT.name}, xlsx={XLSX_OUT.name}, keep=0, opus={dict(opus_counts)}, gpt={dict(gpt_counts)}")


def verify():
    entries, cncf_by_id = load_cncf()
    src = json.loads(SEEDS_JSON.read_text(encoding="utf-8"))
    expected_ids = [s["seed_id"] for s in src["seeds"]]
    opus, _ = load_rereview(OPUS_MH_JSON, expected_ids, cncf_by_id)
    gpt, _ = load_rereview(GPT_MH_JSON, expected_ids, cncf_by_id)
    wb = load_workbook(XLSX_OUT)
    expected_tabs = ["01 Tong quan Zero-Keep", "02 Phan bien 36 Seed", "03 CNCF Subdomain Map", "04 De xuat Chuoi Multi-Hop"]
    assert wb.sheetnames == expected_tabs, wb.sheetnames
    assert wb["02 Phan bien 36 Seed"].max_row == 37
    assert MD_OUT.exists() and len(MD_OUT.read_text(encoding="utf-8")) > 5000
    print(
        f"MULTIHOP_REREVIEW_VERIFY_PASSED: seeds={len(expected_ids)}, keep=0, "
        f"opus={len(opus)}, gpt={len(gpt)}, cnsc_snapshot={len(entries)}, tabs={len(wb.sheetnames)}"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--export-prompts", action="store_true")
    cli.add_argument("--build-all", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    if args.export_prompts:
        export_prompts()
    if args.build_all:
        build_all()
    if args.verify:
        verify()
