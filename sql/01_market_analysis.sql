SELECT COUNT(*) AS total_job_records
FROM public.jobs;
-- 2.2 - Overall market KPIs

SELECT
    COUNT(*) AS total_jobs,

    COUNT(*) FILTER (
        WHERE is_tech_role IS TRUE
    ) AS technical_jobs,

    COUNT(*) FILTER (
        WHERE fresher_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(*) FILTER (
        WHERE fresher_tech_eligible IS TRUE
    ) AS fresher_technical_jobs,

    COUNT(*) FILTER (
        WHERE early_career_tech_eligible IS TRUE
    ) AS early_career_technical_jobs,

    COUNT(*) FILTER (
        WHERE salary_available IS TRUE
    ) AS salary_available_jobs,

    COUNT(*) FILTER (
        WHERE salary_model_eligible IS TRUE
    ) AS salary_model_jobs

FROM public.jobs;
-- 2.3 - Job domain distribution

SELECT
    job_domain,
    COUNT(*) AS total_jobs,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM public.jobs),
        2
    ) AS percentage

FROM public.jobs

GROUP BY job_domain

ORDER BY total_jobs DESC;   
-- 2.4 - Data availability analysis

SELECT
    COUNT(*) AS total_jobs,

    ROUND(
        COUNT(*) FILTER (
            WHERE salary_available IS TRUE
        ) * 100.0 / COUNT(*), 2
    ) AS salary_coverage,

    ROUND(
        COUNT(*) FILTER (
            WHERE experience_available IS TRUE
        ) * 100.0 / COUNT(*), 2
    ) AS experience_coverage,

    ROUND(
        COUNT(*) FILTER (
            WHERE skills_available IS TRUE
        ) * 100.0 / COUNT(*), 2
    ) AS skills_coverage,

    ROUND(
        COUNT(*) FILTER (
            WHERE rating_available IS TRUE
        ) * 100.0 / COUNT(*), 2
    ) AS rating_coverage

FROM public.jobs;              
-- 3.1 - Top 10 classified job categories

SELECT
    job_category,
    COUNT(*) AS total_jobs

FROM public.jobs

WHERE job_category <> 'Other / Unclassified'

GROUP BY job_category

ORDER BY total_jobs DESC

LIMIT 10;
-- 3.2 - Technical job category demand

SELECT
    job_category,
    COUNT(*) AS technical_jobs,

    ROUND(
        COUNT(*) * 100.0 /
        (
            SELECT COUNT(*)
            FROM public.jobs
            WHERE is_tech_role IS TRUE
        ),
        2
    ) AS demand_percentage

FROM public.jobs

WHERE is_tech_role IS TRUE

GROUP BY job_category

ORDER BY technical_jobs DESC;
-- 3.3 - Fresher opportunities by technical category

SELECT
    job_category,

    COUNT(*) AS total_technical_jobs,

    COUNT(*) FILTER (
        WHERE fresher_tech_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(*) FILTER (
        WHERE early_career_tech_eligible IS TRUE
    ) AS early_career_jobs,

    ROUND(
        COUNT(*) FILTER (
            WHERE fresher_tech_eligible IS TRUE
        ) * 100.0 /
        NULLIF(
            COUNT(*) FILTER (
                WHERE experience_available IS TRUE
            ), 0
        ),
        2
    ) AS fresher_percentage

FROM public.jobs

WHERE is_tech_role IS TRUE

GROUP BY job_category

ORDER BY fresher_jobs DESC;
-- 3.4 - Job classification coverage

SELECT
    classification_source,

    COUNT(*) AS total_jobs,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM public.jobs),
        2
    ) AS percentage

FROM public.jobs

GROUP BY classification_source

ORDER BY total_jobs DESC;
-- 4.1 - Top 15 locations by overall job demand

SELECT
    city,
    COUNT(DISTINCT record_id) AS total_jobs

FROM public.job_locations

GROUP BY city

ORDER BY total_jobs DESC, city

LIMIT 15;
-- 4.2 - Top 10 locations for technical jobs

SELECT
    l.city,
    COUNT(DISTINCT j.record_id) AS technical_jobs

