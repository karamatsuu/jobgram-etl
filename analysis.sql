-- 1. Dasturiy ta’minot sohasidagi top-5 ko‘nikma.
-- Bitta e’lon har bir ko‘nikma uchun ko‘pi bilan bir marta sanaladi.
SELECT s.skill_name, COUNT(DISTINCT f.job_id) AS vacancies
FROM jobgram.fact_jobs f
JOIN jobgram.bridge_job_skills b ON b.job_id = f.job_id
JOIN jobgram.dim_skills s ON s.skill_id = b.skill_id
WHERE f.is_it AND f.is_uz
GROUP BY s.skill_id, s.skill_name
ORDER BY vacancies DESC, s.skill_name COLLATE "C"
LIMIT 5;

-- 2a. Toshkent shahrining viloyatlarga nisbatan o‘rtacha maosh farqi.
-- Avval to‘liq qatorlar, keyin faqat bevosita o‘qilgan maoshlar.
WITH samples AS (
    SELECT 'all' AS sample, l.area_type, f.salary_uzs
    FROM jobgram.fact_jobs f
    JOIN jobgram.dim_locations l ON l.location_id = f.location_id
    UNION ALL
    SELECT 'reported', l.area_type, f.salary_uzs
    FROM jobgram.fact_jobs f
    JOIN jobgram.dim_locations l ON l.location_id = f.location_id
    WHERE f.salary_method = 'reported'
), averages AS (
    SELECT sample,
           COUNT(*) FILTER (WHERE area_type = 'capital') AS city_n,
           COUNT(*) FILTER (WHERE area_type = 'region') AS regions_n,
           AVG(salary_uzs) FILTER (WHERE area_type = 'capital') AS city,
           AVG(salary_uzs) FILTER (WHERE area_type = 'region') AS regions
    FROM samples
    GROUP BY sample
)
SELECT sample, city_n, regions_n, ROUND(city) AS city_uzs, ROUND(regions) AS regions_uzs,
       ROUND(100.0 * (city - regions) / NULLIF(regions, 0), 2) AS gap_pct
FROM averages
ORDER BY sample;

-- 2b. Har biri 14 kun. O‘sish = 100 × (ikkinchi son − birinchi son) / birinchi son.
WITH periods AS (
    SELECT l.location_name,
           COUNT(*) FILTER (WHERE f.created_at < DATE '2024-11-17') AS first_n,
           COUNT(*) FILTER (WHERE f.created_at >= DATE '2024-11-17') AS second_n
    FROM jobgram.fact_jobs f
    JOIN jobgram.dim_locations l ON l.location_id = f.location_id
    WHERE l.area_type = 'region'
      AND f.created_at BETWEEN DATE '2024-11-03' AND DATE '2024-11-30'
    GROUP BY l.location_id, l.location_name
)
SELECT location_name, first_n, second_n, second_n - first_n AS change_n,
       ROUND(100.0 * (second_n - first_n) / NULLIF(first_n, 0), 2) AS growth_pct
FROM periods
ORDER BY growth_pct DESC NULLS LAST, change_n DESC, location_name;

-- 3. Eng kam vakansiyali kasblar ichida qaysi biri yuqori maosh taklif qilgan?
-- Kamida bitta bevosita o‘qilgan maosh bo‘lishi shart.
WITH stats AS (
    SELECT o.occupation_name, COUNT(*) AS vacancies,
           COUNT(*) FILTER (WHERE f.salary_method = 'reported') AS salary_n,
           AVG(f.salary_uzs) FILTER (WHERE f.salary_method = 'reported') AS avg_pay
    FROM jobgram.fact_jobs f
    JOIN jobgram.dim_occupations o ON o.occupation_id = f.occupation_id
    WHERE o.occupation_id <> 0
    GROUP BY o.occupation_id, o.occupation_name
)
SELECT occupation_name, vacancies, salary_n, ROUND(avg_pay) AS avg_uzs
FROM stats
WHERE salary_n > 0
ORDER BY vacancies, avg_pay DESC, occupation_name COLLATE "C"
LIMIT 5;

-- 3b. 5–30 ta vakansiya va kamida 5 ta maosh bilan natija qanday o‘zgaradi?
SELECT o.occupation_name, COUNT(*) AS vacancies,
       COUNT(*) FILTER (WHERE f.salary_method = 'reported') AS salary_n,
       COUNT(*) FILTER (WHERE f.salary_method = 'reported' AND f.is_uz) AS uz_salary_n,
       ROUND(AVG(f.salary_uzs) FILTER (WHERE f.salary_method = 'reported')) AS avg_uzs
FROM jobgram.fact_jobs f
JOIN jobgram.dim_occupations o ON o.occupation_id = f.occupation_id
WHERE o.occupation_id <> 0
  AND o.occupation_name NOT LIKE 'various %'
GROUP BY o.occupation_id, o.occupation_name
HAVING COUNT(*) BETWEEN 5 AND 30
   AND COUNT(*) FILTER (WHERE f.salary_method = 'reported') >= 5
ORDER BY avg_uzs DESC, vacancies, o.occupation_name COLLATE "C"
LIMIT 5;

-- 4. Kamida 30 ta vakansiya bergan kanallar orasidagi sifat ulushi.
-- Mezon: e’londan o‘qilgan 8 mln so‘m yoki ko‘proq va kamida 3 noyob ko‘nikma.
WITH skills AS (
    SELECT job_id, COUNT(*) AS n
    FROM jobgram.bridge_job_skills
    GROUP BY job_id
), totals AS (
    SELECT c.channel_name, COUNT(*) AS vacancies,
           COUNT(*) FILTER (WHERE f.salary_method = 'reported'
                             AND f.salary_uzs >= 8000000 AND s.n >= 3) AS quality_n
    FROM jobgram.fact_jobs f
    JOIN jobgram.dim_channels c ON c.channel_id = f.channel_id
    LEFT JOIN skills s ON s.job_id = f.job_id
    WHERE c.channel_id <> 0
    GROUP BY c.channel_id, c.channel_name
    HAVING COUNT(*) >= 30
)
SELECT channel_name, vacancies, quality_n,
       ROUND(100.0 * quality_n / vacancies, 2) AS quality_pct
FROM totals
ORDER BY quality_pct DESC, quality_n DESC, channel_name;

-- 5. Qaysi keng tarqalgan kasblarda izohlash mumkin bo‘lgan maosh ko‘proq berilgan?
SELECT o.occupation_name, COUNT(*) AS vacancies,
       COUNT(*) FILTER (WHERE f.salary_method = 'reported') AS reported_n,
       ROUND(100.0 * COUNT(*) FILTER (WHERE f.salary_method = 'reported') /
             COUNT(*), 2) AS reported_pct
FROM jobgram.fact_jobs f
JOIN jobgram.dim_occupations o ON o.occupation_id = f.occupation_id
WHERE o.occupation_id <> 0
GROUP BY o.occupation_id, o.occupation_name
HAVING COUNT(*) >= 100
ORDER BY reported_pct DESC, vacancies DESC, o.occupation_name
LIMIT 5;
