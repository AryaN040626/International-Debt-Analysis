
# International Debt Analysis System

An end-to-end data analytics project exploring international debt patterns across 120 countries from 2000 to 2024 using Python, PostgreSQL, Plotly and Power BI.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?logo=postgresql&logoColor=white)
![PowerBI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

---

## Project Overview

This project transforms the World Bank's International Debt Statistics into a structured relational database and an interactive analytical dashboard.

### Objectives

- Analyze historical external debt trends.
- Identify countries with the highest and lowest external debt.
- Compare debt across regions, income groups and lending categories.
- Examine relationships between debt and economic indicators.
- Generate actionable analytical insights through interactive visualizations.

## Dataset

**Source:** [World Bank – International Debt Statistics](https://datatopics.worldbank.org/debt/ids/)

| Parameter | Value |
|---|---:|
| Analysis period | 2000–2024 |
| Individual countries | 120 |
| Metadata indicators | 574 |
| Total cleaned records | 1,574,450 |
| Reported observations | 1,246,935 |
| Missing observations | 20.80% |
| Duplicate records | 0 |

## Project Workflow

```mermaid
flowchart TD
    A[Raw CSV Datasets] --> B[Python Data Preprocessing]
    B --> C[PostgreSQL Database]
    B --> D[EDA and Plotly]
    C --> E[30 SQL Queries]
    C --> F[Power BI Dashboard]
    D --> G[Analytical Insights]
    E --> G
    F --> G
```

## Data Preprocessing

- Converted historical year columns into rows using Pandas.
- Standardized identifiers and data types.
- Handled missing values and validated duplicates.
- Excluded aggregate entities from country-level calculations.
- Integrated processed datasets into PostgreSQL using SQLAlchemy.

## Database Design

| Table | Records |
|---|---:|
| all_countries_debt | 1,574,450 |
| country_metadata | 120 |
| series_metadata | 574 |
| country_series | 375 |

Implemented four primary keys, including composite keys, and one foreign key.

Country and Series Codes are used to connect debt observations with supporting metadata.

## SQL Analysis

Developed **30 analytical queries** across basic, intermediate and advanced levels.

Key SQL concepts:

- Joins and aggregate functions
- Common Table Expressions (CTEs)
- Window and ranking functions
- CASE expressions
- Database views
- Percentage contribution analysis

### Sample Query — Top 10 Countries by External Debt

```sql
SELECT
    c."Country Name",
    SUM(d."Debt") AS total_debt
FROM all_countries_debt d
JOIN country_metadata c
    ON d."Country Code" = c."Code"
WHERE d."Series Code" = 'DT.DOD.DECT.CD'
    AND d."Counterpart-Area Name" = 'World'
    AND d."Year" = 2024
    AND d."Debt" IS NOT NULL
GROUP BY c."Country Name"
ORDER BY total_debt DESC
LIMIT 10;
```

## Exploratory Data Analysis

Performed statistical analysis using Python and Plotly.

| Analysis | Result |
|---|---:|
| Mean external debt | $74.50B |
| Median external debt | $12.85B |
| Skewness | 7.69 |
| High-value outliers | 17 |
| Debt–GNI correlation | 0.964 |

Visualizations include a debt distribution histogram, box plot and correlation heatmap.

Detailed findings are available in the EDA report.

## Power BI Dashboard

Developed a three-page interactive dashboard using a star schema and DAX measures.

| Dashboard Page | Features |
|---|---|
| Global Debt Overview | KPI cards, geographical distribution and historical trends |
| Country Level Analysis | Top and bottom 10 countries, income groups and lending categories |
| Debt Indicators | External Debt vs GNI and regional debt service trends |

Dashboard results were cross-validated against Python and PostgreSQL.

## Key Insights

- **$8.94 trillion** in total external debt across 120 reporting countries in 2024.
- **China** recorded the highest external debt at approximately $2.42 trillion.
- **54.22%** of external debt is concentrated among the five leading countries.
- **Upper-middle-income countries** account for the largest external debt balance.
- **0.964 correlation** between external debt and Gross National Income.
- External debt distribution is strongly right-skewed, indicating significant concentration.

## Methodology and Limitations

- Country-level totals exclude regional and income-group aggregates to prevent double counting.
- External debt calculations use the total external debt stocks indicator for a specified year.
- Missing observations are not treated as zero.
- Indicators with different measurement units are not combined.

## Setup Instructions

Install the required Python libraries:

```bash
pip install pandas numpy sqlalchemy psycopg2-binary plotly
```

1. Clone or download the repository.
2. Create a PostgreSQL database.
3. Configure the dataset paths and database connection.
4. Run the Python preprocessing and database integration script.
5. Apply database constraints and execute SQL queries.
6. Open the Power BI dashboard and configure the database connection.

Keep database credentials private and avoid replacing tables after applying constraints.

## Tech Stack

Python · Pandas · NumPy · PostgreSQL · SQLAlchemy · Plotly · Power BI · DAX · Power Query

---

*Developed as part of the GUVI Master Data Science Program.*