FROM public.jobs AS j

INNER JOIN public.job_locations AS l
    ON j.record_id = l.record_id

WHERE j.is_tech_role IS TRUE

GROUP BY l.city

ORDER BY technical_jobs DESC, l.city

LIMIT 10;
-- 4.3 - Best locations for technical freshers

SELECT
    l.city,

    COUNT(DISTINCT j.record_id)
        AS technical_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.fresher_tech_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.early_career_tech_eligible IS TRUE
    ) AS early_career_jobs

FROM public.jobs AS j

INNER JOIN public.job_locations AS l
    ON j.record_id = l.record_id

WHERE j.is_tech_role IS TRUE

GROUP BY l.city

HAVING COUNT(DISTINCT j.record_id) FILTER (
    WHERE j.fresher_tech_eligible IS TRUE
) > 0

ORDER BY fresher_jobs DESC, l.city

LIMIT 15;
-- 4.4 - AI, ML and Data Analytics location demand

SELECT
    l.city,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.job_category = 'AI & Machine Learning'
    ) AS ai_ml_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.job_category = 'Data Analytics & BI'
    ) AS data_analytics_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.job_category = 'Data Engineering'
    ) AS data_engineering_jobs,

    COUNT(DISTINCT j.record_id) AS total_ai_data_jobs

FROM public.jobs AS j

INNER JOIN public.job_locations AS l
    ON j.record_id = l.record_id

WHERE j.job_category IN (
    'AI & Machine Learning',
    'Data Analytics & BI',
    'Data Engineering'
)

GROUP BY l.city

ORDER BY total_ai_data_jobs DESC, l.city

LIMIT 10;
-- 4.5 - Validate location intelligence

SELECT
    COUNT(*) AS total_location_records,

    COUNT(DISTINCT record_id)
        AS jobs_with_locations,

    COUNT(DISTINCT city)
        AS unique_locations,

    COUNT(*) -
    COUNT(DISTINCT (record_id, city))
        AS duplicate_combinations

FROM public.job_locations;
-- 5.1 - Top 20 in-demand skills

SELECT
    skill,
    COUNT(DISTINCT record_id) AS total_jobs,

    ROUND(
        COUNT(DISTINCT record_id) * 100.0 /
        (
            SELECT COUNT(*)
            FROM public.jobs
            WHERE skills_available IS TRUE
        ), 2
    ) AS demand_percentage

FROM public.job_skills

GROUP BY skill

ORDER BY total_jobs DESC, skill

LIMIT 20;
-- 5.2 - Top 20 skills in technical jobs

SELECT
    s.skill,

    COUNT(DISTINCT j.record_id)
        AS technical_jobs,

    ROUND(
        COUNT(DISTINCT j.record_id) * 100.0 /
        (
            SELECT COUNT(*)
            FROM public.jobs
            WHERE is_tech_role IS TRUE
            AND skills_available IS TRUE
        ), 2
    ) AS demand_percentage

FROM public.jobs AS j

INNER JOIN public.job_skills AS s
    ON j.record_id = s.record_id

WHERE j.is_tech_role IS TRUE

GROUP BY s.skill

ORDER BY technical_jobs DESC, s.skill

LIMIT 20;
-- 5.3 - Most in-demand skills for technical freshers

SELECT
    s.skill,

    COUNT(DISTINCT j.record_id)
        AS fresher_jobs,

    ROUND(
        COUNT(DISTINCT j.record_id) * 100.0 /
        (
            SELECT COUNT(*)
            FROM public.jobs
            WHERE fresher_tech_eligible IS TRUE
            AND skills_available IS TRUE
        ), 2
    ) AS demand_percentage

FROM public.jobs AS j

INNER JOIN public.job_skills AS s
    ON j.record_id = s.record_id

WHERE j.fresher_tech_eligible IS TRUE

GROUP BY s.skill

ORDER BY fresher_jobs DESC, s.skill

LIMIT 20;
-- 5.4 - AI, ML and Data Analytics skill demand

