-- International Debt Analysis | PostgreSQL
-- 1. Database schema

CREATE TABLE IF NOT EXISTS country_metadata (
    "Country Name" TEXT,
    "Code" TEXT CONSTRAINT pk_country_metadata PRIMARY KEY,
    "Income Group" TEXT,
    "Region" TEXT,
    "Lending category" TEXT,
    "Is_HIPC" TEXT,
    "Currency Unit" TEXT,
    "External debt Reporting status" TEXT
);

CREATE TABLE IF NOT EXISTS series_metadata (
    "Code" TEXT CONSTRAINT pk_series_metadata PRIMARY KEY,
    "Indicator Name" TEXT,
    "Long definition" TEXT
);

CREATE TABLE IF NOT EXISTS country_series (
    "Country Name" TEXT,
    "Country Code" TEXT,
    "Series Code" TEXT,
    "Description" TEXT,
    CONSTRAINT pk_country_series PRIMARY KEY ("Country Code", "Series Code"),
    CONSTRAINT fk_country_series_indicator FOREIGN KEY ("Series Code")
        REFERENCES series_metadata ("Code")
);

CREATE TABLE IF NOT EXISTS all_countries_debt (
    "Country Name" TEXT,
    "Country Code" TEXT,
    "Counterpart-Area Name" TEXT,
    "Series Name" TEXT,
    "Series Code" TEXT,
    "Year" BIGINT,
    "Debt" DOUBLE PRECISION,
    CONSTRAINT pk_all_countries_debt PRIMARY KEY (
        "Country Code", "Series Code", "Counterpart-Area Name", "Year"
    )
);

-- Other foreign keys are not enforced due to unmatched metadata codes
-- and country-code extraction issues. Original observations are retained.

-- 2. Verify imported row counts
SELECT 'all_countries_debt' AS table_name, COUNT(*) AS total_rows
FROM all_countries_debt
UNION ALL
SELECT 'country_metadata', COUNT(*) FROM country_metadata
UNION ALL
SELECT 'country_series', COUNT(*) FROM country_series
UNION ALL
SELECT 'series_metadata', COUNT(*) FROM series_metadata;

-- 3. Preview imported data
SELECT * FROM all_countries_debt LIMIT 5;
SELECT * FROM country_metadata LIMIT 5;
SELECT * FROM country_series LIMIT 5;
SELECT * FROM series_metadata LIMIT 5;

-- 4. Verify primary and foreign keys
SELECT table_name, constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'public'
  AND table_name IN (
      'all_countries_debt', 'country_metadata',
      'country_series', 'series_metadata'
  )
  AND constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY')
ORDER BY table_name, constraint_type;
