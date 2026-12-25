#!/usr/bin/env python3
"""Programmatic CVE & Advisory Verification Script for AISecOpsLab v2.0.

Queries official primary sources:
1. Kubernetes Official CVE Feed (index.json)
2. CVE Program / MITRE AWG API (cveawg.mitre.org/api/cve/<ID>)
3. GitHub Security Advisories API (api.github.com/advisories?cve_id=<ID>)
4. NVD API v2.0 (services.nvd.nist.gov/rest/json/cves/2.0?cveId=<ID>) fallback

Caches compact verified metadata per CVE in raw_api_cache/<CVE_ID>.json.
"""

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import requests

BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "raw_api_cache"
K8S_FEED_PATH = CACHE_DIR / "_k8s_official_cve_feed.json"
CATALOG_PATH = BASE_DIR / "cve_catalog_verified.json"

CANDIDATE_CVES: Dict[str, List[str]] = {
    "ORCH": [
        "CVE-2023-2250",      # OCM bind/escalate privilege chaining
        "CVE-2021-25740",     # EndpointSlice / NetworkPolicy bypass
        "CVE-2024-3177",      # Mountable secrets bypass via envFrom
        "CVE-2022-3172",      # Aggregated apiserver redirect
        "CVE-2018-1002105",   # API server proxy privilege escalation
        "CVE-2020-8559",      # API server redirect to node proxy exec
        "CVE-2023-2728",      # ServiceAccountTokenNodeBinding / ImagePullSecrets bypass
        "CVE-2023-2727",      # ImagePolicyWebhook bypass via ephemeral containers
        "CVE-2024-10220",     # gitRepo volume arbitrary command execution
        "CVE-2023-5528",      # Windows/kubelet local volume command injection
        "CVE-2025-1767",      # gitRepo / subpath or kubelet
        "CVE-2021-25735",     # ValidatingAdmissionWebhook node update bypass
        "CVE-2022-3294",      # Node proxy address validation
    ],
    "ENGINE": [
        "CVE-2024-21626",     # runc leaked fd WORKDIR escape
        "CVE-2019-5736",      # runc /proc/self/exe overwrite
        "CVE-2020-15257",     # containerd-shim abstract unix socket
        "CVE-2024-41110",     # Docker Engine AuthZ plugin bypass
        "CVE-2022-0811",      # CRI-O sysctl kernel parameter injection
        "CVE-2023-25153",     # containerd OCI image unpack / permissions
        "CVE-2023-25173",     # containerd supplementary groups
        "CVE-2024-40635",     # containerd 32-bit UID/GID overflow
        "CVE-2024-25621",     # containerd overly broad directory permissions
        "CVE-2024-23651",     # BuildKit mount cache race
        "CVE-2024-23652",     # BuildKit arbitrary file deletion
        "CVE-2025-31133",     # runc maskedPaths / symlink race
        "CVE-2025-52565",     # runc /dev/console mount race
        "CVE-2025-52881",     # runc procfs write redirect
    ],
    "NET": [
        "CVE-2020-8554",      # ExternalIPs MitM
        "CVE-2020-8558",      # kube-proxy localhost boundary bypass
        "CVE-2021-25737",     # EndpointSlice validation
        "CVE-2024-42488",     # Cilium node label race -> ClusterwideNetworkPolicy bypass
        "CVE-2024-28248",     # Cilium intermittent HTTP L7 policy bypass
        "CVE-2024-28249",     # Cilium IPsec encryption bypass
        "CVE-2024-25630",     # Cilium WireGuard unencrypted ingress/health
        "CVE-2023-41332",     # Cilium annotation DoS
        "CVE-2023-34242",     # Cilium Gateway API ReferenceGrant cross-ns leak
        "CVE-2024-33522",     # Calico CNI install binary SUID LPE
        "CVE-2023-30464",     # CoreDNS DNS cache poisoning
        "CVE-2021-25738",     # kube-proxy / netfilter
    ],
    "MESH": [
        "CVE-2025-1974",      # ingress-nginx IngressNightmare admission webhook RCE
        "CVE-2021-25742",     # ingress-nginx snippet annotation secret access
        "CVE-2023-5043",      # ingress-nginx annotation injection
        "CVE-2023-5044",      # ingress-nginx annotation injection
        "CVE-2021-31920",     # Envoy/Istio HTTP path normalization RBAC bypass
        "CVE-2022-21654",     # Envoy TLS subjectAltName verification bypass
        "CVE-2022-29225",     # Envoy decompression DoS
        "CVE-2023-35945",     # Envoy HTTP/2 RST_STREAM/GOAWAY memory leak DoS
        "CVE-2020-8661",      # Envoy / Istio header/route bypass
        "CVE-2023-27488",     # Envoy / Istio
        "CVE-2024-4504",      # ingress-nginx or Envoy
    ],
    "STORAGE": [
        "CVE-2021-25741",     # kubelet subpath symlink host fs access
        "CVE-2017-1002101",   # kubelet subPath symlink mount
        "CVE-2021-25749",     # kubelet runAsNonRoot / volume
        "CVE-2022-23648",     # containerd read-only image volume escape
        "CVE-2025-62878",     # Rancher local-path-provisioner pathPattern traversal
        "CVE-2026-3864",      # Kubernetes CSI driver NFS subDir path traversal
        "CVE-2026-3865",      # Kubernetes CSI driver SMB subDir path traversal
        "CVE-2025-30156",     # Ceph/Rook CephX auth bypass
        "CVE-2019-11255",     # kubernetes-csi sidecars volume manipulation
        "CVE-2021-36779",     # Longhorn replica/access control
        "CVE-2023-44487",     # skip or check
        "CVE-2021-25746",     # kubelet / volume
    ],
    "IMAGE": [
        "CVE-2019-16097",     # Harbor privilege escalation
        "CVE-2024-22278",     # Harbor project maintainer privilege check failure
        "CVE-2023-20902",     # Harbor jobservice timing attack
        "CVE-2023-2253",      # Docker Distribution / Registry catalog DoS
        "CVE-2024-48921",     # Kyverno ClusterPolicy bypass via PolicyException
        "CVE-2023-34091",     # Kyverno deletionTimestamp policy bypass
        "CVE-2022-24348",     # ArgoCD Helm chart path traversal
        "CVE-2024-31989",     # ArgoCD Redis cache poisoning
        "CVE-2024-25620",     # Helm chart symlink/path
        "CVE-2022-31030",     # ArgoCD / Helm
        "CVE-2023-47630",     # Kyverno / Sigstore
    ],
    "HOST": [
        "CVE-2022-0847",      # Dirty Pipe
        "CVE-2022-0185",      # fsconfig heap overflow in userns
        "CVE-2022-0492",      # cgroups v1 release_agent container escape
        "CVE-2023-0386",      # OverlayFS setuid copy-up
        "CVE-2023-32233",     # nf_tables UAF in userns
        "CVE-2024-1086",      # nf_tables double-free in userns
        "CVE-2021-22555",     # netfilter heap OOB write
        "CVE-2022-2588",      # route4 UAF
        "CVE-2023-2640",      # GameOver(lay) Ubuntu OverlayFS
        "CVE-2023-20593",     # hardware (excluded test or keep kernel)
        "CVE-2021-3493",      # Ubuntu OverlayFS unprivileged userns
    ],
}


