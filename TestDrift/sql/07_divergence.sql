SELECT fy_end,district,patients,tests,extra AS added_tests,
       ROUND(patient_growth,8) AS patient_growth,ROUND(test_growth,8) AS test_growth
FROM panel WHERE divergent=1 ORDER BY fy_end,extra DESC,district COLLATE "C";
