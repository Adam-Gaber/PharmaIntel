from datetime import datetime
from airflow.sdk import chain
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

TALEND = "/opt/airflow/talend_build"

def talend(name):
    return BashOperator(
        task_id=name,
        bash_command=f"bash {TALEND}/{name}_0.1/{name}/{name}_run.sh ",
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

    facts = [
        talend("load_fact_adverse_event"),
        talend("load_fact_event_drag"),
        talend("load_fact_event_reaction"),
    ]

    chain(flatten , dims , facts)