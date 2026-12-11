# NovaBank Data Quality Lab

**Data Analyst portfolio · Credit data quality and governance**

How can an analyst tell whether credit histories are sufficiently covered or whether a repayment rate is calculated at the right grain? NovaBank explores these questions using the 2018 Kaggle Home Credit Default Risk competition. The project shows how to combine credit histories, investigate exceptions, and produce verifiable indicators before using them to inform a decision. It is an educational lab focused on data and indicator reliability.

**Synthetic DQ06 example.** Two payments of 40 and 60 settle one scheduled installment of 100. Summing the scheduled amount across the two payment rows would give 200. The check counts it once at installment grain.

[Français](README.md) · [E/F architectures](docs/architecture.md) · [Deliverables and evidence](docs/realisations.md) · [AJC evidence](docs/release-v1.0.0-ajc.md) · [Portfolio release](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/releases/tag/v1.0.0-ajc)

![NovaBank pipeline overview from source to reporting](docs/visuels/01_global_oral.svg)

[![Python QA](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-python.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-python.yml) [![Docker QA](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-docker.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-docker.yml) [![DQ06 contract](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-contract.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-contract.yml) [![DQ06 PySpark](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-pyspark.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-pyspark.yml)

These badges track the latest runs on main. The AJC evidence below is tied to its original commit.

## Choose a reading path

| Path | Audience | Start here |
|---|---|---|
| Understand | Reviewers, recruiters, decision-makers | [Deliverables, results and business scope](docs/realisations.md) |
| Experiment | Data Analysts, students, Data Quality Analysts | [DQ04 and DQ06 demos](docs/reproduction.md) |
| Reproduce | QA, testing, developers, auditors | [Commands, prerequisites and acceptance evidence](docs/reproduction.md) |
| Go deeper | Data Stewards, Data Engineers, architects | [Investigating an exception](docs/gouvernance.md) · [Data flows and models](docs/architecture.md) · [Limitations](docs/limites.md) |

## From checks to decisions

| Deliverable | What it shows |
|---|---|
| History coverage and payment grain | DQ04 measures the coverage gained from combining sources. DQ06 separates an installment from its individual payments to avoid double-counting its scheduled amount. |
| Architecture E | Python and Docker run the processing. MySQL and SQL structure the pilot reference data. A Python ETL builds a MongoDB projection for the 360-degree credit file. |
| Architecture F | Databricks, PySpark and Delta Lake support Bronze ingestion, Silver typing, Gold use cases and aggregate exports. Reconciliation checks matched outputs across E and F. |
| Machine learning and reporting | Supervised experiments assess data preparation and thresholds. Isolation Forest flags profiles for review. Eight pages of the Power BI FIX report were examined in Desktop, and the operator recorded a PASS with reservations for the targeted acceptance checks. The report and cache remain private. |
| Governance and QA | Exception classification, proposed responsibilities, test oracles, automated checks and logs. A [synthetic exception investigation](docs/gouvernance.md) links an alert to a decision and a follow-up check. |

[Business data model](docs/visuels/03_mcd_oral.svg) · [E flow](docs/visuels/06_E_oral.svg) · [F flow](docs/visuels/07_F_oral.svg) · [CHECK, REPLAY and FULL modes](docs/visuels/11_modes.svg)

## Try the synthetic demos

Run from the repository root using Python 3.12 or 3.13.

```sh
python -B qa/experience_dq04.py
python -B qa/dq06/experience.py
```

On the synthetic DQ04 fixture, the union of histories covers three out of four applications. The real DQ04 analysis combines payments, POS and card histories for a defined population of previous applications. The demo compares 28 measures against an independent oracle. The datasets distributed for these exercises are synthetic. The complete analyses used Home Credit and pinned private references. The Python demos are standalone. Docker and PySpark have separate prerequisites. [Reproduction guide](docs/reproduction.md) · [Home Credit competition](https://www.kaggle.com/competitions/home-credit-default-risk)

## What the checks establish

At AJC reference SHA `4a5752667355f5499995e4a7bd84c09a4d3cfa3b`, four workflows and ten jobs succeeded. The 24 distinct test cases yielded 116 successful executions across Python (80), Docker (20) and the DQ06 contract suite (16). The PySpark pilot checks 28 synthetic measures against its oracle. Business indicators and QA verdicts from the DQ/EXT runs are separate result sets. CI verdicts apply to the tested SHA. [Release notes and scope](docs/release-v1.0.0-ajc.md) · [GitHub Actions](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions)

The complete E and F runs rely on their own environments and references. The strict A1 failure remains, the historical Isolation Forest discrepancy is open, and E/F snapshot identity remains unproven. The measured durations refer to runs with different boundaries. A normalized benchmark, an independent rebuild and streaming are on the [roadmap](docs/limites.md).

## Author and contribution

**Hermann Fosso** · [LinkedIn](https://www.linkedin.com/in/hermann-fosso-10310814/) · [GitHub](https://github.com/HermannFosso)

I framed NovaBank’s business questions, set acceptance criteria, investigated issues, and made decisions about the lab’s scope and limitations. I used AI tools to speed up the generation and correction of Python, SQL, PySpark, and DAX code and to help prepare parts of the documentation. I supervised this work, reviewed the proposed changes, and supplemented automated tests with manual checks and functional acceptance testing. The portfolio reports the results and limitations of the scenarios that were verified.

### Power BI acceptance testing example

In Power BI Desktop, I reproduced a display issue and isolated the opaque inner background of a KPI card. I tested a single setting and verified that it persisted after reopening the report. The AI assistant compared the PBIR definitions and used the identified setting to prepare a targeted fix. I then ran the agreed filter and persistence checks.
