#!/usr/bin/env python3
"""Extract the EGFR demo slice (24 representative studies) from the private atlas.

Reads ~/workspace/nsclc-atlas-full/atlas.json and writes demo/data.json with
public fields only: no internal notes, no internal source IDs, no cohort/arm IDs.
Every hazard ratio is copied verbatim from the results table.
"""
import json, re
from pathlib import Path

ATLAS = Path.home() / "workspace/nsclc-atlas-full/atlas.json"
OUT = Path(__file__).resolve().parent.parent / "demo" / "data.json"

# (study name, demo setting) — representative EGFR subset, see README demo section
SELECTION = [
    ("FLAURA", "Advanced, first-line"), ("FLAURA2", "Advanced, first-line"),
    ("MARIPOSA", "Advanced, first-line"), ("AENEAS", "Advanced, first-line"),
    ("RELAY", "Advanced, first-line"), ("ARCHER 1050", "Advanced, first-line"),
    ("FURLONG", "Advanced, first-line"),
    ("PAPILLON", "Advanced, first-line (exon 20 insertion)"),
    ("WU-KONG28", "Advanced, first-line (exon 20 insertion)"),
    ("MARIPOSA-2", "Advanced, post-osimertinib"), ("HERTHENA-Lung01", "Advanced, post-TKI"),
    ("SACHI", "Advanced, post-TKI"), ("HARMONi-A", "Advanced, post-TKI"),
    ("COMPEL", "Advanced, post-TKI"), ("EVOKE-01", "Advanced, post-TKI"),
    ("ADAURA", "Perioperative / consolidation"), ("EVIDENCE", "Perioperative / consolidation"),
    ("LAURA", "Perioperative / consolidation"),
    ("TROPION-Lung14", "Pipeline (recruiting)"), ("HS-20117-301", "Pipeline (recruiting)"),
    ("BL-B01D1-308", "Pipeline (recruiting)"), ("SYS6010-011", "Pipeline (recruiting)"),
    ("ALPACCA", "Pipeline (recruiting)"), ("SOLARA / BH-30643", "Pipeline (recruiting)"),
]

VARIANT_AGG = {  # raw variantGroup -> aggregated demo label
    "common": "Common (Ex19del/L858R)", "common_sensitizing": "Common (Ex19del/L858R)",
    "classical": "Common (Ex19del/L858R)", "EGFR-sensitive": "EGFR-sensitive (other labels)",
    "EGFR-activating": "EGFR-sensitive (other labels)", "sensitizing_egfr": "EGFR-sensitive (other labels)",
    "exon20ins": "Exon 20 insertion", "uncommon": "Uncommon / PACC", "PACC": "Uncommon / PACC",
    "C797S": "C797S (resistance)", "T790M": "T790M (resistance)",
    "mutation_mixed": "Mixed EGFR mutations", "mixed_egfr": "Mixed EGFR mutations",
    "EGFR-mutated": "EGFR-mutated (unspecified)", "unknown": "Not specified",
}
LINE_LABEL = {"1L": "1L", "2L": "2L", "2L+": "2L+", "3L+": "3L+", "mixed": "Mixed lines",
              "not_applicable": "Perioperative / consolidation", "unknown": "Not specified"}
OVERALL_HINTS = ("总体", "ITT", "FAS", "full analysis", "随机人群", "预设主要", "预设正式")
SUBGROUP_HINTS = ("亚组", "脑转移", "MRD", "男性", "女性", "年龄", "吸烟", "亚裔", "Ex19del", "L858R", "中国队列", "PD-L1", "鳞癌")
JOURNALS = ["NEJM", "New England Journal", "Lancet", "Annals of Oncology", "JCO",
            "Journal of Clinical Oncology", "JAMA", "Nature Medicine", "ESMO", "ASCO",
            "WCLC", "AACR", "ClinicalTrials.gov"]

def source_type(src, report_date):
    title = (src or {}).get("title", "")
    year = (report_date or (src or {}).get("publicationDate") or "")[:4]
    for j in JOURNALS:
        if j.lower() in title.lower():
            name = {"New England Journal": "NEJM", "Journal of Clinical Oncology": "JCO"}.get(j, j)
            return f"{name} {year}".strip()
    t = (src or {}).get("type", "")
    label = {"publication": "Journal publication", "conference": "Conference presentation",
             "registry": "Trial registry", "regulatory": "Regulatory document",
             "sponsor": "Sponsor disclosure"}.get(t, "Public source")
    return f"{label} {year}".strip()

