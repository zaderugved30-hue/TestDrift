# TestDrift — Maharashtra Diagnostic Laboratory Workload Intelligence

[![Live 3D Dashboard](https://img.shields.io/badge/Live_3D_Dashboard-Open_Interactive_Suite-14b8a6?style=for-the-badge&logo=githubpages&logoColor=white)](https://zaderugved30-hue.github.io/TestDrift/)
[![SQL Control Gate](https://img.shields.io/badge/SQL_Control_Gate-PASS_(105_Rows)-34d399?style=for-the-badge&logo=postgresql&logoColor=white)](docs/verification.md)
[![Power BI](https://img.shields.io/badge/Power_BI-PBIP_Semantic_Model-f2c811?style=for-the-badge&logo=powerbi&logoColor=black)](PowerBI/TestDrift.pbip)
[![Python EDA](https://img.shields.io/badge/Python-3.12_EDA_Verified-3776ab?style=for-the-badge&logo=python&logoColor=white)](notebooks/TestDrift_EDA.ipynb)

**End-to-end district-level laboratory workload, divergence, driver attribution, and capacity scenario analytics across 35 districts of Maharashtra (FY 2021–22 to FY 2023–24).**

---

## Live Interactive 3D Dashboard

**[Launch the 4-Page 3D Dashboard on GitHub Pages](https://zaderugved30-hue.github.io/TestDrift/)**

All four Power BI report pages are mirrored in a single, zero-dependency interactive web application (`index.html`) powered by the exact reconciled PostgreSQL and Power BI semantic model dataset (105 district-year records, 0 exceptions):

| Page | View Name | Interactive Capabilities |
|---|---|---|
| **01** | **Workload overview** | 3D tilt KPI cards with animated counters, always-visible 3-year trajectory with Spearman rank correlation, exact Volume vs. Rate attribution split, and clickable Top 15 district bars. |
| **02** | **District review** | Clickable triage cards (Jalna, Nandurbar, Osmanabad, Mumbai City), 4-quadrant Patient vs. Test Growth divergence scatter plot, diverging driver attribution bars, `1.5×IQR` spread chart, and sortable 35-district ledger with CSV export. |
| **03** | **Capacity planning** | Interactive `0%–15%` patient growth slider, official SQL checkpoint tiers (`0%`, `5%`, `10%`, `15%`), district focus presets, exploratory intensity-drift sensitivity toggle, and 35-district scenario matrix export. |
| **04** | **3D district explorer** | 60 FPS interactive 3D state-space cube using exact `model.bim` normalized coordinates `(X0, Y0, Z0)` and DAX `Orbit`/`Tilt` formulas—supports drag rotation, scroll zoom, smooth camera presets, Auto-Spin, Perspective vs. Power BI Orthographic toggle, and `15°` snap mode. |

---

## Problem Statement

**Where should Maharashtra review diagnostic laboratory workload?**

Between FY 2022–23 and FY 2023–24, reported diagnostic tests across Maharashtra's Free Laboratory Services Programme rose **+27.67%** (to **44,920,709** tests), more than double the **+13.06%** growth in reported patients (**11,005,226**). Statewide testing intensity rose from **3.61** to **4.08** tests per reported patient.

In FY 2023–24, three districts—**Jalna**, **Nandurbar**, and **Osmanabad**—recorded higher test volumes despite declining reported patient counts, contributing **236,345 additional tests**. This project isolates *where* workload growth is driven by patient volume versus testing intensity so operations teams can prioritize reporting coverage and test-mix audits before making staffing or equipment commitments.

![District-level patient growth and test growth](outputs/eda/02_divergence.png)

---

## Architecture & Data Pipeline

1. **Source Ingestion & Provenance (`src/run.py`, `data/provenance.json`):** Extracts published historical district counts from Maharashtra Public Health Department Part 1 (March 2025, PDF pp. 88–90), verifies heading order (which reverses between pages 89 and 90), normalizes district names, and validates source/dataset SHA-256 hashes.
2. **PostgreSQL Analytical Layer (`sql/executable/01_controls.sql`–`10_exceptions.sql`):** Runs 10 read-only, self-contained SQL queries enforcing row-count and sum reconciliation (`35 districts × 3 FYs = 105 rows`, `0 exceptions`), dense volume rankings, exact additive Volume/Rate attribution (`0.00` residual), divergence flags, FY-specific inclusive `1.5×IQR` outlier fences, and `0%–15%` capacity scenarios.
3. **Python Cross-Verification & EDA (`src/analyse.py`, `src/verify.py`, `notebooks/TestDrift_EDA.ipynb`):** Independently recomputes all panel metrics, Spearman rank correlations, descriptive statistics, and sensitivity checks, verifying exact parity against every PostgreSQL CSV export.
4. **Decision & BI Surfaces (`outputs/excel/TestDrift.xlsx`, `PowerBI/TestDrift.pbip`, `index.html`):** Delivers an interactive Excel scenario workbook, a 4-page Power BI `.pbip` semantic model with embedded Power Query M data and DAX measures, and the live 4-page 3D web dashboard on GitHub Pages.

---

## Verified Metrics & KPI Definitions

Every headline figure below reconciles identically across PostgreSQL (`outputs/sql/`), Python (`outputs/eda/`), Excel (`TestDrift.xlsx`), Power BI (`model.bim`), and the live dashboard (`index.html`).

### Statewide Annual Summary

| Financial Year | Districts | Reported Patients | Diagnostic Tests | Weighted Tests / Patient | Added Tests (YoY) | Patient Volume Effect | Testing Rate Effect | Divergent Flags | IQR Flags | Spearman *r* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **FY 2021–22** | 35 | 7,990,886 | 27,579,325 | 3.45 | — | — | — | 0 | 1 | 0.861 |
| **FY 2022–23** | 35 | 9,734,194 | 35,184,555 | 3.61 | +7,605,230 | +6,259,003 | +1,346,227 | 0 | 1 | 0.917 |
| **FY 2023–24** | 35 | 11,005,226 | 44,920,709 | 4.08 | +9,736,154 | +4,739,303 | +4,996,851 | 3 | 1 | 0.923 |

### Core KPI Formulas & Operational Actions

| KPI | Explicit Formula | Operational Decision Trigger |
|---|---|---|
| **Weighted Tests / Patient** | `SUM(tests) / SUM(patients)` | Tracks overall assay intensity without distortion from unweighted district averages. |
| **Patient Volume Effect** | `(patients - prior_patients) × prior_rate` | Quantifies workload added strictly by more reported patients (signals collection-point and staffing pressure). |
| **Testing Rate Effect** | `patients × (current_rate - prior_rate)` | Quantifies workload from higher tests per patient (interaction term assigned here; `Volume + Rate = Added Tests` with `0.00` residual). |
| **Divergence Flag** | `patient_growth < 0 AND test_growth > 0` | Triggers reporting-coverage, facility-participation, and test-mix audit. |
| **1.5×IQR Intensity Flag** | `rate > Q3 + 1.5 × (Q3 - Q1)` (FY-specific inclusive quartiles) | Flags denominator/coverage anomalies for sensitivity testing while retaining the row in primary totals. |
| **Projected Scenario Workload** | `tests × (1 + assumed_growth)` (at unchanged intensity) | Illustrates baseline capacity stress at `0%`, `5%`, `10%`, and `15%` patient growth. |

---

## Key Insights (FY 2023–24)

1. **Divergence Triage — 3 Districts Added 236,345 Tests on Lower Reported Patients:**
   * **Jalna:** Patients `−4.11%` (`−8,498`) | Tests `+17.94%` (`+113,027`) | Volume Effect `−25,917` vs. Rate Effect `+138,944`
   * **Nandurbar:** Patients `−0.10%` (`−235`) | Tests `+14.08%` (`+101,743`) | Volume Effect `−728` vs. Rate Effect `+102,471` *(small patient dip means minor reporting variance could alter classification)*
   * **Osmanabad:** Patients `−3.88%` (`−8,638`) | Tests `+2.93%` (`+21,575`) | Volume Effect `−28,569` vs. Rate Effect `+50,144`
   * *Next step:* Audit participating facility rosters, patient-counting definitions, and test-type mix before assuming inappropriate testing or equipment shortages.

2. **Rate Drift Overtook Patient Volume Statewide (51.3% vs. 48.7%):**
   * Of the **9,736,154** additional FY 2023–24 tests, **4,996,851** correspond to higher testing intensity and **4,739,303** to patient volume growth.
   * **Nashik** (`+1,086,453` tests) was **60.4% rate-driven** (`+656,023` rate vs. `+430,430` volume) — review test mix, processing time, and turnaround.
   * **Thane** (`+669,707` tests) was **96.8% volume-driven** (`+648,457` volume vs. `+21,250` rate) — review collection throughput and staffing rosters.

3. **Small-Denominator Outlier Verified (Mumbai City):**
   * **Mumbai City** was the sole `1.5×IQR` outlier in all three years (`11.90`, `14.28`, and `13.29` tests/patient; `34,826` tests across `2,621` patients in FY 2023–24).
   * Excluding Mumbai City shifts the statewide FY 2023–24 rate by just `−0.0022` (`4.0818 → 4.0796`). It is retained in all primary results with full transparency.

4. **Illustrative Capacity Planning (+10% Patient Growth Benchmark):**
   * At `+10%` patient growth and unchanged testing intensity, statewide workload increases by **4,492,071** tests (to **49,412,780**), and **Jalna** adds **74,313** tests (to **817,442**).
   * *Caveat:* Volume scenarios are illustrative only; procurement decisions require assay unit costs, processing times, operating hours, downtime, and installed analyzer capacity.

---

## Quick Start & Exact Run Steps

| Artifact | How to Open / Run |
|---|---|
| **Live 3D Web Dashboard** | Open **[zaderugved30-hue.github.io/TestDrift](https://zaderugved30-hue.github.io/TestDrift/)** or double-click `index.html` locally (works offline). |
| **Management Brief & Docs** | Read [Management brief](docs/findings.md), [Data dictionary](docs/methods.md), and [Execution evidence](docs/verification.md). |
| **Excel Scenario Model** | Open `outputs/excel/TestDrift.xlsx`. Change `Summary!B15` (district) and `Summary!C15` (`0%`–`15%` growth); compare all 35 districts on `Districts`. |
| **Power BI Desktop (`.pbip`)** | Keep `PowerBI/TestDrift.pbip`, `TestDrift.Report/`, and `TestDrift.SemanticModel/` together. Open `TestDrift.pbip` and click **Home → Refresh**. |
| **Jupyter Notebook** | Open `notebooks/TestDrift_EDA.ipynb` in VS Code or Jupyter (`pandas`, `numpy`, `matplotlib`, `ipykernel`) and select **Run All**. |
| **PostgreSQL Queries** | Run any standalone script in `sql/executable/` (e.g., `03_district_panel.sql`) via pgAdmin Query Tool on a read-only PostgreSQL database. |

### Reproduce the Full Pipeline on Windows

Requires **Python 3.12** and local **PostgreSQL binaries** (tested on core engine 16.2). From the repository root in PowerShell:

```powershell
# Full run (creates local .venv, installs packages, verifies source SHA-256, runs SQL + Python checks)
.\refresh.cmd

# Offline re-run (uses verified local snapshot without downloading the source PDF)
.\refresh.cmd --offline
```

Set `TESTDRIFT_PGBIN` if PostgreSQL binaries are installed outside the standard Windows path. An optional read-only `TESTDRIFT_DSN` service connection is supported without storing credentials in the repository.

---

## Repository Structure

* `index.html` — Self-contained 4-page interactive 3D executive dashboard (GitHub Pages entry point)
* `data/` — Verified historical district counts (`district_year.csv`), frozen 2021–24 baseline (`snapshot.csv`), and SHA-256 `provenance.json`
* `sql/` — Modular runner SQL parts (`01_controls.sql`–`10_exceptions.sql`) and standalone pgAdmin queries (`sql/executable/`)
* `src/` — Pipeline runner (`run.py`), analytical verification (`analyse.py`, `verify.py`), and Power BI model builder (`build_model.py`)
* `notebooks/` — Executed `TestDrift_EDA.ipynb` cross-checking Python calculations against PostgreSQL exports
* `outputs/` — Reconciled SQL CSV exports (`outputs/sql/`), EDA charts & stats (`outputs/eda/`), and `outputs/excel/TestDrift.xlsx`
* `PowerBI/` — Complete Power BI Project (`TestDrift.pbip`, `TestDrift.Report/`, `TestDrift.SemanticModel/model.bim`)
* `docs/` — Management brief (`findings.md`), methodology & data dictionary (`methods.md`), and verification evidence (`verification.md`)

---

## Scope, Provenance & Attribution

* **Primary Source:** [Maharashtra Public Health Department, March 2025, Part 1](https://cdnbbsr.s3waas.gov.in/s3feecee9f1643651799ede2740927317a/uploads/2025/08/2025081946322959.pdf#page=88), printed pages 85–87 (PDF pages 88–90). The published PDF carries an internal-circulation label; review reuse permissions before any external redistribution.
* **Programme Context:** [National Health Mission — Guidance Document for Free Laboratory Services](https://nhm.gov.in/New_Updates_2018/NHM_Components/Health_System_Stregthening/Comprehensive_primary_health_care/letter/Guidance_document_for_Free_Laboratory_Services.pdf#page=70).
* **Privacy & Ethics:** Contains historical district-level aggregate counts only. No patient identifiers, credentials, clinical recommendations, or original PDF files are included
* 
