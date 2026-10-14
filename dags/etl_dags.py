from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.sdk import dag

@dag(schedule=None, catchup=False, tags=['capstone'])
def execute():
  schema = SQLExecuteQueryOperator(
    task_id='generate_schema',
    conn_id='pg_conn',
    sql='schema.sql'
  )

  run_etl = SparkSubmitOperator(
    task_id="run_spark_etl",
    conn_id="spark_default",
    application="/opt/airflow/jobs/etl.py",
    deploy_mode="client",
    packages="org.postgresql:postgresql:42.7.10"
  )

  schema >> run_etl

execute()

