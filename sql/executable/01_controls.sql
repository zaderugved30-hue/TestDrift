-- TestDrift | one row per programme district and year ending March.
-- Source: Maharashtra PHD, March 2025, printed pp. 85–87. See data/provenance.json.
WITH base(fy_end, district, patients, tests) AS (
 VALUES
  (2022, 'Ahmadnagar', 248815, 697900),
  (2022, 'Akola', 141884, 478883),
  (2022, 'Amravati', 339909, 1199445),
  (2022, 'Aurangabad', 207937, 773290),
  (2022, 'Beed', 177451, 420929),
  (2022, 'Bhandara', 182888, 621754),
  (2022, 'Buldhana', 182660, 377230),
  (2022, 'Chandrapur', 325756, 959947),
  (2022, 'Dhule', 167882, 385815),
  (2022, 'Gadchiroli', 181381, 838527),
  (2022, 'Gondia', 218839, 661967),
  (2022, 'Hingoli', 73008, 164736),
  (2022, 'Jalgaon', 320928, 862039),
  (2022, 'Jalna', 156765, 558624),
  (2022, 'Kolhapur', 516268, 1554321),
  (2022, 'Latur', 180656, 780071),
  (2022, 'Mumbai City', 1199, 14274),
  (2022, 'Nagpur', 290049, 1076343),
  (2022, 'Nanded', 253969, 726960),
  (2022, 'Nandurbar', 185907, 513962),
  (2022, 'Nashik', 538066, 1976144),
  (2022, 'Osmanabad', 191947, 720334),
  (2022, 'Palghar', 222040, 796930),
  (2022, 'Parbhani', 135169, 368913),
  (2022, 'Pune', 417090, 1854188),
  (2022, 'Raigad', 201676, 1007226),
  (2022, 'Ratnagiri', 191154, 799503),
  (2022, 'Sangli', 224420, 960112),
  (2022, 'Satara', 224817, 945347),
  (2022, 'Sindhudurg', 140942, 556323),
  (2022, 'Solapur', 310791, 842979),
  (2022, 'Thane', 299175, 1428236),
  (2022, 'Wardha', 242376, 745020),
  (2022, 'Washim', 85042, 254933),
  (2022, 'Yavatmal', 212030, 656120),
  (2023, 'Ahmadnagar', 316482, 987764),
  (2023, 'Akola', 172573, 638165),
  (2023, 'Amravati', 351879, 1224050),
  (2023, 'Aurangabad', 273009, 1068705),
  (2023, 'Beed', 213194, 499901),
  (2023, 'Bhandara', 228090, 848782),
  (2023, 'Buldhana', 207163, 463221),
  (2023, 'Chandrapur', 371276, 1240998),
  (2023, 'Dhule', 176405, 440262),
  (2023, 'Gadchiroli', 209753, 950101),
  (2023, 'Gondia', 257344, 864982),
  (2023, 'Hingoli', 96794, 231808),
  (2023, 'Jalgaon', 347813, 1017630),
  (2023, 'Jalna', 206602, 630102),
  (2023, 'Kolhapur', 590416, 1905071),
  (2023, 'Latur', 222077, 1059963),
  (2023, 'Mumbai City', 1897, 27093),
  (2023, 'Nagpur', 381860, 1697210),
  (2023, 'Nanded', 314685, 916646),
  (2023, 'Nandurbar', 233295, 722659),
  (2023, 'Nashik', 712218, 2937608),
  (2023, 'Osmanabad', 222903, 737217),
  (2023, 'Palghar', 309337, 1154099),
  (2023, 'Parbhani', 156047, 448059),
  (2023, 'Pune', 515491, 2063730),
  (2023, 'Raigad', 276461, 1372130),
  (2023, 'Ratnagiri', 214691, 868009),
  (2023, 'Sangli', 270140, 1088021),
  (2023, 'Satara', 271456, 1003816),
  (2023, 'Sindhudurg', 150616, 648975),
  (2023, 'Solapur', 368022, 1070409),
  (2023, 'Thane', 431634, 2142566),
  (2023, 'Wardha', 267527, 892564),
  (2023, 'Washim', 104066, 312050),
  (2023, 'Yavatmal', 290978, 1010189),
  (2024, 'Ahmadnagar', 382280, 1335663),
  (2024, 'Akola', 186050, 776695),
  (2024, 'Amravati', 382356, 1576504),
  (2024, 'Aurangabad', 299472, 1393217),
  (2024, 'Beed', 269475, 717436),
  (2024, 'Bhandara', 256565, 1082296),
  (2024, 'Buldhana', 256533, 732626),
  (2024, 'Chandrapur', 411222, 1563458),
  (2024, 'Dhule', 215635, 580552),
  (2024, 'Gadchiroli', 239577, 1117943),
  (2024, 'Gondia', 276883, 952516),
  (2024, 'Hingoli', 109106, 300464),
  (2024, 'Jalgaon', 407949, 1353303),
  (2024, 'Jalna', 198104, 743129),
  (2024, 'Kolhapur', 635339, 2287887),
  (2024, 'Latur', 244903, 1260406),
  (2024, 'Mumbai City', 2621, 34826),
  (2024, 'Nagpur', 451601, 2239091),
  (2024, 'Nanded', 335544, 1102181),
  (2024, 'Nandurbar', 233060, 824402),
  (2024, 'Nashik', 816575, 4024061),
  (2024, 'Osmanabad', 214265, 758792),
  (2024, 'Palghar', 369141, 1452386),
  (2024, 'Parbhani', 163636, 562953),
  (2024, 'Pune', 575213, 2543527),
  (2024, 'Raigad', 342721, 1891971),
  (2024, 'Ratnagiri', 222736, 1066594),
  (2024, 'Sangli', 302766, 1337527),
  (2024, 'Satara', 318111, 1351388),
  (2024, 'Sindhudurg', 177472, 842164),
  (2024, 'Solapur', 408006, 1359165),
  (2024, 'Thane', 562270, 2812273),
  (2024, 'Wardha', 279369, 1153119),
  (2024, 'Washim', 129068, 504772),
  (2024, 'Yavatmal', 329602, 1285422)
), h AS (
 SELECT *, 1.0*tests/NULLIF(patients,0) AS rate,
        LAG(fy_end) OVER w AS y0, LAG(patients) OVER w AS p0, LAG(tests) OVER w AS t0
 FROM base WINDOW w AS (PARTITION BY district ORDER BY fy_end)
), changes AS (
 SELECT *, CASE WHEN y0=fy_end-1 THEN tests-t0 END AS extra,
        CASE WHEN y0=fy_end-1 THEN patients-p0 END AS dp,
        DENSE_RANK() OVER (PARTITION BY fy_end ORDER BY tests DESC) AS volume_rank
 FROM h
), ratios AS (
 SELECT *, 1.0*dp/NULLIF(p0,0) AS patient_growth,
        1.0*extra/NULLIF(t0,0) AS test_growth,
        1.0*dp*t0/NULLIF(p0,0) AS volume_effect,
        CASE WHEN extra>0 AND dp<0 THEN 1 ELSE 0 END AS divergent
 FROM changes
), limits AS (
 SELECT fy_end, percentile_cont(0.25) WITHIN GROUP (ORDER BY rate) AS q1,
        percentile_cont(0.75) WITHIN GROUP (ORDER BY rate) AS q3
 FROM ratios GROUP BY fy_end
), panel AS (
 SELECT r.*, extra-volume_effect AS rate_effect, q1,q3,
        CASE WHEN rate<q1-1.5*(q3-q1) OR rate>q3+1.5*(q3-q1) THEN 1 ELSE 0 END AS iqr_flag
 FROM ratios r JOIN limits USING(fy_end)
)

SELECT fy_end, COUNT(*) AS rows_seen, COUNT(DISTINCT district) AS unique_districts,
       SUM(patients) AS patients, SUM(tests) AS tests,
       CASE WHEN COUNT(*)=35 AND COUNT(DISTINCT district)=35
            AND MIN(patients)>0 AND MIN(tests)>=0 AND COUNT(patients)=35 AND COUNT(tests)=35
            AND SUM(patients)=expected_p AND SUM(tests)=expected_t THEN 'PASS' ELSE 'REVIEW' END AS status
FROM base JOIN (VALUES (2022,7990886,27579325),(2023,9734194,35184555),(2024,11005226,44920709))
     AS check_totals(fy_end,expected_p,expected_t) USING(fy_end)
GROUP BY fy_end,expected_p,expected_t ORDER BY fy_end
;