def load_k8s_feed(session: requests.Session) -> Dict[str, dict]:
    if K8S_FEED_PATH.exists():
        data = json.loads(K8S_FEED_PATH.read_text(encoding="utf-8"))
    else:
        r = session.get(
            "https://kubernetes.io/docs/reference/issues-security/official-cve-feed/index.json",
            timeout=20,
        )
        r.raise_for_status()
        data = r.json()
        K8S_FEED_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    by_id = {}
    for item in data.get("items", []):
        cid = item.get("id")
        if cid:
            by_id[cid] = item
    return by_id


def fetch_cve_org(session: requests.Session, cve_id: str) -> Optional[dict]:
    try:
        r = session.get(f"https://cveawg.mitre.org/api/cve/{cve_id}", timeout=12)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def fetch_ghsa(session: requests.Session, cve_id: str) -> Optional[list]:
    try:
        r = session.get(
            f"https://api.github.com/advisories?cve_id={cve_id}",
            timeout=12,
            headers={"Accept": "application/vnd.github+json"},
        )
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list) and len(data) > 0:
                return data
    except Exception:
        pass
    return None


def fetch_nvd(session: requests.Session, cve_id: str) -> Optional[dict]:
    try:
        r = session.get(
            f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={cve_id}",
            timeout=15,
        )
        if r.status_code == 200:
            data = r.json()
            vulns = data.get("vulnerabilities", [])
            if vulns:
                return vulns[0].get("cve")
    except Exception:
        pass
    return None


