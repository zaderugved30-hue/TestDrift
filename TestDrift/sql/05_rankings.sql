SELECT fy_end,volume_rank,district,tests,patients,
       ROUND(1.0*tests/SUM(tests) OVER (PARTITION BY fy_end),8) AS state_test_share
FROM panel ORDER BY fy_end,volume_rank,district COLLATE "C";
