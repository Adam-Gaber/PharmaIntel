# Talend jobs

Six Talend jobs that load the three cleaned CSV files (`events.csv`, `drugs.csv`, `reactions.csv`) into the `FDA_DW` database on SQL Server. Built by Aya Samir.

## The jobs

| Job | Reads | Writes |
|---|---|---|
| `load_dim_country` | `events.csv` (reporter_country) | `dim_country` |
| `load_dim_drug` | `drugs.csv` | `dim_drug` |
| `load_dim_reaction` | `reactions.csv` | `dim_reaction` |
| `load_fact_adverse_event` | `events.csv` | `fact_adverse_event` |
| `load_fact_event_drag` | `drugs.csv` | `fact_event_drug` |
| `load_fact_event_reaction` | `reactions.csv` | `fact_event_reaction` |

The drug fact job is named `load_fact_event_drag` in the export. That is a typo for "drug"; it loads `fact_event_drug`.

`dim_patient` and `dim_date` are not loaded by Talend. They are created by the SQL scripts in the `sql` folder (03 and 04).

## How the jobs work

**Dimension jobs** read a CSV file, remove repeated values (`tUniqRow`), compare them with what is already in the table (`tMap` with a lookup on the dimension) and insert only the new ones. Running them twice does not duplicate rows.

**Fact jobs** read a CSV file and replace each text value with its numeric key through lookups in `tMap`:

- `fact_adverse_event` looks up `dim_country` (country name) and `dim_patient` (sex and age group). The date key is built from the report date, so 2014-03-06 becomes 20140306.
- `fact_event_drug` looks up `dim_drug` by drug name and standard drug name.
- `fact_event_reaction` looks up `dim_reaction` by reaction name.

In `fact_adverse_event` and `fact_event_reaction`, a row whose lookup fails is written to a reject file instead of being dropped.

## Order

1. `load_dim_country`, `load_dim_drug`, `load_dim_reaction` (any order between them)
2. `load_fact_adverse_event`
3. `load_fact_event_drag` and `load_fact_event_reaction`

The order comes from the foreign keys: a fact row needs its dimension rows to exist first.

## Settings

Everything that depends on the machine is a context variable, so the same job runs on the sample files or on the full files.

| Variable | Meaning | Default |
|---|---|---|
| `data_folder` | Folder with the three CSV files | set at run time |
| `reject_folder` | Folder for reject files | set at run time |
| `FDA_DW_Server` | SQL Server host | `localhost` |
| `FDA_DW_Port` | SQL Server port | `1433` |
| `FDA_DW_Database` | Database | `FDA_DW` |
| `FDA_DW_Schema` | Schema | `dbo` |
| `FDA_DW_Login` | User | `sa` |
| `FDA_DW_Password` | Password | empty, pass it at run time |
| `FDA_DW_AdditionalParams` | Extra connection parameters | empty |

## Running an exported job

Each job was exported with Build Job and comes with launchers for Windows (`.bat`, `.ps1`) and Linux (`.sh`). Java 11 is needed. Example, from the job folder on Windows:

```
load_dim_country_run.bat --context_param data_folder=C:/FDA_Drug_Safety_pipeline/data/big --context_param reject_folder=C:/talend_reject --context_param FDA_DW_Password=<password>
```

The file names must stay `events.csv`, `drugs.csv` and `reactions.csv`. Do not commit the password.

## CSV settings

The input components read comma-separated UTF-8 files with a header row. The CSV options must be turned on with `"` as the text enclosure. Drug names such as `LORTAB (HYDROCODONE BITARTRATE, PARACETAMOL)` contain commas and are quoted in the file. Without the text enclosure these rows are split, and on our first full load 5,349 drug names went missing from `dim_drug`.

## Expected row counts after a full load

| Table | Rows |
|---|---|
| `dim_country` | 173 |
| `dim_drug` | 100,683 |
| `dim_reaction` | 12,427 |
| `fact_adverse_event` | 769,274 |
| `fact_event_drug` | 2,169,615 |
| `fact_event_reaction` | 2,309,496 |

The contract between the Python stage and these jobs is in `docs/data_contract.md`.

## Tools

Talend Open Studio for Data Integration 8.0.1, jTDS driver for SQL Server, Java 11.
