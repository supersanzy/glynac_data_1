from datetime import datetime
from pathlib import Path
import subprocess

from airflow.decorators import dag, task


PROJECT_ROOT = Path("/opt/airflow/project")


@dag(
    dag_id="glynac_medallion_pipeline",
    description="Runs the Silver and Gold data pipelines",
    schedule="0 1 * * *",
    start_date=datetime(2026, 12, 20),
    catchup=False,
    tags=["glynac", "medallion"],
)
def glynac_medallion_pipeline():

    @task
    def run_silver():
        subprocess.run(
            ["python", "src/silver/table_builder.py"],
            cwd=PROJECT_ROOT,
            check=True,
        )

    @task
    def run_current_state():
        subprocess.run(
            ["python", "src/silver/current_state_builder.py"],
            cwd=PROJECT_ROOT,
            check=True,
        )

    @task
    def run_gold():
        subprocess.run(
            ["python", "src/gold/table_builder.py"],
            cwd=PROJECT_ROOT,
            check=True,
        )

    silver = run_silver()
    current_state = run_current_state()
    gold = run_gold()

    silver >> current_state >> gold


glynac_medallion_pipeline()