# PharmaIntel

**End-to-end data engineering pipeline for drug safety analytics, built on openFDA adverse event reports.**

Graduation project, DEPI Data Engineering track.

## Team

| Member | Role | Responsibility |
|---|---|---|
| Adam Mohamed Gaber | Team Leader | Data collection, cleaning, data warehouse design |
| Aya Samir | Talend developer | ETL jobs that load the CSV files into the warehouse |
| Khaled Saber Farouk | Orchestration | Airflow DAG and Docker setup |
| Basant Walid | BI developer | Power BI dashboards and KPIs |

## What it does

The FDA publishes millions of drug adverse event reports as deeply nested JSON. One report can list many drugs and many reactions, which makes it hard to analyse directly. PharmaIntel turns those reports into a clean star schema in SQL Server and serves dashboards on top of it.

Questions the warehouse answers:

- Which drugs appear most often in serious reports?
- Which reactions go with a drug, and in which countries?
- How do outcomes and deaths differ by age group and sex?

## Architecture

```mermaid
flowchart LR
    A[openFDA bulk files<br/>2013 drug events] --> B[Python + pandas<br/>download, flatten, clean]
    B --> C[CSV files<br/>events, drugs, reactions]
    C --> D[Talend jobs<br/>lookups and load]
    D --> E[(SQL Server<br/>FDA_DW star schema)]
    E --> F[Power BI<br/>dashboards]
    G[Airflow<br/>pharma_pipeline DAG] -.orchestrates.-> B
    G -.orchestrates.-> D
```

## Data

- Source: openFDA drug adverse event bulk files, year 2013 (66 parts).
- After cleaning: **769,274** unique reports, **2,169,615** drug rows, **2,309,496** reaction rows.
- The raw and cleaned data are not stored in this repository (`data/` is git-ignored).

## Repository structure

```
Python_Extract/   collection, flattening and cleaning scripts
sql/              database, tables, dimension seeds, fact tables, test queries (run in order 01 to 06)
docs/             data_contract.md: the agreement between the Python and Talend stages
Talend_Jobs/      exported Talend jobs
Airflow_DAGs/     Airflow DAG and Docker files
PowerBI/          Power BI report
.env.example      connection settings template (copy to .env)
```

## Data model

Star schema in the `FDA_DW` database.

| Type | Table | Content |
|---|---|---|
| Dimension | `dim_date` | One row per day, 1990 to 2026 |
| Dimension | `dim_country` | Reporter country |
| Dimension | `dim_patient` | Sex and age group (18 combinations) |
| Dimension | `dim_drug` | Drug name and standard (generic) name |
| Dimension | `dim_reaction` | Reaction term |
| Fact | `fact_adverse_event` | One row per report: date, country, patient, serious flag, death flag, age |
| Fact | `fact_event_drug` | One row per drug in a report: characterization, suspect flag, indication |
| Fact | `fact_event_reaction` | One row per reaction in a report: outcome |

`fact_event_drug` and `fact_event_reaction` keep the report grain clean: a report with many drugs and reactions never duplicates the report-level counts.

## How to run

Requirements: Python 3, SQL Server (Docker), ODBC Driver 18 for SQL Server, Java 11, Talend Open Studio, Docker Desktop, Power BI Desktop (Windows).

1. Copy `.env.example` to `.env` and fill in the SQL Server password. The `.env` file is never committed.
2. Create the warehouse: run the files in `sql/` in order, `01` to `05`.
3. Build the cleaned CSV files:
   ```
   pip install -r requirements.txt
   python Python_Extract/build_big_data.py
   ```
   The output is written to `data/big/`.
4. Load the CSV files into the warehouse with the Talend jobs, in this order: `dim_country`, `dim_drug`, `dim_reaction`, `fact_adverse_event`, `fact_event_drug`, `fact_event_reaction`. Details are in `docs/data_contract.md`.
5. Orchestration: the Airflow DAG `pharma_pipeline` runs the steps in order. *(Airflow start-up commands: to be added by Khaled.)*
6. Open the Power BI report in `PowerBI/` and refresh.

Check the load with the count query in `docs/data_contract.md`. Expected counts after the full load:

| Table | Rows |
|---|---|
| dim_country | 173 |
| dim_drug | 100,683 |
| dim_reaction | 12,427 |
| fact_adverse_event | 769,274 |
| fact_event_drug | 2,169,615 |
| fact_event_reaction | 2,309,496 |

## Challenges and solutions

| Challenge | Solution |
|---|---|
| The API limits how many reports can be fetched | Used the FDA bulk files instead, processed one part at a time so disk and memory stay small |
| Nested JSON: many drugs and reactions per report | Flattened into three tables linked by `safetyreportid` |
| The same report appears in more than one part | Tracked report ids and kept the first copy |
| Reports before 2000 had no match in `dim_date` | Extended the date dimension back to 1990 |
| Missing values (age, seriousness, country) | Kept as NULL or `Unknown`, never guessed; impossible ages removed |
| 5,349 drug names missing after the first Talend load | Names containing commas were split. Enabling the CSV text enclosure fixed it, and the counts matched again |
| Database password in the code | Moved to `.env`, which is excluded from Git |

## Notes

- The SQL Server instance runs locally in Docker, so the full pipeline is demonstrated from a single machine.
- Each team member worked in their own folder and pushed through pull requests.
