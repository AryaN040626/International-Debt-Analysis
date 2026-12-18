

# %% install plotly
%pip install plotly

# %% Import details
import pandas as pd
from sqlalchemy import create_engine, text
import os
import plotly
import plotly.express as px
import plotly.graph_objects as go

print(plotly.__version__)

# %% Connection details
host = "localhost"
port = "5432"
database = "TestDB"
username = "postgres"
password = "guvi2026"
# %%PostgreSQL Connection
engine_string = f"postgresql://{username}:{password}@{host}:{port}/{database}"
engine = create_engine(engine_string)

base_path = r"C:\Users\Guest-1\Desktop\GUVI\International Debt Analysis"

# %% 1. LOAD AND PREPARE ALL COUNTRIES DEBT DATASET

# Load Dataset
file_path = rf"{base_path}\IDS_ALLCountries_Data.csv"
df = pd.read_csv(file_path, encoding="latin1")
df.columns = df.columns.str.strip()

# Remove columns 2025 to 2033
cols_to_drop = [
    str(year) for year in range(2025, 2034)
] + ["Counterpart-Area Code"]

df = df.drop(columns=cols_to_drop, errors="ignore")

# Define required identifier columns
required_columns = [
    "Country Name",
    "Country Code",
    "Counterpart-Area Name",
    "Series Name",
    "Series Code"
]

# Convert to string and clean whitespace
# Blank strings are converted to missing values
for col in required_columns:
    df[col] = df[col].astype("string").str.strip()
    df[col] = df[col].replace("", pd.NA)

# Remove rows missing essential identifiers
rows_before = len(df)
df.dropna(subset=required_columns, inplace=True)

print(f"Rows removed (missing identifiers): {rows_before - len(df)}")

# Define year columns from 2000 to 2024
year_cols = [
    str(year)
    for year in range(2000, 2025)
    if str(year) in df.columns
]

# Convert year columns to numeric
# Invalid values and blanks become NaN
for col in year_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Filter relevant columns
relevant_columns = required_columns + year_cols
df = df[relevant_columns].copy()

# Remove duplicate rows after cleaning
rows_before = len(df)
df.drop_duplicates(inplace=True)

print(f"Duplicate rows removed: {rows_before - len(df)}")

# Convert wide format to long format
df_long = df.melt(
    id_vars=required_columns,
    value_vars=year_cols,
    var_name="Year",
    value_name="Debt"
)

# Convert data types
df_long["Year"] = pd.to_numeric(
    df_long["Year"], errors="coerce"
).astype("Int64")

df_long["Debt"] = pd.to_numeric(
    df_long["Debt"], errors="coerce"
)

# Create final dataset

All_countries_debt = (
    df_long.drop_duplicates()
    .reset_index(drop=True)
)

"""""
All_countries_debt.dropna(
    subset=["Debt"],
    inplace=True
)



# Optional: separate dataset containing only reported Debt values
All_countries_debt_analysis = (
    All_countries_debt
    .dropna(subset=["Debt"])
    .copy()
)
"""""
print("\nAll Countries Debt - Missing values:")
print(All_countries_debt.isnull().sum())

print("\nAll Countries Debt - Shape:", All_countries_debt.shape)
print(All_countries_debt.head(10))

# %% 2. LOAD AND PREPARE SERIES METADATA DATASET

# Load Series Metadata Dataset
df_smeta = pd.read_csv(
    rf"{base_path}\IDS_SeriesMetaData.csv",
    encoding="latin1"
)

df_smeta.columns = df_smeta.columns.str.strip()

# Drop Type column
series_metadata = df_smeta.drop(
    columns=["Type"],
    errors="ignore"
).copy()

# Select required columns
series_metadata = series_metadata[
    ["Code", "Indicator Name", "Long definition"]
].copy()

# Clean whitespace
for col in series_metadata.columns:
    if pd.api.types.is_string_dtype(series_metadata[col]):
        series_metadata[col] = series_metadata[col].str.strip()

# Remove duplicate rows
series_metadata.drop_duplicates(inplace=True)
series_metadata.reset_index(drop=True, inplace=True)

# Check missing values
print("\nSeries Metadata - Missing values:")
print(series_metadata.isnull().sum())

# Display dataset
print("\nSeries Metadata - Shape:", series_metadata.shape)
print(series_metadata.head(10))

# %% 3. LOAD AND PREPARE COUNTRY-SERIES DATASET

# Load Country-Series Metadata
df_meta = pd.read_csv(
    rf"{base_path}\Country-Series - Metadata.csv",
    encoding="latin1"
)

df_meta.columns = df_meta.columns.str.strip()

# Drop Type column
country_series = df_meta.drop(
    columns=["Type"],
    errors="ignore"
).copy()

# Clean whitespace
for col in country_series.columns:
    if pd.api.types.is_string_dtype(country_series[col]):
        country_series[col] = country_series[col].str.strip()

