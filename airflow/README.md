# PharmaIntel — Airflow Orchestration

Automated end-to-end ETL orchestration for the **FDA Drug Safety Data Warehouse** using **Apache Airflow 3.3.2** (Docker) and **Talend Open Studio** jobs.

## Architecture & Pipeline Flow (`pharma_pipeline`)
The DAG enforces Star Schema referential integrity by executing dimensions in parallel, loading the parent fact table first, and then loading bridge fact tables:

```text
flatten_sample
   ├──► load_dim_country   ──┐
   ├──► load_dim_drug      ──┼──► load_fact_adverse_event ──┬──► load_fact_event_drag
   └──► load_dim_reaction  ──┘                              └──► load_fact_event_reaction
```

## Folder Structure
```text
airflow/
├── dockerfile              # Extends apache/airflow:3.3.2 with default-jre-headless for Talend jobs
├── docker-compose.yaml     # Multi-container setup (Webserver on port 8081, Scheduler, Worker, Postgres, Redis)
├── dags/
│   └── pharma_pipeline.py  # Main DAG definition
└── README.md
```

## Setup & Running Locally
1. **Prerequisites:**
   * Docker Desktop running.
   * Local SQL Server running with the `FDA_DW` schema created and TCP/IP enabled (`host.docker.internal:1433`).
   * Extracted Talend build folders placed in `C:\talend_build`.

2. **Configure Environment:**
   * Create a `.env` file inside `airflow/` containing:
     ```env
     AIRFLOW_UID=50000
     FERNET_KEY=46BKJoQYlPPOexq0OhDZnIlNepKFf87WFwLbfzqDDho=
     ```
   * Set your SQL Server `sa` password in `DB_PASS` inside `dags/pharma_pipeline.py`.

3. **Build & Start Containers:**
   ```bash
   cd airflow
   docker compose up -d --build
   ```

4. **Trigger the Pipeline:**
   * Open `http://localhost:8081` (Credentials: `airflow` / `airflow`).
   * Enable the `pharma_pipeline` toggle and click **Trigger**.