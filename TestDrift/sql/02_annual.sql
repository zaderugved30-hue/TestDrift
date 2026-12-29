SELECT fy_end, SUM(patients) AS patients,SUM(tests) AS tests,
       ROUND(SUM(tests)::numeric/NULLIF(SUM(patients),0),6) AS weighted_rate,
       SUM(extra) AS added_tests,SUM(divergent) AS divergence_count,
       ROUND(SUM(volume_effect),2) AS volume_effect, ROUND(SUM(rate_effect),2) AS rate_effect
FROM panel GROUP BY fy_end ORDER BY fy_end;
