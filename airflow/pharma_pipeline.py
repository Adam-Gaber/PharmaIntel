from datetime import datetime
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

TALEND = "/opt/airflow/talend_build"
DATA_DIR = "/opt/airflow/data/clean_test"
DB_SERVER = "host.docker.internal"
DB_PASS = "pls enter ur password here"  
def talend(name):
    return BashOperator(
        task_id=name,
        bash_command=(
            f"bash {TALEND}/{name}/{name}_run.sh "
            f"--context_param data_folder={DATA_DIR} "
            f"--context_param reject_folder=/opt/airflow/talend_reject "
            f"--context_param FDA_DW_Server={DB_SERVER} "
            f"--context_param FDA_DW_Port=1433 "
            f"--context_param FDA_DW_Database=FDA_DW "
            f"--context_param FDA_DW_Login=sa "
            f"--context_param FDA_DW_Password={DB_PASS}"
        ),
    )

with DAG(
    dag_id="pharma_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
) as dag:
    flatten = BashOperator(
        task_id="flatten_sample",
        bash_command=(
            "cd /opt/airflow && mkdir -p data/raw && "
            "python -c \"import json; d=json.load(open('data/sample_5.json')); "
            "json.dump(d if isinstance(d, dict) else {'results': d}, "
            "open('data/raw/drug-event-0007-of-0018.json','w'))\" && "
            "python Python_Extract/flatten_sample.py"
        ),
    )

    dims = [
        talend("load_dim_country"),
        talend("load_dim_drug"),
        talend("load_dim_reaction"),
    ]

    fact_event = talend("load_fact_adverse_event")
    fact_drag = talend("load_fact_event_drag")
    fact_reaction = talend("load_fact_event_reaction")

    flatten >> dims >> fact_event >> [fact_drag, fact_reaction]