SELECT
    s.skill,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.job_category = 'AI & Machine Learning'
    ) AS ai_ml_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.job_category = 'Data Analytics & BI'
    ) AS data_analytics_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.job_category = 'Data Engineering'
    ) AS data_engineering_jobs,

    COUNT(DISTINCT j.record_id)
        AS total_ai_data_jobs

FROM public.jobs AS j

INNER JOIN public.job_skills AS s
    ON j.record_id = s.record_id

WHERE j.job_category IN (
    'AI & Machine Learning',
    'Data Analytics & BI',
    'Data Engineering'
)

GROUP BY s.skill

ORDER BY total_ai_data_jobs DESC, s.skill

LIMIT 25;
-- 5.5 - Top 5 skills for each technical category

WITH skill_demand AS (

    SELECT
        j.job_category,
        s.skill,

        COUNT(DISTINCT j.record_id)
            AS total_jobs

    FROM public.jobs AS j

    INNER JOIN public.job_skills AS s
        ON j.record_id = s.record_id

    WHERE j.is_tech_role IS TRUE

    GROUP BY j.job_category, s.skill

),

ranked_skills AS (

    SELECT
        job_category,
        skill,
        total_jobs,

        ROW_NUMBER() OVER (
            PARTITION BY job_category
            ORDER BY total_jobs DESC, skill
        ) AS skill_rank

    FROM skill_demand

)

SELECT
    job_category,
    skill,
    total_jobs,
    skill_rank

FROM ranked_skills

WHERE skill_rank <= 5

ORDER BY job_category, skill_rank;
-- 5.6 - Validate skill intelligence

SELECT
    COUNT(*) AS total_skill_records,

    COUNT(DISTINCT skill)
        AS unique_skill_labels,

    COUNT(DISTINCT record_id)
        AS jobs_with_skills,

    COUNT(*) -
    COUNT(DISTINCT (record_id, skill))
        AS duplicate_combinations

FROM public.job_skills;
-- 6.1 - Overall fresher opportunity analysis

SELECT
    COUNT(*) AS total_jobs,

    COUNT(*) FILTER (
        WHERE fresher_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(*) FILTER (
        WHERE early_career_eligible IS TRUE
    ) AS early_career_jobs,

    COUNT(*) FILTER (
        WHERE fresher_tech_eligible IS TRUE
    ) AS fresher_technical_jobs,

    COUNT(*) FILTER (
        WHERE early_career_tech_eligible IS TRUE
    ) AS early_career_technical_jobs

FROM public.jobs;
-- 6.2 - Experience level distribution

SELECT
    experience_level,

    COUNT(*) AS total_jobs,

    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM public.jobs),
        2
    ) AS percentage

FROM public.jobs

GROUP BY experience_level

ORDER BY total_jobs DESC;
-- 6.3 - Early-career technical skill demand

SELECT
    s.skill,

    COUNT(DISTINCT j.record_id)
        AS total_jobs

FROM public.jobs AS j

INNER JOIN public.job_skills AS s
    ON j.record_id = s.record_id

WHERE j.early_career_tech_eligible IS TRUE

GROUP BY s.skill

ORDER BY total_jobs DESC, s.skill

LIMIT 20;
-- 6.4 - Companies advertising technical fresher roles

