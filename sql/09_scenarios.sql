SELECT fy_end,district,tests,assumed_growth,
       ROUND(tests * assumed_growth,2) AS incremental_tests,
       ROUND(tests * (1+assumed_growth),2) AS projected_tests
FROM panel CROSS JOIN (VALUES (0.00),(0.05),(0.10),(0.15)) AS s(assumed_growth)
ORDER BY fy_end,district COLLATE "C",assumed_growth;
