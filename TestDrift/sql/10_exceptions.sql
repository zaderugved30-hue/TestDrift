SELECT fy_end,district,patients,tests FROM panel
WHERE patients IS NULL OR tests IS NULL OR patients<=0 OR tests<0 OR district IS NULL
   OR (fy_end>2022 AND y0 IS DISTINCT FROM fy_end-1)
   OR ABS(extra-volume_effect-rate_effect)>0.01 ORDER BY fy_end,district COLLATE "C";