SELECT
    company_name,

    COUNT(*) FILTER (
        WHERE fresher_tech_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(*) FILTER (
        WHERE early_career_tech_eligible IS TRUE
    ) AS early_career_jobs

FROM public.jobs

WHERE is_tech_role IS TRUE
AND company_name <> 'Unknown'

GROUP BY company_name

HAVING COUNT(*) FILTER (
    WHERE fresher_tech_eligible IS TRUE
) > 0

ORDER BY fresher_jobs DESC,
         early_career_jobs DESC,
         company_name

LIMIT 15;
-- STEP 7 - CONSOLIDATED SALARY INTELLIGENCE

WITH salary_data AS (

    SELECT *
    FROM public.jobs
    WHERE salary_model_eligible IS TRUE

),

-- 7.1 Salary availability

salary_availability AS (

    SELECT
        COUNT(*) AS total_jobs,

        COUNT(*) FILTER (
            WHERE salary_available IS TRUE
        ) AS salary_available_jobs,

        COUNT(*) FILTER (
            WHERE salary_available IS NOT TRUE
        ) AS salary_unavailable_jobs,

        COUNT(*) FILTER (
            WHERE salary_available IS TRUE
            AND is_tech_role IS TRUE
        ) AS technical_salary_jobs,

        COUNT(*) FILTER (
            WHERE salary_model_eligible IS TRUE
        ) AS model_eligible_jobs

    FROM public.jobs

),

-- 7.2 Salary statistics

salary_statistics AS (

    SELECT
        COUNT(*) AS total_records,

        ROUND(MIN(average_salary_lpa)::numeric, 2)
            AS minimum_salary,

        ROUND(MAX(average_salary_lpa)::numeric, 2)
            AS maximum_salary,

        ROUND(AVG(average_salary_lpa)::numeric, 2)
            AS mean_salary,

        ROUND(
            (PERCENTILE_CONT(0.5)
            WITHIN GROUP (
                ORDER BY average_salary_lpa
            ))::numeric, 2
        ) AS median_salary

    FROM salary_data

),

-- 7.3 Category-wise salary

category_salary AS (

    SELECT
        job_category,
        COUNT(*) AS salary_records,

        ROUND(AVG(average_salary_lpa)::numeric, 2)
            AS mean_salary_lpa,

        ROUND(
            (PERCENTILE_CONT(0.5)
            WITHIN GROUP (
                ORDER BY average_salary_lpa
            ))::numeric, 2
        ) AS median_salary_lpa

    FROM salary_data

    GROUP BY job_category

    HAVING COUNT(*) >= 20

),

-- 7.4 Experience-wise salary

experience_salary AS (

    SELECT
        experience_level,
        COUNT(*) AS salary_records,

        ROUND(AVG(average_salary_lpa)::numeric, 2)
            AS mean_salary_lpa,

        ROUND(
            (PERCENTILE_CONT(0.5)
            WITHIN GROUP (
                ORDER BY average_salary_lpa
            ))::numeric, 2
        ) AS median_salary_lpa

    FROM salary_data

    GROUP BY experience_level

),

-- 7.5 Location-wise salary

location_salary AS (

    SELECT
        l.city,

        COUNT(DISTINCT j.record_id)
            AS salary_records,

        ROUND(AVG(j.average_salary_lpa)::numeric, 2)
            AS mean_salary_lpa,

        ROUND(
            (PERCENTILE_CONT(0.5)
            WITHIN GROUP (
                ORDER BY j.average_salary_lpa
            ))::numeric, 2
        ) AS median_salary_lpa

    FROM salary_data AS j

    INNER JOIN public.job_locations AS l
        ON j.record_id = l.record_id

    GROUP BY l.city

    HAVING COUNT(DISTINCT j.record_id) >= 20

    ORDER BY median_salary_lpa DESC, l.city

    LIMIT 15

),

-- 7.6 Model dataset validation

model_validation AS (

    SELECT
        COUNT(*) AS eligible_records,

        COUNT(*) FILTER (
            WHERE fresher_tech_eligible IS TRUE
        ) AS fresher_records,

        COUNT(*) FILTER (
            WHERE early_career_tech_eligible IS TRUE
        ) AS early_career_records,

        COUNT(*) FILTER (
            WHERE average_salary_lpa IS NULL
        ) AS missing_targets,

        COUNT(*) FILTER (
            WHERE minimum_experience_years IS NULL
        ) AS missing_experience,

        COUNT(*) FILTER (
            WHERE duplicate_job_id IS TRUE
        ) AS duplicate_records,

        COUNT(*) FILTER (
            WHERE is_tech_role IS NOT TRUE
        ) AS non_technical_records,

        COUNT(*) FILTER (
            WHERE average_salary_lpa
            NOT BETWEEN 1 AND 100
        ) AS outside_salary_range

    FROM salary_data

)

-- Final consolidated report

SELECT

    '7.1 - Salary Availability' AS analysis,
    jsonb_agg(to_jsonb(t)) AS result
FROM salary_availability AS t

UNION ALL

SELECT
    '7.2 - Salary Statistics',
    jsonb_agg(to_jsonb(t))
FROM salary_statistics AS t

UNION ALL

SELECT
    '7.3 - Category Salary',
    jsonb_agg(
        to_jsonb(t)
        ORDER BY median_salary_lpa DESC, job_category
    )
FROM category_salary AS t

UNION ALL

SELECT
    '7.4 - Experience Salary',
    jsonb_agg(
        to_jsonb(t)
        ORDER BY mean_salary_lpa
    )
FROM experience_salary AS t

UNION ALL

SELECT
    '7.5 - Location Salary',
    jsonb_agg(
        to_jsonb(t)
        ORDER BY median_salary_lpa DESC, city
    )
FROM location_salary AS t

UNION ALL

SELECT
    '7.6 - Model Validation',
    jsonb_agg(to_jsonb(t))
FROM model_validation AS t

ORDER BY analysis;
-- STEP 8 - CONSOLIDATED COMPANY INTELLIGENCE

WITH company_demand AS (

    -- 8.1 Overall company demand

    SELECT
        company_name,
        COUNT(*) AS total_jobs

    FROM public.jobs

    WHERE company_name <> 'Unknown'

    GROUP BY company_name

    ORDER BY total_jobs DESC, company_name

    LIMIT 15

),

technical_company_demand AS (

    -- 8.2 Technical company demand

    SELECT
        company_name,
        COUNT(*) AS technical_jobs

    FROM public.jobs

    WHERE is_tech_role IS TRUE
    AND company_name <> 'Unknown'

    GROUP BY company_name

    ORDER BY technical_jobs DESC, company_name

    LIMIT 15

),

fresher_company_demand AS (

    -- 8.3 Fresher company demand

    SELECT
        company_name,

        COUNT(*) FILTER (
            WHERE fresher_tech_eligible IS TRUE
        ) AS fresher_jobs,

        COUNT(*) FILTER (
            WHERE early_career_tech_eligible IS TRUE
        ) AS early_career_jobs

    FROM public.jobs

    WHERE is_tech_role IS TRUE
    AND company_name <> 'Unknown'

    GROUP BY company_name

    HAVING COUNT(*) FILTER (
        WHERE fresher_tech_eligible IS TRUE
    ) > 0

    ORDER BY fresher_jobs DESC,
             early_career_jobs DESC,
             company_name

    LIMIT 15

),

company_ratings AS (

    -- 8.4 Company ratings and reviews

    SELECT
        company_name,

        COUNT(*) AS rated_job_records,

        ROUND(
            AVG(company_rating_clean)::numeric, 2
        ) AS average_rating,

        MAX(review_count_clean)
            AS maximum_review_count

    FROM public.jobs

    WHERE rating_available IS TRUE
    AND company_name <> 'Unknown'

    GROUP BY company_name

    HAVING COUNT(*) >= 10
    AND MAX(review_count_clean) >= 100

    ORDER BY average_rating DESC,
             maximum_review_count DESC,
             company_name

    LIMIT 15

),

company_salary AS (

    -- 8.5 Company-wise salary analysis

    SELECT
        company_name,

        COUNT(*) AS salary_records,

        ROUND(
            AVG(average_salary_lpa)::numeric, 2
        ) AS mean_salary_lpa,

        ROUND(
            (
                PERCENTILE_CONT(0.5)
                WITHIN GROUP (
                    ORDER BY average_salary_lpa
                )
            )::numeric, 2
        ) AS median_salary_lpa

    FROM public.jobs

    WHERE salary_model_eligible IS TRUE
    AND company_name <> 'Unknown'

    GROUP BY company_name

    HAVING COUNT(*) >= 10

    ORDER BY median_salary_lpa DESC,
             company_name

    LIMIT 15

)

-- Final consolidated company report

SELECT
    '8.1 - Overall Company Demand' AS analysis,

    jsonb_agg(
        to_jsonb(t)
        ORDER BY total_jobs DESC, company_name
    ) AS result

FROM company_demand AS t

UNION ALL

SELECT
    '8.2 - Technical Company Demand',

    jsonb_agg(
        to_jsonb(t)
        ORDER BY technical_jobs DESC, company_name
    )

FROM technical_company_demand AS t

UNION ALL

SELECT
    '8.3 - Fresher Company Demand',

    jsonb_agg(
        to_jsonb(t)
        ORDER BY fresher_jobs DESC,
                 early_career_jobs DESC,
                 company_name
    )

FROM fresher_company_demand AS t

UNION ALL

SELECT
    '8.4 - Company Ratings',

    jsonb_agg(
        to_jsonb(t)
        ORDER BY average_rating DESC,
                 maximum_review_count DESC,
                 company_name
    )

FROM company_ratings AS t

UNION ALL

SELECT
    '8.5 - Company Salary',

    jsonb_agg(
        to_jsonb(t)
        ORDER BY median_salary_lpa DESC,
                 company_name
    )

FROM company_salary AS t

ORDER BY analysis;
-- STEP 9 - CREATE REUSABLE ANALYTICAL VIEWS


-- 9.1 Overall market KPIs

CREATE OR REPLACE VIEW public.vw_market_kpis AS

SELECT
    COUNT(*) AS total_jobs,

    COUNT(*) FILTER (
        WHERE is_tech_role IS TRUE
    ) AS technical_jobs,

    COUNT(*) FILTER (
        WHERE fresher_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(*) FILTER (
        WHERE fresher_tech_eligible IS TRUE
    ) AS fresher_technical_jobs,

    COUNT(*) FILTER (
        WHERE early_career_tech_eligible IS TRUE
    ) AS early_career_technical_jobs,

    COUNT(*) FILTER (
        WHERE salary_available IS TRUE
    ) AS salary_available_jobs,

    COUNT(*) FILTER (
        WHERE salary_model_eligible IS TRUE
    ) AS salary_model_jobs

FROM public.jobs;


-- 9.2 Technical jobs view

CREATE OR REPLACE VIEW public.vw_technical_jobs AS

SELECT *
FROM public.jobs
WHERE is_tech_role IS TRUE;


-- 9.3 Fresher technical jobs view

CREATE OR REPLACE VIEW public.vw_fresher_jobs AS

SELECT *
FROM public.jobs
WHERE fresher_tech_eligible IS TRUE;


-- 9.4 Early-career technical jobs view

CREATE OR REPLACE VIEW public.vw_early_career_jobs AS

SELECT *
FROM public.jobs
WHERE early_career_tech_eligible IS TRUE;


-- 9.5 Role-specific skill demand view

CREATE OR REPLACE VIEW public.vw_skill_demand AS

SELECT
    j.job_category,
    s.skill,

    COUNT(DISTINCT j.record_id)
        AS total_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.fresher_tech_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.early_career_tech_eligible IS TRUE
    ) AS early_career_jobs

FROM public.jobs AS j

INNER JOIN public.job_skills AS s
    ON j.record_id = s.record_id

WHERE j.is_tech_role IS TRUE

GROUP BY j.job_category, s.skill;


-- 9.6 Location demand view

CREATE OR REPLACE VIEW public.vw_location_demand AS

SELECT
    l.city,

    COUNT(DISTINCT j.record_id)
        AS total_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.is_tech_role IS TRUE
    ) AS technical_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.fresher_tech_eligible IS TRUE
    ) AS fresher_jobs,

    COUNT(DISTINCT j.record_id) FILTER (
        WHERE j.early_career_tech_eligible IS TRUE
    ) AS early_career_jobs

