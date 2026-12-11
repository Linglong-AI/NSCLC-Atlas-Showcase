# NSCLC Atlas — Showcase

**A structured, source-traceable evidence atlas of non-small cell lung cancer (NSCLC) clinical research — 349 trials, 12,476 structured result records, every number traceable to its primary source.**

[![Validate sample data](https://github.com/Linglong-AI/NSCLC-Atlas-Showcase/actions/workflows/validate.yml/badge.svg)](https://github.com/Linglong-AI/NSCLC-Atlas-Showcase/actions/workflows/validate.yml)

This repository is the public showcase of a larger private project. It documents the problem, the classification system, the data model, the dashboard logic and the maintenance workflow — and publishes one population slice (EGFR-mutant NSCLC) as a worked sample. The full dataset stays private; what you can review here is the methodology and the shape of the data.

---

## Why this exists

NSCLC drug development moves through hundreds of concurrent phase I–III trials, readouts scattered across congress slides, journal papers, registry updates and regulatory reviews. Answering a routine competitor question — *"which first-line regimens for EGFR-mutant NSCLC have read out overall survival, and with what hazard ratios?"* — normally means re-reading dozens of PDFs and hoping the numbers you remember are from the same analysis, the same population, the same data cutoff.

NSCLC Atlas （临床研究证据看板） replaces that with a single queryable evidence base: every trial classified on five fixed axes, every result stored as a structured record with its endpoint, population, value, confidence interval and a locator back to the exact page of the primary source. The dashboard on top of it is built for three jobs: seeing the competitive landscape over time, comparing regimens head-to-head within a population, and exporting an auditable slice for a specific question.

## Scale of the full (private) atlas

Atlas version 1.0.529, data as of 2026-12-03.

| | |
|---|---|
| Studies in the main library | 349 |
| Archived / frozen library | 140 |
| Cohorts / treatment arms | 617 / 1,064 |
| Structured analyses | 4,052 |
| Structured result records | 12,476 |
| Archived source documents | 1,775 |
| Development events tracked | 549 |
| Repository history | 700+ commits, continuously maintained |

Scope, in brief: company-sponsored, pre-market, interventional phase I–III NSCLC trials. Investigator-initiated trials, real-world / observational / retrospective studies, phase IV and case reports are excluded. One protocol = one stable study record, keyed by NCT number first, with other registry IDs kept as aliases.

## The five classification dimensions

Every cohort in the atlas is classified on five fixed axes. This taxonomy is the core design decision of the project: it is what makes cross-trial questions answerable without re-litigating definitions each time.

1. **Treatment setting （治疗路径）** — perioperative / definitive chemoradiation / advanced–metastatic. The same drug in different settings is a different competitive question, so setting is the top-level partition.
2. **Treatment position （治疗位置）** — neoadjuvant, adjuvant, consolidation, first-line, maintenance, and defined post-resistance positions. For driver-positive disease the positions are explicit: targeted-therapy-naïve → post-targeted-resistance → post-targeted + post-chemotherapy, so "second-line" never silently mixes unlike populations.
3. **Molecular condition （分子条件）** — EGFR, ALK, KRAS, MET, HER2, ROS1, RET, BRAF, NTRK, NRG1, PD-L1-defined and driver-negative populations, down to variant group (e.g. EGFR Ex19del/L858R vs exon 20 insertion vs C797S).
4. **Histology & PD-L1 （组织学与 PD-L1)** — squamous / non-squamous; PD-L1 TPS <1%, 1–49%, ≥50%. TPS, TC and CPS are stored as distinct measures and are never treated as interchangeable.
5. **Design & actual regimen （研究设计与实际方案）** — randomized design plus the regimen as actually delivered, so protocol amendments and crossover are visible rather than assumed.

## Data model

The atlas is a layered relational model. A study contains cohorts (population × position); a cohort contains arms; results attach to an *analysis* (a specific readout, data cutoff and population), not directly to the study — because the same endpoint reported at three cutoffs is three different facts, and the atlas keeps all of them.

```mermaid
erDiagram
    STUDY ||--o{ COHORT : contains
    COHORT ||--o{ ARM : "treated with"
    COHORT ||--o{ ANALYSIS : "read out as"
    ANALYSIS ||--o{ RESULT : yields
    RESULT }o--|| SOURCE : "traced to"
    STUDY ||--o{ EVENT : "tracked by"
    STUDY {
        string study_id "NCT-first stable ID"
        string name
        string sponsor
        string phase
        string status
    }
    COHORT {
        string cohort_id
        string gene "molecular condition"
        string variant_group
        string line "treatment position"
    }
    ARM {
        string arm_id
        string regimen "as actually delivered"
        string role
    }
    ANALYSIS {
        string analysis_id
        date data_cutoff
        string population
        string assessor "BICR / investigator"
    }
    RESULT {
        string endpoint "hrPFS, hrOS, ORR, ..."
        float value
        float ci_low
        float ci_high
        string value_type "numeric / not-reached / not-reported"
        string source_locator "page-level locator"
    }
    SOURCE {
        string source_id
        string type "paper / congress / registry / regulatory"
    }
    EVENT {
        string type "readout / approval / submission / termination"
        date date
    }
```

Two rules hold across the whole model:

- **Traceability.** Every result record carries its source document and a page-level locator, plus a value type (numeric, not-reached, qualitative, not-estimable, not-reported). If a figure cannot be traced to a primary source, it does not enter the atlas.
- **Not reported means not reported.** Undisclosed figures are stored as explicitly not-reported rather than interpolated, back-calculated or borrowed from a secondary retelling. Interim, final, subgroup and sensitivity analyses are separate records, never merged.

## Dashboard logic

The private dashboard is a set of views over the same structured data, each built to answer one class of question:

- **Development landscape （研发格局）** — a Gantt-style timeline of studies by population and position: who started when, primary-completion dates, readout and approval events. Answers *"what is coming, and when does the landscape change?"*
- **Competitor comparison （竞品对比）** — regimens within one population slice, side by side on the same endpoints, with analysis type and data cutoff visible so unlike readouts are not compared as if alike. Answers *"how do the options in this population actually stack up?"*
- **Hazard-ratio forest plots** — HRs with confidence intervals drawn directly from result records, subgroup results kept visually distinct from primary analyses. Answers *"how large and how certain is each effect?"*
- **Auditable export** — any filtered slice exports to Excel or SVG with source locators intact, so a number in a slide can always be walked back to its page. Answers *"can I defend this figure?"*

## Worked slice: EGFR-mutant NSCLC

To make the model concrete, this showcase publishes one population slice in summary form: **EGFR-mutant NSCLC**. This is a single value of a single dimension (molecular condition = EGFR). The full atlas applies the same structure to KRAS (59 cohorts), MET (38), ALK (32), HER2 (32), ROS1 (29), RET (17) and other driver-defined populations, plus 222 cohorts not selected by a driver alteration.

The EGFR slice alone contains **143 cohorts across 118 studies** — about a third of the main library:

![EGFR slice statistics](assets/egfr_slice.svg)

By treatment line: 55 first-line cohorts, 68 second-line-or-later cohorts (6 strictly second-line, 59 broadly second-line-plus, 3 third-line-plus), and 20 in perioperative / consolidation / other positions. By variant group: 59 common-mutation (Ex19del/L858R) cohorts, 13 exon 20 insertion, 17 uncommon / resistance-mechanism (including C797S and T790M), the rest mixed, sensitive-label or unspecified groupings as recorded from each trial's eligibility definition.

Representative phase III studies in the slice, with headline hazard ratios as recorded in the atlas from the primary publications:

| Study | Population / position | Comparison | Headline HR (95% CI) | Source |
|---|---|---|---|---|
| FLAURA (NCT02296125) | EGFR Ex19del/L858R, first-line | Osimertinib vs gefitinib/erlotinib | PFS 0.46 (0.37–0.57); OS 0.80 (0.64–1.00) | NEJM 2018; NEJM 2020 |
| FLAURA2 (NCT04035486) | EGFR Ex19del/L858R, first-line | Osimertinib + platinum–pemetrexed vs osimertinib | PFS 0.62 (0.49–0.79); OS 0.77 (0.61–0.96) | NEJM 2023; OS update 2025 |
| MARIPOSA (NCT04487080) | EGFR Ex19del/L858R, first-line | Amivantamab + lazertinib vs osimertinib | PFS 0.70 (0.58–0.85); OS 0.75 (0.61–0.92) | NEJM 2024; OS update 2025 |
| PAPILLON (NCT04538664) | EGFR exon 20 insertion, first-line | Amivantamab + carboplatin–pemetrexed vs chemotherapy | PFS 0.40 (0.30–0.53) | NEJM 2023 |
| MARIPOSA-2 (NCT04988295) | EGFR-mutant, post-osimertinib | Lazertinib + amivantamab + carboplatin–pemetrexed vs carboplatin–pemetrexed (the lazertinib-containing arm; the amivantamab + chemotherapy arm recorded PFS HR 0.48) | PFS 0.44 (0.35–0.56) | Annals of Oncology 2023 |
| ADAURA (NCT02511106) | EGFR-mutant, adjuvant after resection | Osimertinib vs placebo | DFS 0.27 (0.21–0.34, final exploratory analysis); OS 0.49 (0.33–0.73) | JCO 2023; NEJM 2023 |
| LAURA (NCT03521154) | EGFR-mutant stage III, consolidation after chemoradiation | Osimertinib vs placebo | PFS 0.16 (0.10–0.24) | NEJM 2024 |

These seven rows are illustrative. In the atlas each of them expands into dozens of analysis-level records — interim and final cutoffs, BICR and investigator assessments, prespecified subgroups — each with its own locator. That expansion, repeated 349 times, is the project.

## Interactive demo

[**Open the EGFR demo slice**](demo/) — a static page that runs the dashboard logic on 24 representative EGFR-mutant studies: five-dimension filtering, competitor comparison table, hazard-ratio forest plot (PFS / OS / DFS), and a simplified development timeline, including recruiting pipeline studies with no results yet.

The demo data ([`demo/data.json`](demo/data.json)) is generated from the private atlas by [`scripts/extract_demo_data.py`](scripts/extract_demo_data.py), which exports public fields only — no curation notes, no internal identifiers — and copies every hazard ratio verbatim from the structured result records. It is one population slice for demonstration; the full atlas is not public.

## Sample data

[`sample-data/egfr_first_line_sample.json`](sample-data/egfr_first_line_sample.json) contains four first-line EGFR studies (FLAURA, FLAURA2, MARIPOSA, PAPILLON) in the layered schema: study → cohort → arms → results, with endpoint, value, CI, p-value, data cutoff and public source label per result. Internal curation notes and archive identifiers are stripped.

The sample is machine-checked: [`scripts/validate_sample.py`](scripts/validate_sample.py) verifies required fields, HR/CI coherence and source attribution, and runs in CI on every push.

```bash
python3 scripts/validate_sample.py
```

## How it is maintained

The atlas is a living dataset, updated through a fixed pipeline:

1. **Surveillance （监测）** — daily watch for major nodes (readouts, approvals, submissions, terminations, registry changes) and a monthly full scan for newly initiated phase III studies, screened against the inclusion rules.
2. **Entry sheet （录入单）** — every proposed change is first written as a structured entry sheet aligned to the data model, with source and locator for each figure. Nothing is edited in place ad hoc.
3. **Dry-run apply （预演）** — the entry sheet is applied in preview mode and the diff reviewed before anything is written.
4. **Independent verification （独立核对）** — figures are re-checked against the primary source by a separate pass from the one that extracted them; discrepancies block the update.
5. **Commit** — each batch lands as its own commit, so the history of every number is auditable.

AI-assisted workflows handle literature surveillance, first-pass extraction and format conversion; classification judgments, verification and final entry remain human-reviewed. That division of labour is deliberate: the parts that scale are automated, the parts that decide what a number *means* are not.

## About

Built and maintained by a medical affairs professional working in oncology. The atlas powers a personal competitor-intelligence dashboard for NSCLC drug development and the evidence base behind a Chinese-language medical writing practice.

*The full repository and dataset are private. This showcase exists so the methodology, data model and one worked population slice can be reviewed without exposing the underlying dataset or curation rules. Showcase documentation and scripts are MIT-licensed (see [LICENSE](LICENSE)); the private dataset is not.*
