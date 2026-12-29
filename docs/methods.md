# Data and calculations

**Unit of analysis** — one historical district label per financial year. The year ending March 2024 covers April 2023 through March 2024. The source reports 35 districts in each of three years. Missing locations are outside the comparison. Counts come from the free laboratory services programme.

The PDF lists tests before patients on pages 88 and 89 and reverses them on page 90. The extractor checks headings before reading the counts. Source spellings have been normalised to title case. The source hash, URL, retrieval method and download time are recorded in [provenance](../data/provenance.json).

| Field | Meaning |
|---|---|
| fy_end, district | Composite key. The integer gives the calendar year ending in March. |
| patients, tests | Published patient count and number of tests. |
| pdf_page | One-based PDF page in the March 2025 source. |
| prior_patients, prior_tests | Previous year's figures for the same district. |
| tests_per_patient | Tests divided by reported patients. Use the ratio of sums for a combined population. |
| patient_growth, test_growth | Annual change divided by the previous count. A value of 0.10 means 10%. |
| added_tests | Current tests less previous tests. |
| volume_effect | Change in patient count multiplied by the previous tests-per-patient rate. |
| rate_effect | Current patients multiplied by the change in tests per patient. |
| volume_rank | Descending dense rank by tests within each FY. |
| divergent | One for fewer reported patients and more tests. Baseline zero means there is no flag. |
| iqr_flag | One when the rate falls outside the FY-specific quartile fences. |
| assumed_growth | User scenario for patient growth at unchanged tests per patient. |

Use raw counts for calculations. Annual change fields remain empty for the first year. The contribution order assigns the interaction term to the rate component. Sum the district effects without rounding until display. SQL and Python each use inclusive quartiles and retain outliers. A flag prompts a review of programme records.

**Statistical summary** — [descriptive statistics](../outputs/eda/statistics.csv) show district variation using sample standard deviation. [Annual profiles](../outputs/eda/annual_profile.csv) include Spearman rank correlations of 0.861, 0.917 and 0.923 across 35 districts per FY. Larger reporting networks can increase both counts. These associations do not show that higher patient volume causes higher testing intensity.

**Power BI model** — a small import table contains district counts and comparison columns. Disconnected FY and growth selectors control DAX measures. The prior counts sit on the same row, so choosing a single FY preserves its comparison. The historical trend intentionally displays all three years. Rotation and tilt controls affect only the FY 2023–24 projection.

**3D exploration** — X, Y and Z represent patient growth, test growth and tests per patient. Rescale each across the 35 districts to −1 through 1. Rotate X and Z, then tilt Y against the remaining depth. Two DAX measures supply screen coordinates to a native scatter chart. This is an orthographic projection with discrete angle controls. Use the adjacent table for original values. Power BI may auto-scale either axis, so projected distances are unsuitable for measuring differences.