FROM public.jobs AS j

INNER JOIN public.job_locations AS l
    ON j.record_id = l.record_id

GROUP BY l.city;


-- 9.7 Salary intelligence view

CREATE OR REPLACE VIEW public.vw_salary_intelligence AS

SELECT
    job_category,
    experience_level,

    COUNT(*) AS salary_records,

    ROUND(
        AVG(average_salary_lpa)::numeric, 2
    ) AS mean_salary_lpa,

    ROUND(
        (
            PERCENTILE_CONT(0.5)
            WITHIN GROUP (
                ORDER BY average_salary_lpa
            )
        )::numeric, 2
    ) AS median_salary_lpa

FROM public.jobs

WHERE salary_model_eligible IS TRUE

GROUP BY job_category, experience_level

HAVING COUNT(*) >= 20;


-- 9.8 Verify all seven created views

SELECT
    table_schema,
    table_name

FROM information_schema.views

WHERE table_schema = 'public'

AND table_name IN (
    'vw_market_kpis',
    'vw_technical_jobs',
    'vw_fresher_jobs',
    'vw_early_career_jobs',
    'vw_skill_demand',
    'vw_location_demand',
    'vw_salary_intelligence'
)

ORDER BY table_name;
-- STEP 10 - FINAL DATABASE VALIDATION

