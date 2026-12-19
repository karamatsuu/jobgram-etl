-- Tekshiruv xatosi yuklash paytida butun tranzaksiyani bekor qiladi.
DO $check$
BEGIN
    IF NOT EXISTS (SELECT FROM jobgram.fact_jobs)
       OR NOT EXISTS (SELECT FROM jobgram.bridge_job_skills) THEN
        RAISE EXCEPTION 'Bo‘sh ombor';
    END IF;

    IF EXISTS (
        WITH means AS (
            SELECT b.occupation_id, ROUND(AVG(f.salary_uzs)) AS amount
            FROM jobgram.bridge_job_occupations b JOIN jobgram.fact_jobs f USING (job_id)
            WHERE b.occupation_id <> 0 AND f.salary_method = 'reported'
            GROUP BY b.occupation_id
        ), overall AS (
            SELECT ROUND(AVG(salary_uzs)) AS amount FROM jobgram.fact_jobs
            WHERE salary_method = 'reported'
        )
        SELECT FROM jobgram.fact_jobs f CROSS JOIN overall g
        LEFT JOIN means m ON m.occupation_id = f.imputation_occupation_id
        LEFT JOIN jobgram.bridge_job_occupations b
          ON b.job_id = f.job_id AND b.occupation_id = f.imputation_occupation_id
        WHERE (f.salary_method = 'occupation' AND
               (b.job_id IS NULL OR f.salary_uzs IS DISTINCT FROM m.amount))
           OR (f.salary_method = 'global' AND
               (f.salary_uzs IS DISTINCT FROM g.amount OR EXISTS (
                   SELECT FROM jobgram.bridge_job_occupations a JOIN means USING (occupation_id)
                   WHERE a.job_id = f.job_id)))
    ) THEN
        RAISE EXCEPTION 'To‘ldirilgan maosh o‘rtacha qiymatga mos emas';
    END IF;

    IF EXISTS (
        SELECT FROM jobgram.fact_jobs f
        LEFT JOIN jobgram.bridge_job_occupations b USING (job_id, occupation_id)
        WHERE b.job_id IS NULL
    ) THEN
        RAISE EXCEPTION 'Asosiy kasb bog‘lanishi yo‘q';
    END IF;
    IF EXISTS (SELECT FROM jobgram.dim_skills WHERE skill_name ~ '[,;|]') THEN
        RAISE EXCEPTION 'Ajratilmagan ko‘nikma topildi';
    END IF;
END;
$check$;

SELECT COUNT(*) AS vacancies, MIN(created_at) AS first_day, MAX(created_at) AS last_day,
       COUNT(*) FILTER (WHERE salary_method = 'reported') AS reported,
       COUNT(*) FILTER (WHERE salary_method = 'occupation') AS by_occupation,
       COUNT(*) FILTER (WHERE salary_method = 'global') AS by_global,
       (SELECT COUNT(*) FROM jobgram.dim_skills) AS skills,
       (SELECT COUNT(*) FROM jobgram.bridge_job_skills) AS job_skill_pairs
FROM jobgram.fact_jobs;
