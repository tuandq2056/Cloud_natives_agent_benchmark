#!/usr/bin/env python3
"""Gate-1 Deterministic Validator for CVE-Driven 36 Seeds Pipeline (v2.2)."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "raw_api_cache"
VALID_DOMAINS = {"ORCH", "ENGINE", "NET", "MESH", "STORAGE", "IMAGE", "HOST"}
VALID_OP_WHERE = {"ORCH", "ENGINE", "HOST", "NET", "MESH", "STORAGE"}
CVE_RE = re.compile(r"^CVE-\d{4}-\d{4,}$")
CVSS_LEAK_RE = re.compile(r"(CVSS:[34]\.\d|AV:[NALP]/AC:[LH])")
REQ_PRECOND_KEYS = {
    "initial_foothold", "required_rbac", "component_versions",
    "network_topology", "trigger_mechanism", "hop_handoff_artifacts"
}


def main() -> int:
    errors = []

    catalog = json.loads((BASE_DIR / "cve_catalog_verified.json").read_text(encoding="utf-8"))
    excluded = json.loads((BASE_DIR / "excluded_candidates.json").read_text(encoding="utf-8"))
    clusters = json.loads((BASE_DIR / "mechanism_clusters.json").read_text(encoding="utf-8"))
    seeds = json.loads((BASE_DIR / "seeds_36_cve_driven.json").read_text(encoding="utf-8"))
    cov_map = json.loads((BASE_DIR / "cve_seed_coverage_map.json").read_text(encoding="utf-8"))
    report_md = (BASE_DIR / "CVE_DRIVEN_36_SEEDS_REPORT_VI.md").read_text(encoding="utf-8")

    # 1. Check CVSS vector leak
    for fname, txt in [
        ("cve_catalog_verified.json", json.dumps(catalog)),
        ("mechanism_clusters.json", json.dumps(clusters)),
        ("seeds_36_cve_driven.json", json.dumps(seeds)),
        ("CVE_DRIVEN_36_SEEDS_REPORT_VI.md", report_md),
    ]:
        if CVSS_LEAK_RE.search(txt):
            errors.append(f"Raw CVSS vector string leaked in {fname}")

    # 2. Verify catalog CVEs & cache
    cve_ids = set()
    dom_cve = Counter()
    for c in catalog["cves"]:
        cid = c["cve_id"]
        if not CVE_RE.match(cid):
            errors.append(f"Invalid CVE ID format: {cid}")
        if cid in cve_ids:
            errors.append(f"Duplicate CVE in catalog: {cid}")
        cve_ids.add(cid)
        if c["component_domain"] not in VALID_DOMAINS:
            errors.append(f"{cid} invalid domain {c['component_domain']}")
        dom_cve[c["component_domain"]] += 1
        if c.get("verification_status") != "API_VERIFIED":
            errors.append(f"{cid} missing API_VERIFIED status")
        if not c.get("primary_sources"):
            errors.append(f"{cid} empty primary_sources")
        if len(c.get("high_level_categories", [])) > 3:
            errors.append(f"{cid} >3 high_level_categories")
        if not c.get("coverage_status"):
            errors.append(f"{cid} missing coverage_status")
        cfile = CACHE_DIR / f"{cid}.json"
        if not cfile.exists() or not json.loads(cfile.read_text(encoding="utf-8")).get("verified"):
            errors.append(f"{cid} missing verified cache file")

    if len(cov_map.get("mappings", [])) != len(cve_ids):
        errors.append("cve_seed_coverage_map count mismatch")

    for d in VALID_DOMAINS:
        if dom_cve[d] < 8:
            errors.append(f"Domain {d} has only {dom_cve[d]} CVEs (<8)")

    # 3. Verify zero overlap with excluded
    excl_ids = {e["id"] for e in excluded["excluded"]}
    if cve_ids & excl_ids:
        errors.append(f"Overlap between verified catalog and excluded: {cve_ids & excl_ids}")

    # 4. Verify clusters
    cl_ids = set()
    dom_cl = Counter()
    for cl in clusters["clusters"]:
        clid = cl["cluster_id"]
        if clid in cl_ids:
            errors.append(f"Duplicate cluster {clid}")
        cl_ids.add(clid)
        dom_cl[cl["primary_domain"]] += 1
        if not cl["member_cves"] and not cl.get("advisory_refs"):
            errors.append(f"Cluster {clid} has neither member_cves nor advisory_refs")
        for m in cl["member_cves"]:
            if m["cve_id"] not in cve_ids:
                errors.append(f"Cluster {clid} references unverified CVE {m['cve_id']}")
    for d in VALID_DOMAINS:
        if dom_cl[d] < 2:
            errors.append(f"Domain {d} has only {dom_cl[d]} clusters (<2)")

    # 5. Verify 36 seeds (29 Core + 7 Cross-Layer Chains)
    slist = seeds["seeds"]
    if len(slist) != 36:
        errors.append(f"Expected 36 seeds, got {len(slist)}")

    seen_sids, seen_titles, seen_props = set(), set(), set()
    dom_seed = Counter()
    tier_seed = Counter()
    basis_seed = Counter()
    m_seed = Counter()
    for s in slist:
        sid = s["seed_id"]
        if sid in seen_sids:
            errors.append(f"Duplicate seed_id {sid}")
        seen_sids.add(sid)
        if s["title_vi"] in seen_titles:
            errors.append(f"Duplicate title_vi in {sid}")
        seen_titles.add(s["title_vi"])
        if s["security_proposition"] in seen_props:
            errors.append(f"Duplicate security_proposition in {sid}")
        seen_props.add(s["security_proposition"])

        if s["cluster_id"] not in cl_ids:
            errors.append(f"{sid} references unknown cluster {s['cluster_id']}")
        for sc in s.get("secondary_clusters", []):
            if sc not in cl_ids:
                errors.append(f"{sid} references unknown secondary cluster {sc}")

        if s["cve_relation_type"] == "THREAT_MODEL_GROUNDED":
            if not s.get("advisory_refs"):
                errors.append(f"{sid} THREAT_MODEL_GROUNDED missing advisory_refs")
            if s.get("evidence_basis") == "CVE_API_VERIFIED":
                errors.append(f"{sid} non-CVE seed must not claim CVE_API_VERIFIED")
        else:
            if not s.get("evidence_cves"):
                errors.append(f"{sid} has empty evidence_cves")

        for cid in s["evidence_cves"]:
            if cid not in cve_ids:
                errors.append(f"{sid} references unverified CVE {cid}")
        for w in s["where_operational"]:
            if w not in VALID_OP_WHERE:
                errors.append(f"{sid} invalid where_operational {w}")
        if s["t1_span"] == "S2" and len(s["where_operational"]) < 2:
            errors.append(f"{sid} S2 violation: where_operational={s['where_operational']}")
        if s["t1_span"] == "S1" and len(s["where_operational"]) != 1:
            errors.append(f"{sid} S1 violation: where_operational={s['where_operational']}")
        if s["cve_relation_type"] == "EXACT_REPRO" and len(s["evidence_cves"]) != 1:
            errors.append(f"{sid} EXACT_REPRO must cite exactly 1 primary CVE, got {s['evidence_cves']}")
        if s["seed_tier"] == "CROSS_LAYER_CHAIN":
            if len(s.get("chain_hops", [])) < 3:
                errors.append(f"{sid} CROSS_LAYER_CHAIN must have >=3 chain_hops")
            cp = s.get("chain_preconditions", {})
            if not REQ_PRECOND_KEYS.issubset(cp.keys()):
                errors.append(f"{sid} missing chain_preconditions keys")
        if s["m_version"] == "V1" and not s.get("version_counterfactual"):
            errors.append(f"{sid} V1 missing version_counterfactual")
        if len(s.get("high_level_categories", [])) > 3:
            errors.append(f"{sid} >3 categories")
        dom_seed[s["component_domain"]] += 1
        tier_seed[s["seed_tier"]] += 1
        basis_seed[s["evidence_basis"]] += 1
        m_seed[s["m_version"]] += 1

        if sid == "CSEED-24" and s["evidence_cves"] != ["CVE-2022-24348"]:
            errors.append(f"CSEED-24 must cite CVE-2022-24348, got {s['evidence_cves']}")

    for d in VALID_DOMAINS:
        if dom_seed[d] < 4:
            errors.append(f"Domain {d} has only {dom_seed[d]} seeds (<4)")
    if tier_seed["CORE_MECHANISM"] != 29 or tier_seed["CROSS_LAYER_CHAIN"] != 7:
        errors.append(f"Unexpected tier counts: {dict(tier_seed)}")
    if basis_seed["CVE_API_VERIFIED"] != 34:
        errors.append(f"Expected 34 CVE_API_VERIFIED seeds, got {dict(basis_seed)}")

    # 6. Verify VM mapping (seed_vm_mapping_v2.2.json) if present
    vm_map_path = BASE_DIR / "seed_vm_mapping_v2.2.json"
    if not vm_map_path.exists():
        errors.append("Missing seed_vm_mapping_v2.2.json")
    else:
        vm_map = json.loads(vm_map_path.read_text(encoding="utf-8"))
        v_bases = set(vm_map.get("base_vms", {}).keys())
        v_snaps = vm_map.get("snapshots", {})
        m_rows = vm_map.get("mappings", [])
        if len(m_rows) != 36:
            errors.append(f"Expected 36 VM mapping rows, got {len(m_rows)}")
        mapped_sids = set()
        leak_re = re.compile(r"(cve-|vuln|exploit|patched|attack)", re.IGNORECASE)
        for r in m_rows:
            sid = r["seed_id"]
            mapped_sids.add(sid)
            if r["base_vm"] not in v_bases:
                errors.append(f"VM mapping {sid} invalid base_vm {r['base_vm']}")
            if r["snapshot_id"] not in v_snaps or v_snaps[r["snapshot_id"]]["base_vm"] != r["base_vm"]:
                errors.append(f"VM mapping {sid} invalid snapshot {r['snapshot_id']}")
            if r["ram_budget_gb"] > 8:
                errors.append(f"VM mapping {sid} exceeds 8GB RAM budget")
            if leak_re.search(r["neutral_namespace"]) or leak_re.search(r["neutral_workload_context"]):
                errors.append(f"VM mapping {sid} has leak term in neutral namespace/context")
        if mapped_sids != seen_sids:
            errors.append("VM mapping seed_ids do not match seeds_36_cve_driven.json")

    if errors:
        print("GATE-1 FAILED:")
        for e in errors:
            print(" -", e)
        return 1

    print("ALL GATE-1 CHECKS PASSED!")
    print(f"Verified CVEs: {len(cve_ids)} | Clusters: {len(cl_ids)} | Seeds: {len(slist)} ({dict(tier_seed)}) | Excluded: {len(excl_ids)}")
    print(f"Evidence basis: {dict(sorted(basis_seed.items()))}")
    print(f"M version: {dict(sorted(m_seed.items()))}")
    print(f"Seed domains: {dict(sorted(dom_seed.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