def main():
    d = json.loads(ATLAS.read_text())
    t = d["tables"]
    studies = {s["name"]: s for s in t["studies"]}
    cohorts = {}
    for c in t["cohorts"]:
        cohorts.setdefault(c["studyId"], []).append(c)
    analyses = {a["analysisId"]: a for a in t["analyses"]}
    arms = {a["armId"]: a for a in t["arms"]}
    sources = {s["sourceId"]: s for s in t["sources"]}

    out = []
    for name, setting in SELECTION:
        s = studies[name]
        cs = [c for c in cohorts.get(s["studyId"], []) if c.get("gene") == "EGFR"] \
             or cohorts.get(s["studyId"], [])
        c0 = cs[0]
        # candidate HR results in EGFR cohorts of this study
        cohort_ids = {c["cohortId"] for c in cs}
        cand = []
        for r in t["results"]:
            a = analyses.get(r["analysisId"])
            if not a or a["cohortId"] not in cohort_ids:
                continue
            if r["endpoint"] not in ("hrPFS", "hrOS", "hrDFS", "hrEFS"):
                continue
            if r.get("value") in (None, "") or r.get("ciLow") in (None, ""):
                continue
            cand.append((r, a))
        # per endpoint: latest report, overall population preferred
        results = []
        for ep in ("hrPFS", "hrDFS", "hrEFS", "hrOS"):
            pool = [(r, a) for r, a in cand if r["endpoint"] == ep]
            if not pool:
                continue
            def score(ra):
                r, a = ra
                pop = a.get("population") or ""
                label = a.get("readoutLabel") or ""
                sc = 0
                if any(h in pop for h in OVERALL_HINTS): sc += 3
                if any(h in pop for h in SUBGROUP_HINTS): sc -= 5
                if "最终" in label or "final" in label.lower(): sc += 2
                if "期中" in label and "最终" not in label: sc -= 1
                if "支持性" in label or "仅详情" in label: sc -= 3
                if "预设" in label: sc += 1
                if ":china" in (a.get("cohortId") or ""): sc -= 5
                date = a.get("reportDate") or (sources.get(r["sourceId"]) or {}).get("publicationDate") or ""
                return (sc, date)
            pool.sort(key=score, reverse=True)
            r, a = pool[0]
            exp = arms.get(r["armId"], {}).get("label", "")
            ctl = arms.get(r["comparatorArmId"], {}).get("label", "")
            results.append({
                "endpoint": ep[2:], "hr": r["value"], "ciLow": r["ciLow"],
                "ciHigh": r["ciHigh"], "p": r.get("pValue") or None,
                "comparison": f"{exp} vs {ctl}" if exp and ctl else None,
                "sourceType": source_type(sources.get(r["sourceId"]), a.get("reportDate")),
            })
        out.append({
            "name": name, "nct": s["studyId"] if s["studyId"].startswith("NCT") else None,
            "sponsor": s["sponsor"], "phase": s["phase"], "status": s["status"],
            "enrollment": s["enrollment"], "setting": setting,
            "line": LINE_LABEL.get(c0.get("line"), c0.get("line")),
            "variantGroup": VARIANT_AGG.get(c0.get("variantGroup"), c0.get("variantGroup")),
            "population": f"EGFR-mutant NSCLC · {setting}",
            "startDate": s.get("startDate"), "primaryCompletionDate": s.get("primaryCompletionDate"),
            "results": results[:3],
        })
    payload = {
        "_readme": "Demo slice: 24 representative EGFR-mutant NSCLC studies extracted from "
                   "NSCLC Atlas (full atlas: 349 studies). Public fields only; hazard ratios "
                   "copied verbatim from structured result records traceable to primary sources.",
        "atlasAsOf": d["meta"]["asOf"], "studies": out,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    for s in out:
        print(s["name"], s["phase"], s["status"], s["line"], s["variantGroup"],
              [(r["endpoint"], r["hr"], r["ciLow"], r["ciHigh"], r["sourceType"]) for r in s["results"]])

if __name__ == "__main__":
    main()