# Extract Series Code from text
# Example: Population, total (SP.POP.TOTL)
country_series["Series Code"] = (
    country_series["Series Code"]
    .str.extract(r"\(([^()]*)\)$")
)

# Split Country Name and Country Code
# Example: Afghanistan (AFG)
country_series[["Country Name", "Country Code"]] = (
    country_series["Country Code"]
    .str.extract(r"^(.*?)\s*\((.*?)\)$")
)

# Select required columns
country_series = country_series[
    ["Country Name", "Country Code", "Series Code", "Description"]
].copy()

# Remove duplicates after extraction
country_series.drop_duplicates(inplace=True)
country_series.reset_index(drop=True, inplace=True)

# Check missing values
print("\nCountry Series - Missing values:")
print(country_series.isnull().sum())

# Check duplicate records
print("\nCountry Series - Duplicate records:")
print(country_series.duplicated().sum())

# Display dataset
print("\nCountry Series - Shape:", country_series.shape)
print(country_series.head())

# %% 4. LOAD AND PREPARE COUNTRY METADATA DATASET

# Load Country Metadata
df_cmeta = pd.read_csv(
    rf"{base_path}\IDS_CountryMetaData.csv",
    encoding="latin1"
)

df_cmeta.columns = df_cmeta.columns.str.strip()

# Rename and select required columns
country_metadata = df_cmeta.rename(
    columns={
        "Short Name": "Country Name",
        "Other groups": "Is_HIPC"
    }
)[[
    "Country Name",
    "Code",
    "Income Group",
    "Region",
    "Lending category",
    "Is_HIPC",
    "Currency Unit",
    "External debt Reporting status"
]].copy()

# Clean whitespace
for col in country_metadata.columns:
    if pd.api.types.is_string_dtype(country_metadata[col]):
        country_metadata[col] = country_metadata[col].str.strip()

# Identify HIPC countries
# Preserve blank values as Unknown rather than assuming No
country_metadata["Is_HIPC"] = (
    country_metadata["Is_HIPC"]
    .apply(
        lambda x: (
            "Yes" if pd.notna(x) and "HIPC" in x
            else "Unknown" if pd.isna(x) or x == ""
            else "No"
        )
    )
)

# Inspect rows with missing Region or Income Group
print("\nRows with missing Region or Income Group:")

print(
    country_metadata[
        country_metadata["Region"].isnull()
        | country_metadata["Income Group"].isnull()
    ][
        ["Country Name", "Code", "Region", "Income Group"]
    ]
)

# Drop aggregate / non-country rows with no Region
country_metadata = (
    country_metadata
    .dropna(subset=["Region"])
    .drop_duplicates()
    .reset_index(drop=True)
)

# Check missing values
print("\nCountry Metadata - Missing values:")
print(country_metadata.isnull().sum())

# Display dataset
print("\nCountry Metadata - Shape:", country_metadata.shape)
print(country_metadata.head())

# %% 5. VALIDATE KEYS ACROSS DATASETS


print("\nCountry codes in debt but not in country_metadata:")

print(
    set(All_countries_debt["Country Code"].dropna())
    - set(country_metadata["Code"].dropna())
)

print("\nSeries codes in debt but not in series_metadata:")

print(
    set(All_countries_debt["Series Code"].dropna())
    - set(series_metadata["Code"].dropna())
)

print("\nYear range check:")

print(
    All_countries_debt["Year"].min(),
    "-",
    All_countries_debt["Year"].max()
)

# %% 6. FINAL DATASET VALIDATION

datasets = {
    "All_countries_debt": All_countries_debt,
    "country_metadata": country_metadata,
    "country_series": country_series,
    "series_metadata": series_metadata
}

for name, dataset in datasets.items():

    print(f"\n{'=' * 60}")
    print(f"DATASET: {name}")
    print("=" * 60)

    # Dataset dimensions
    print("Total Rows:", dataset.shape[0])
    print("Total Columns:", dataset.shape[1])

    # Duplicate records
    print("Duplicate Rows:", dataset.duplicated().sum())

    # Missing values and data types
    validation_summary = pd.DataFrame({
        "Data Type": dataset.dtypes,
        "Missing Values": dataset.isnull().sum(),
        "Missing Percentage": (
            dataset.isnull().mean() * 100
        ).round(2)
    })

    print("\nData Quality Summary:")
    print(validation_summary.to_string())

# %% 7.DESCRIPTIVE STATISTICS

# Filter total external debt for actual countries
external_debt_2024 = All_countries_debt[
    (All_countries_debt["Series Code"] == "DT.DOD.DECT.CD")
    & (All_countries_debt["Counterpart-Area Name"] == "World")
    & (All_countries_debt["Year"] == 2024)
    & (
        All_countries_debt["Country Code"].isin(
            country_metadata["Code"]
        )
    )
].dropna(subset=["Debt"]).copy()

# Convert debt from USD to USD Billions
external_debt_2024["Debt_Billions"] = (
    external_debt_2024["Debt"] / 1e9
)

print("\n--- DESCRIPTIVE STATISTICS - 2024 ---")

