/*Distinct Country Names*/

SELECT DISTINCT "Country Name"
FROM all_countries_debt
ORDER BY "Country Name";

/*Total No Of Countries*/
SELECT COUNT(DISTINCT "Code") AS total_countries
FROM country_metadata;

/*Total No Of Indicators*/
SELECT COUNT(DISTINCT "Series Code") AS total_indicators
FROM all_countries_debt;

/*First 10 rows of dataset*/
SELECT *
FROM all_countries_debt
ORDER BY "Country Name", "Series Code",
         "Counterpart-Area Name", "Year"
LIMIT 10;

/*Total Global Debt*/
SELECT
    SUM(d."Debt") AS total_global_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024;

/*Unique Indicator Names*/
SELECT DISTINCT "Series Name"
FROM all_countries_debt
ORDER BY "Series Name";

/*No of records for each country*/
SELECT
    c."Country Name",
    COUNT(*) AS total_records
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
GROUP BY c."Code", c."Country Name"
ORDER BY total_records DESC;

/*Debt Greater Than 1 Billion*/
SELECT *
FROM all_countries_debt
WHERE "Debt" > 1000000000
    AND "Series Name" LIKE '%current US$%'
    AND "Series Code" LIKE 'DT.%'
ORDER BY "Debt" DESC;


/* Minimum, maximum, and average debt values.*/
SELECT
    MIN(d."Debt") AS minimum_debt,
    MAX(d."Debt") AS maximum_debt,
    AVG(d."Debt") AS average_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024;

/*Total No Of Records In Dataset*/
SELECT COUNT(*) AS total_records
FROM all_countries_debt;

/*Total Debt For Each Country*/
SELECT
    c."Country Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
GROUP BY c."Code", c."Country Name"
ORDER BY total_debt DESC NULLS LAST;

/*Top 10 countries with highest total debt*/
SELECT
    c."Country Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Debt" IS NOT NULL
GROUP BY c."Code", c."Country Name"
ORDER BY total_debt DESC
LIMIT 10;

/*Average debt per country*/
SELECT
    c."Country Name",
    AVG(d."Debt") AS average_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
GROUP BY c."Code", c."Country Name"
ORDER BY average_debt DESC NULLS LAST;

/*Total Debt For Each Indicator*/
SELECT
    d."Series Code",
    d."Series Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Series Code" LIKE 'DT.DOD.%'
    AND d."Series Code" LIKE '%.CD'
    AND d."Debt" IS NOT NULL
GROUP BY d."Series Code", d."Series Name"
ORDER BY total_debt DESC;

/*Indicator Contributing To Highest Debt*/
SELECT
    d."Series Code",
    d."Series Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Series Code" LIKE 'DT.DOD.%'
    AND d."Series Code" LIKE '%.CD'
    AND d."Debt" IS NOT NULL
GROUP BY d."Series Code", d."Series Name"
ORDER BY total_debt DESC
LIMIT 1;

/*Country With Lowest Total Debt*/
SELECT
    d."Country Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Debt" IS NOT NULL
GROUP BY d."Country Name"
ORDER BY total_debt ASC
LIMIT 1;

/*Total Debt For each Indicator*/
SELECT
    d."Country Name",
    d."Series Code",
    d."Series Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Series Code" LIKE 'DT.DOD.%'
    AND d."Series Code" LIKE '%.CD'
    AND d."Debt" IS NOT NULL
GROUP BY
    d."Country Name",
    d."Series Code",
    d."Series Name"
ORDER BY total_debt DESC;

/*Indicators per country*/
SELECT
    d."Country Name",
    COUNT(DISTINCT d."Series Code") AS indicator_count
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
GROUP BY d."Country Name"
ORDER BY indicator_count DESC;

/*Countries whose total debt is above average*/
WITH country_debt AS (
    SELECT
        d."Country Name",
        SUM(d."Debt") AS total_debt
    FROM all_countries_debt d
    INNER JOIN country_metadata c
        ON d."Country Code" = c."Code"
    WHERE d."Series Code" = 'DT.DOD.DECT.CD'
        AND d."Counterpart-Area Name" = 'World'
        AND d."Year" = 2024
        AND d."Debt" IS NOT NULL
    GROUP BY d."Country Name"

/*Rank Countries Based On total Debt*/
SELECT
    d."Country Name",
    SUM(d."Debt") AS total_debt,
    RANK() OVER (
        ORDER BY SUM(d."Debt") DESC
    ) AS debt_rank
FROM all_countries_debt d
INNER JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Debt" IS NOT NULL
GROUP BY d."Country Name"
ORDER BY debt_rank;
)
SELECT
    "Country Name",
    total_debt
FROM country_debt
WHERE total_debt > (
    SELECT AVG(total_debt)
    FROM country_debt
)
ORDER BY total_debt DESC;