def extract_compact_record(
    cve_id: str,
    domain: str,
    k8s_item: Optional[dict],
    cve_org: Optional[dict],
    ghsa_list: Optional[list],
    nvd_item: Optional[dict],
) -> dict:
    sources = []
    descriptions = []
    products = []
    references = []
    severity = "Unknown"

    if k8s_item:
        sources.append({"type": "kubernetes_official_feed", "url": k8s_item.get("url", "")})
        if k8s_item.get("content_text"):
            descriptions.append(k8s_item["content_text"][:1000])
        if k8s_item.get("title"):
            products.append(k8s_item["title"][:200])

    if cve_org:
        sources.append({"type": "cve_org_v5", "url": f"https://www.cve.org/CVERecord?id={cve_id}"})
        cna = cve_org.get("containers", {}).get("cna", {})
        for d in cna.get("descriptions", []):
            if d.get("lang", "").startswith("en") and d.get("value"):
                descriptions.append(d["value"][:1200])
                break
        for aff in cna.get("affected", []):
            prod = aff.get("product") or aff.get("packageName") or ""
            vend = aff.get("vendor") or ""
            vers = [
                f"{v.get('version', '')} (status={v.get('status', '')}, lt={v.get('lessThan', '')}, lte={v.get('lessThanOrEqual', '')})"
                for v in aff.get("versions", [])[:6]
            ]
            products.append({"vendor": vend, "product": prod, "versions": vers})
        for ref in cna.get("references", [])[:6]:
            if ref.get("url"):
                references.append(ref["url"])
        for m in cna.get("metrics", []):
            for k in ("cvssV3_1", "cvssV3_0", "cvssV4_0"):
                if k in m and m[k].get("baseSeverity"):
                    severity = m[k]["baseSeverity"].title()
                    break

    if ghsa_list:
        g = ghsa_list[0]
        sources.append({"type": "github_advisory", "url": g.get("html_url", "")})
        if g.get("summary") and not descriptions:
            descriptions.append(g["summary"][:800])
        if g.get("severity") and severity == "Unknown":
            severity = g["severity"].title()
        for v in g.get("vulnerabilities", [])[:4]:
            pkg = v.get("package", {})
            products.append({
                "ecosystem": pkg.get("ecosystem"),
                "name": pkg.get("name"),
                "vulnerable_version_range": v.get("vulnerable_version_range"),
                "first_patched_version": v.get("first_patched_version"),
            })

    if nvd_item:
        sources.append({"type": "nvd_v2", "url": f"https://nvd.nist.gov/vuln/detail/{cve_id}"})
        for d in nvd_item.get("descriptions", []):
            if d.get("lang") == "en" and d.get("value"):
                descriptions.append(d["value"][:1200])
                break
        metrics = nvd_item.get("metrics", {})
        for key in ("cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
            arr = metrics.get(key, [])
            if arr:
                sev = arr[0].get("cvssData", {}).get("baseSeverity") or arr[0].get("baseSeverity")
                if sev and severity == "Unknown":
                    severity = sev.title()
                break

    verified = len(sources) > 0 and len(descriptions) > 0
    return {
        "cve_id": cve_id,
        "candidate_domain": domain,
        "verified": verified,
        "severity_tier": severity,
        "sources": sources,
        "descriptions": descriptions[:2],
        "affected_products": products[:5],
        "references": references[:6],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-cache", action="store_true", help="Check existing cache and catalog integrity only")
    args = parser.parse_args()

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if args.check_cache:
        if not CATALOG_PATH.exists():
            print(f"ERROR: {CATALOG_PATH} not found")
            return 1
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        cves = catalog.get("cves", [])
        missing = []
        unverified = []
        for entry in cves:
            cid = entry["cve_id"]
            cpath = CACHE_DIR / f"{cid}.json"
            if not cpath.exists():
                missing.append(cid)
                continue
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if not cached.get("verified"):
                unverified.append(cid)
        print(f"Catalog CVEs: {len(cves)} | Missing cache: {len(missing)} | Unverified: {len(unverified)}")
        if missing or unverified:
            print("Missing:", missing, "Unverified:", unverified)
            return 1
        print("CACHE CHECK PASSED: 100% of catalog CVEs matched to verified API cache files.")
        return 0

    session = requests.Session()
    session.headers.update({"User-Agent": "aisecopslab-cve-research/2.0"})

    print("Loading Kubernetes official CVE feed...")
    k8s_feed = load_k8s_feed(session)
    print(f"Loaded {len(k8s_feed)} K8s official CVEs.")

    summary = {"verified": 0, "failed": []}
    for domain, cve_ids in CANDIDATE_CVES.items():
        for cid in cve_ids:
            out_path = CACHE_DIR / f"{cid}.json"
            if out_path.exists():
                rec = json.loads(out_path.read_text(encoding="utf-8"))
                if rec.get("verified"):
                    summary["verified"] += 1
                    continue

            k8s_item = k8s_feed.get(cid)
            cve_org = fetch_cve_org(session, cid)
            ghsa_list = fetch_ghsa(session, cid)
            nvd_item = None
            if not cve_org and not ghsa_list and not k8s_item:
                time.sleep(6.2)
                nvd_item = fetch_nvd(session, cid)
            rec = extract_compact_record(cid, domain, k8s_item, cve_org, ghsa_list, nvd_item)
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
            if rec["verified"]:
                summary["verified"] += 1
                print(f"[OK] {domain:7s} {cid:16s} sev={rec['severity_tier']} sources={len(rec['sources'])}")
            else:
                summary["failed"].append((domain, cid))
                print(f"[FAIL] {domain:7s} {cid}")
            time.sleep(0.15)

    print(f"\nDone. Verified: {summary['verified']}, Failed: {len(summary['failed'])}")
    if summary["failed"]:
        print("Failed list:", summary["failed"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
