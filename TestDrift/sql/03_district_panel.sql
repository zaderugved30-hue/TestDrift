SELECT fy_end,district,patients,tests,ROUND(rate,8) AS tests_per_patient,p0 AS prior_patients,
       t0 AS prior_tests,ROUND(patient_growth,8) AS patient_growth,ROUND(test_growth,8) AS test_growth,
       extra AS added_tests,volume_rank,divergent,iqr_flag,
       ROUND(volume_effect,6) AS volume_effect,ROUND(rate_effect,6) AS rate_effect
FROM panel ORDER BY fy_end,district COLLATE "C";
