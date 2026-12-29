# Maharashtra laboratory workload

## Management brief for FY 2023–24

The programme reported 44,920,709 tests, up 27.67% from FY 2022–23. The reported patient count rose 13.06% to 11,005,226. Statewide tests per reported patient rose from 3.61 to 4.08. The figures reflect programme activity, and patients may appear more than once.

![Growth indexed to FY 2021–22](../outputs/eda/01_growth.png)

### 1. Review reporting and test mix in three districts

| District | Patients | Tests | Additional tests |
|---|---:|---:|---:|
| Jalna | −4.11% | +17.94% | 113,027 |
| Nandurbar | −0.10% | +14.08% | 101,743 |
| Osmanabad | −3.88% | +2.93% | 21,575 |

The first two numerical columns compare annual growth. Jalna's test volume would have fallen by about 25,917 at its earlier tests-per-patient rate. The higher rate accounts for roughly 138,944 tests in the opposite direction. Together the two changes give 113,027 more tests.

Ask the programme reporting team to compare participating facilities and patient definitions across years. Ask the district lab leads for counts by test type and referral source. Nandurbar's patient decrease was only 235, so a modest reporting difference could alter its classification.

![Growth comparison across all districts](../outputs/eda/02_divergence.png)

### 2. Investigate capacity in districts with large increases

Statewide volume rose by 9,736,154 tests. Applying each district's earlier testing rate to its patient change accounts for 4,739,303 tests. The remaining 4,996,851 are associated with changes in tests per patient. This is arithmetic attribution. It does not identify clinical causes.

Nashik added 1,086,453 tests. About 656,023 correspond to the change in its testing rate. In Thane, about 648,457 of 669,707 additional tests correspond to higher patient volume. Compare test mix, processing time and turnaround in Nashik. Check collection-point throughput and staffing rosters in Thane.

![Volume and rate contributions](../outputs/eda/03_drivers.png)

### 3. Confirm the small denominator in Mumbai City

Mumbai City was the only district outside the annual 1.5×IQR limits in all three years. In FY 2023–24, 34,826 tests and 2,621 reported patients give 13.29 tests per patient. Confirm the programme's facility coverage there. Removing that row for a sensitivity check changes the statewide rate from 4.0818 to 4.0796. The row remains in every main result.

![Testing intensity across the three periods](../outputs/eda/04_spread.png)

### Use the capacity scenario for planning

Assuming 10% more reported patients at unchanged testing intensity, Maharashtra would handle about 4,492,071 additional tests on the FY 2023–24 base. This is an illustrative workload. Procurement recommendations would require test-level costs, time per test, operating hours, downtime and existing capacity.

### Interview summary

“I used three years of Maharashtra laboratory programme data to check why test counts rose faster than patient counts. I verified the district totals, ran ten PostgreSQL queries and cross-checked the results in Python. I found three districts where tests rose while reported patients fell. I separated the contribution of patient numbers from the change in tests per patient. The next step for an operations team is to check test mix and reporting coverage before making staffing or equipment decisions.”

[Source tables](https://cdnbbsr.s3waas.gov.in/s3feecee9f1643651799ede2740927317a/uploads/2025/08/2025081946322959.pdf#page=88) · [Annual breakdown](../outputs/sql/02_annual.csv) · [District effects](../outputs/sql/06_drivers.csv)

