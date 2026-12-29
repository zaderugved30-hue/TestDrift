SELECT fy_end,district,dp AS added_patients,extra AS added_tests,
       ROUND(patient_growth,8) AS patient_growth, ROUND(test_growth,8) AS test_growth,
       ROUND(rate-1.0*t0/NULLIF(p0,0),6) AS change_in_rate
FROM panel WHERE fy_end=y0+1 ORDER BY fy_end,district COLLATE "C";
