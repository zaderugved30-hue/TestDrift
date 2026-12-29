# TestDrift

**Diagnostic laboratory workload analysis in Maharashtra**

[Start here on Windows](START_HERE.txt)

## Where should Maharashtra review laboratory workload?

In FY 2023–24, Jalna, Nandurbar and Osmanabad recorded more tests despite lower reported patient counts. Together they accounted for **236,345 additional tests**. Start with their reporting coverage and the types of tests ordered. These figures alone cannot establish a shortage or inappropriate testing.

[Executed Jupyter notebook](notebooks/TestDrift_EDA.ipynb) · [Management brief](docs/findings.md) · [Excel workbook](outputs/excel/TestDrift.xlsx) · [Power BI project](PowerBI/TestDrift.pbip) · [Data dictionary](docs/methods.md) · [Execution evidence](docs/verification.md)

![District-level patient growth and test growth](outputs/eda/02_divergence.png)

## Start with the existing results

Extract the archive into the root of your D drive. It already contains the TestDrift folder. Keep the Power BI folders together. No refresh is needed to read the project brief, workbook, charts or CSV exports.

Open **notebooks/TestDrift_EDA.ipynb** with Jupyter or VS Code. The notebook includes saved results and four charts. Use Run All in a Python environment with pandas, NumPy, Matplotlib and ipykernel. It reads the project CSV and checks the results against the PostgreSQL exports. When copied outside the project it uses the embedded district counts.

1. In Excel, open **outputs/excel/TestDrift.xlsx**. Change Summary B15 to a district and C15 to an assumed patient growth between 0% and 15%. The default Jalna example uses 10%. Compare all 35 districts on the Districts sheet.
2. In Power BI Desktop, open **PowerBI/TestDrift.pbip**. Use Home → Refresh to populate the local model on first open. The import data is embedded in Power Query. See [Windows verification](docs/verification.md) for exact tests. Desktop rendering remains to be verified.
3. In pgAdmin, open **sql/executable/03_district_panel.sql** using Query Tool on an authorised PostgreSQL database. Execute the whole file. The query is read-only and self-contained. All ten complete statements and matching CSV files use identical stems. The smaller files one directory above are parts used by the runner.
4. For Antigravity, open the extracted TestDrift folder as the workspace. Send this instruction in Agent chat.

> Read TestDrift_Antigravity_Master_Prompt.md in full and execute it now in this workspace. Inspect the included results, rerun the pipeline, repair any failed checks, test all four pages in Power BI Desktop if available and package the verified project. Continue independently without routine approval questions. Give me the final file paths and any checks you could not actually run.

## Reproduce on Windows

Use Python 3.12 and the local PostgreSQL server binaries (tested core engine version 16.2). Run from the folder containing this README in PowerShell.

```powershell
.\refresh.cmd
```

The launcher creates a local virtual environment, installs the listed packages and checks the source. On later runs, use `.\refresh.cmd --offline` to bypass the PDF download. The first package installation requires internet. Set TESTDRIFT_PGBIN to the bin directory if the PostgreSQL installation is outside the normal Windows location. With PostgreSQL installed locally, single-user mode uses a fresh temporary cluster, without a service, listening port or password prompt. Run from a regular user account.

An optional existing connection can be supplied through TESTDRIFT_DSN using a private service configuration. It must allow read-only queries. Do not put passwords into the repository. The direct connection branch is optional and was not exercised in the reference run.

The refresh replaces the generated SQL copies, CSV exports, run manifest, EDA charts and Power BI import definition. Close Power BI first and save any custom model changes elsewhere. The Excel workbook and written brief describe the fixed 2021–24 snapshot. They are preserved during a refresh. If inputs differ from that snapshot the pipeline retains the verified historical version and records the reason.

## Scope and source

The source is the [Maharashtra Public Health Department, March 2025, Part 1](https://cdnbbsr.s3waas.gov.in/s3feecee9f1643651799ede2740927317a/uploads/2025/08/2025081946322959.pdf#page=88), printed pages 85–87. The public PDF carries an internal-circulation label. This package includes historical aggregate counts and source attribution. Review reuse permissions before any external publication. No patient identifiers, credentials or original PDF are included.

[National Health Mission monitoring guidance](https://nhm.gov.in/New_Updates_2018/NHM_Components/Health_System_Stregthening/Comprehensive_primary_health_care/letter/Guidance_document_for_Free_Laboratory_Services.pdf#page=70) gives context on patient counts, test volumes and service monitoring. No clinical recommendation is made.

