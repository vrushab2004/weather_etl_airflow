from airflow import DAG
from airflow.operators.bash import BashOperator
import pendulum

melbourne_tz = pendulum.timezone("Australia/Melbourne")

with DAG(
    dag_id="australia_weather_etl",
    description="Runs Australia weather ETL every day at 3pm Melbourne time",
    schedule="0 15 * * *",
    start_date=pendulum.datetime(2024, 1, 1, tz=melbourne_tz),
    catchup=False,
    tags=["weather", "australia"],
) as dag:

    run_etl = BashOperator(
        task_id="run_etl_script",
        bash_command="python /opt/airflow/dags/weather_pipeline.py",
    )