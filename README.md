# NSCLC Atlas — Showcase

**A structured evidence atlas of non-small cell lung cancer (NSCLC) clinical research: trial progress, competitor readouts, and source-traceable results.**

This is the public showcase of a larger private project. The full dataset is maintained in a private repository for data-sensitivity reasons; this page documents the methodology, classification system, and scale of the atlas, with a small de-identified sample of the data model.

---

## What it is

NSCLC Atlas tracks company-sponsored, pre-market, interventional phase I–III NSCLC trials and organizes them into a single queryable evidence base, so questions like *"which first-line regimens for EGFR-mutant NSCLC have read out OS, and with what hazard ratios?"* can be answered from structured data instead of scattered PDFs.

**Scale of the full (private) atlas**

| | |
|---|---|
| Studies in the main library | 349 |
| Archived / frozen library | 140 |
| Cohorts / treatment arms | 617 / 1,064 |
| Structured analyses | 4,052 |
| Structured result records | 12,476 |
| Archived source documents | 1,775 |
| Repository history | 700+ commits, continuously maintained |

## Inclusion rules (summary)

- Company-sponsored interventional trials only; phase I–III, pre-market
- Excluded: investigator-initiated trials, real-world / observational / retrospective studies, phase IV, case reports
- One protocol = one stable study record, keyed by NCT number first; other registry IDs are kept as aliases

## The five classification dimensions

Every study is classified on five fixed axes — this taxonomy is the core design of the atlas:

1. **Treatment setting** — perioperative / definitive chemoradiation / advanced–metastatic
2. **Treatment position** — neoadjuvant, adjuvant, consolidation, first-line, maintenance, and defined post-resistance settings (for driver-positive disease: targeted-therapy-naive → post-targeted-resistance → post-targeted + post-chemo)
3. **Molecular condition** — EGFR, ALK, KRAS, MET, HER2, PD-L1-defined populations, etc.
4. **Histology & PD-L1** — squamous / non-squamous; PD-L1 TPS <1%, 1–49%, ≥50% (TPS / TC / CPS are never treated as interchangeable)
5. **Design & actual regimen** — randomized design plus the regimen as actually delivered

## Traceability

Every number in the atlas carries its provenance: source document, page / locator, and value type (numeric, not-reached, qualitative, not-estimable, not-reported), together with confidence intervals and p-values where published. If a figure cannot be traced to a primary source, it does not enter the atlas.

## Sample data

`sample-data/sample_studies.json` contains two example records showing the study-level schema (identity, classification, endpoints). Result-level records follow the same principle: endpoint, readout, population, value, HR with CI bounds, p-value, source ID and locator.

## About

Built and maintained by a medical affairs professional working in oncology, using AI-assisted workflows for literature surveillance, data extraction, and verification. The atlas powers a personal competitor-intelligence dashboard for NSCLC drug development.

*The full repository is private. This showcase exists so the methodology and data model can be reviewed without exposing the underlying dataset.*