print(
    external_debt_2024["Debt_Billions"]
    .describe()
    .round(2)
)

print("\nTotal External Debt (USD Billions):",
      round(external_debt_2024["Debt_Billions"].sum(), 2))

print("Variance (USD Billions Squared):",
      round(external_debt_2024["Debt_Billions"].var(), 2))

# %% 8. DISTRIBUTION ANALYSIS

print("\n--- DISTRIBUTION ANALYSIS ---")

skewness = external_debt_2024["Debt_Billions"].skew()
kurtosis = external_debt_2024["Debt_Billions"].kurt()

print("Skewness:", round(skewness, 2))
print("Kurtosis:", round(kurtosis, 2))

# Interpret skewness
if skewness > 0.5:
    print("Distribution: Right Skewed")
elif skewness < -0.5:
    print("Distribution: Left Skewed")
else:
    print("Distribution: Approximately Symmetric")

# Interpret excess kurtosis
if kurtosis > 0:
    print("Kurtosis: Leptokurtic (Heavier Tails)")
elif kurtosis < 0:
    print("Kurtosis: Platykurtic (Lighter Tails)")
else:
    print("Kurtosis: Mesokurtic")

# %% 9. OUTLIER DETECTION - IQR METHOD

Q1 = external_debt_2024["Debt_Billions"].quantile(0.25)
Q3 = external_debt_2024["Debt_Billions"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - (1.5 * IQR)
upper_bound = Q3 + (1.5 * IQR)

# Identify outliers
outliers = external_debt_2024[
    (external_debt_2024["Debt_Billions"] < lower_bound)
    | (external_debt_2024["Debt_Billions"] > upper_bound)
].copy()

print("\n--- OUTLIER DETECTION ---")

print("Q1:", round(Q1, 2))
print("Q3:", round(Q3, 2))
print("IQR:", round(IQR, 2))

print("Lower Bound:", round(lower_bound, 2))
print("Upper Bound:", round(upper_bound, 2))

print("Total Outliers:", len(outliers))

print("\nCountries Identified as Outliers:")

print(
    outliers[
        ["Country Name", "Debt_Billions"]
    ]
    .sort_values("Debt_Billions", ascending=False)
    .round(2)
    .to_string(index=False)
)

# %% 10. CORRELATION ANALYSIS

indicator_mapping = {
    "DT.DOD.DECT.CD": "External Debt",
    "NY.GNP.MKTP.CD": "GNI",
    "DT.DOD.DECT.GN.ZS": "Debt to GNI Ratio",
    "DT.TDS.DECT.EX.ZS": "Debt Service Ratio"
}

# Filter selected economic indicators
correlation_data = All_countries_debt[
    (All_countries_debt["Year"] == 2024)
    & (All_countries_debt["Counterpart-Area Name"] == "World")
    & (
        All_countries_debt["Series Code"].isin(
            indicator_mapping.keys()
        )
    )
    & (
        All_countries_debt["Country Code"].isin(
            country_metadata["Code"]
        )
    )
].copy()

# Convert indicators into separate columns
correlation_data = correlation_data.pivot(
    index="Country Code",
    columns="Series Code",
    values="Debt"
)

# Rename indicator columns
correlation_data = correlation_data.rename(
    columns=indicator_mapping
)

# Calculate Pearson correlation
correlation_matrix = correlation_data.corr(
    method="pearson"
)

print("\n--- CORRELATION ANALYSIS - 2024 ---")

print(correlation_matrix.round(3).to_string())

# Calculate reporting coverage
print("\nAvailable Observations per Indicator:")
print(correlation_data.count())

# Number of paired observations used in correlations
available = correlation_data.notna().astype(int)

print("\nPaired Observation Counts:")
print(available.T.dot(available))

# %% 11 . LOAD DATASETS INTO POSTGRESQL

# Load All Countries Debt
All_countries_debt.to_sql(
    "all_countries_debt",
    engine,
    if_exists="replace",
    index=False,
    chunksize=5000,
    method="multi"
)

# Load Country Metadata
country_metadata.to_sql(
    "country_metadata",
    engine,
    if_exists="replace",
    index=False
)

# Load Country Series
country_series.to_sql(
    "country_series",
    engine,
    if_exists="replace",
    index=False
)

# Load Series Metadata
series_metadata.to_sql(
    "series_metadata",
    engine,
    if_exists="replace",
    index=False
)

print("\nAll four datasets loaded into PostgreSQL successfully!")

# Close database connection
engine.dispose()


# %% 12.1 EXTERNAL DEBT DISTRIBUTION

fig = px.histogram(
    external_debt_2024,
    x="Debt_Billions",
    nbins=40,
    title="Distribution of External Debt Across Countries - 2024",
    labels={"Debt_Billions": "External Debt (USD Billions)"},
    color_discrete_sequence=["steelblue"]
)

fig.update_layout(
    template="plotly_white",
    yaxis_title="Number of Countries",
    bargap=0.1
)

fig.show(renderer="browser")
# %%