WITH validation AS (

    SELECT
        '01 - Total job records' AS validation_check,
        97681::bigint AS expected_value,
        COUNT(*) AS actual_value
    FROM public.jobs

    UNION ALL

    SELECT
        '02 - Job skill records',
        753756,
        COUNT(*)
    FROM public.job_skills

    UNION ALL

    SELECT
        '03 - Job location records',
        129236,
        COUNT(*)
    FROM public.job_locations

    UNION ALL

    SELECT
        '04 - Technical jobs',
        21938,
        COUNT(*)
    FROM public.vw_technical_jobs

    UNION ALL

    SELECT
        '05 - Fresher technical jobs',
        518,
        COUNT(*)
    FROM public.vw_fresher_jobs

    UNION ALL

    SELECT
        '06 - Early career technical jobs',
        3933,
        COUNT(*)
    FROM public.vw_early_career_jobs

    UNION ALL

    SELECT
        '07 - Salary available jobs',
        33114,
        COUNT(*)
    FROM public.jobs
    WHERE salary_available IS TRUE

    UNION ALL

    SELECT
        '08 - Salary model records',
        3272,
        COUNT(*)
    FROM public.jobs
    WHERE salary_model_eligible IS TRUE

    UNION ALL

    SELECT
        '09 - Duplicate record IDs',
        0,
        COUNT(*) - COUNT(DISTINCT record_id)
    FROM public.jobs

    UNION ALL

    SELECT
        '10 - Duplicate skill combinations',
        0,
        COUNT(*) -
        COUNT(DISTINCT (record_id, skill))
    FROM public.job_skills

    UNION ALL

    SELECT
        '11 - Duplicate location combinations',
        0,
        COUNT(*) -
        COUNT(DISTINCT (record_id, city))
    FROM public.job_locations

    UNION ALL

    SELECT
        '12 - Orphan skill records',
        0,
        COUNT(*)
    FROM public.job_skills AS s
    LEFT JOIN public.jobs AS j
        ON s.record_id = j.record_id
    WHERE j.record_id IS NULL

    UNION ALL

    SELECT
        '13 - Orphan location records',
        0,
        COUNT(*)
    FROM public.job_locations AS l
    LEFT JOIN public.jobs AS j
        ON l.record_id = j.record_id
    WHERE j.record_id IS NULL

    UNION ALL

    SELECT
        '14 - Missing salary model targets',
        0,
        COUNT(*)
    FROM public.jobs
    WHERE salary_model_eligible IS TRUE
    AND average_salary_lpa IS NULL

    UNION ALL

    SELECT
        '15 - Non-technical salary model records',
        0,
        COUNT(*)
    FROM public.jobs
    WHERE salary_model_eligible IS TRUE
    AND is_tech_role IS NOT TRUE

    UNION ALL

    SELECT
        '16 - Analytical views',
        7,
        COUNT(*)
    FROM information_schema.views
    WHERE table_schema = 'public'
    AND table_name IN (
        'vw_market_kpis',
        'vw_technical_jobs',
        'vw_fresher_jobs',
        'vw_early_career_jobs',
        'vw_skill_demand',
        'vw_location_demand',
        'vw_salary_intelligence'
    )

)

SELECT
    validation_check,
    expected_value,
    actual_value,

    CASE
        WHEN expected_value = actual_value
        THEN 'PASSED'
        ELSE 'FAILED'
    END AS validation_status

FROM validation

ORDER BY validation_check;