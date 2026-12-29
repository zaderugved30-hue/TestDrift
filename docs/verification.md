# Verification record

## Reference build

| Check | Result |
|---|---|
| Source | Downloaded the official PDF, verified its hash and matched all 105 rows to the embedded fallback. |
| PostgreSQL | Executed 10 analysis statements on PostgreSQL 16.2 in an isolated single-user cluster. Every statement has a result CSV. The empty exception report includes headers. |
| Repeatability | All ten result CSVs matched byte for byte when refreshed from the offline snapshot and from the government PDF. |
| Python | Independently compared counts, ranks, ratios, growth, IQR flags and both contribution components. Tested 70 comparisons and 420 scenario records. |
| Excel | All six annual differences are zero. Tested the Jalna illustration with 0%, 5%, 10% and 15% in the workbook calculation engine. Reviewed all three worksheet previews. Used SUMIFS and a lookup. Native Excel testing remains open. |
| Power BI | Checked 45 project and report files against Microsoft JSON schemas and matched 58 field references across 33 visual containers. No overlap or out-of-page coordinates. Geometry checks cover 35 points, 24 rotation settings and 13 tilt settings. |
| Desktop checks | The Windows launcher, Power BI Desktop rendering, live DAX evaluation and PBIX conversion require a Windows test. No PBIX or Desktop screenshots are included. |

See [execution manifest](../outputs/sql_manifest.json) for outputs and their hashes. Test the saved snapshot with `python src/verify.py` from the project root. This command uses Python's standard library.

## Windows acceptance checks for Antigravity

1. Open the project using [Power BI Desktop project support](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview). Open **PowerBI/TestDrift.pbip** and select Refresh. The import model uses embedded M tables. Confirm 105 fact rows. If project support requires a Desktop setting, follow the installed application's policy.
2. On Workload overview, clear selections. Default FY 2023–24 should show 44,920,709 tests, 11,005,226 patients, 4.08 tests per patient and 27.7% growth. Check that the trend still includes three periods.
3. On District review, check three divergence flags and one rate outlier in FY 2023–24. Select Jalna. Confirm 743,129 tests and 113,027 additional tests. For FY 2021–22, annual changes should be blank.
4. On Capacity planning, select FY 2023–24 and Jalna. A 0% assumption gives 743,129 projected tests. A 10% assumption gives approximately 817,442. Clear both controls and check that other districts reappear.
5. In 3D district explorer, rotate from 0° to 45° and 90° and then change tilt. Verify that point positions change and the original district measurements remain fixed. Check the hover text, district selection, full labels, backgrounds and ability to clear filters. Use the adjacent table if marks overlap.
6. Review each page again at fit-to-page and 100%. Fix any unsupported visual properties or clipping. Use Desktop Save As to produce a PBIX copy, reopen it and recheck the figures. Capture real screenshots only after the checks pass.
7. In Excel, test another district, restore Jalna and set Summary C15 to 10%. Check that the chart renders, all six gaps are zero and the review count is three. Record any defects before marking this run complete.

