-- ETL uchun ajratilgan sxema. Tranzaksiyani Python ochadi va yakunlaydi.
CREATE SCHEMA IF NOT EXISTS jobgram;

CREATE TABLE IF NOT EXISTS jobgram.dim_locations (
    location_id integer PRIMARY KEY,
    location_name text NOT NULL UNIQUE,
    area_type text NOT NULL CHECK (area_type IN ('capital', 'region', 'other'))
);

CREATE TABLE IF NOT EXISTS jobgram.dim_occupations (
    occupation_id integer PRIMARY KEY,
    occupation_name text NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS jobgram.dim_skills (
    skill_id integer PRIMARY KEY,
    skill_name text NOT NULL UNIQUE CHECK (btrim(skill_name) <> '')
);

CREATE TABLE IF NOT EXISTS jobgram.dim_channels (
    channel_id bigint PRIMARY KEY,
    channel_name text NOT NULL
);

CREATE TABLE IF NOT EXISTS jobgram.fact_jobs (
    job_id integer PRIMARY KEY,
    location_id integer NOT NULL REFERENCES jobgram.dim_locations,
    occupation_id integer NOT NULL REFERENCES jobgram.dim_occupations,
    channel_id bigint NOT NULL REFERENCES jobgram.dim_channels,
    created_at date NOT NULL,
    job_name text NOT NULL,
    is_it boolean NOT NULL,
    is_uz boolean NOT NULL,
    imputation_occupation_id integer REFERENCES jobgram.dim_occupations,
    salary_uzs bigint NOT NULL CHECK (salary_uzs > 0),
    salary_method text NOT NULL CHECK (salary_method IN ('reported', 'occupation', 'global')),
    salary_reason text NOT NULL,
    CHECK ((salary_method = 'occupation') = (imputation_occupation_id IS NOT NULL)),
    CHECK ((salary_reason = 'reported') = (salary_method = 'reported'))
);

CREATE TABLE IF NOT EXISTS jobgram.bridge_job_skills (
    job_id integer REFERENCES jobgram.fact_jobs ON DELETE CASCADE,
    skill_id integer REFERENCES jobgram.dim_skills,
    PRIMARY KEY (job_id, skill_id)
);

CREATE TABLE IF NOT EXISTS jobgram.bridge_job_occupations (
    job_id integer REFERENCES jobgram.fact_jobs ON DELETE CASCADE,
    occupation_id integer REFERENCES jobgram.dim_occupations,
    PRIMARY KEY (job_id, occupation_id)
);

CREATE INDEX IF NOT EXISTS jobs_by_location_date ON jobgram.fact_jobs(location_id, created_at);
CREATE INDEX IF NOT EXISTS jobs_by_occupation ON jobgram.fact_jobs(occupation_id);
CREATE INDEX IF NOT EXISTS bridge_by_skill ON jobgram.bridge_job_skills(skill_id, job_id);

-- Faqat shu omborning jadvallari yangilanadi. CASCADE yo‘q.
TRUNCATE jobgram.bridge_job_occupations, jobgram.bridge_job_skills, jobgram.fact_jobs, jobgram.dim_occupations,
         jobgram.dim_skills, jobgram.dim_locations, jobgram.dim_channels;
