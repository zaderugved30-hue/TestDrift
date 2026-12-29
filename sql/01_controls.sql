SELECT fy_end, COUNT(*) AS rows_seen, COUNT(DISTINCT district) AS unique_districts,
       SUM(patients) AS patients, SUM(tests) AS tests,
       CASE WHEN COUNT(*)=35 AND COUNT(DISTINCT district)=35
            AND MIN(patients)>0 AND MIN(tests)>=0 AND COUNT(patients)=35 AND COUNT(tests)=35
            AND SUM(patients)=expected_p AND SUM(tests)=expected_t THEN 'PASS' ELSE 'REVIEW' END AS status
FROM base JOIN (VALUES (2022,7990886,27579325),(2023,9734194,35184555),(2024,11005226,44920709))
     AS check_totals(fy_end,expected_p,expected_t) USING(fy_end)
GROUP BY fy_end,expected_p,expected_t ORDER BY fy_end;
