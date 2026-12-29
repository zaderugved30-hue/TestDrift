SELECT fy_end,district,patients,tests,ROUND(rate,5) AS tests_per_patient,
       ROUND(q1::numeric,5) AS q1, ROUND(q3::numeric,5) AS q3,iqr_flag
FROM panel ORDER BY fy_end,rate DESC,district COLLATE "C";
