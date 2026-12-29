SELECT fy_end,district,extra AS added_tests,ROUND(volume_effect,6) AS volume_effect,
       ROUND(rate_effect,6) AS rate_effect,ROUND(extra-volume_effect-rate_effect,6) AS residual
FROM panel WHERE extra IS NOT NULL ORDER BY fy_end,extra DESC,district COLLATE "C";
