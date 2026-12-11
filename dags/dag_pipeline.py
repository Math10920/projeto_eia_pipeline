from datetime import datetime, timedelta
import os
from pathlib import Path
import sys

from airflow.decorators import dag, task  # type: ignore[import-unresolved]


def _get_base_dir() -> Path:
    file_path = Path(__file__).resolve()
    if (file_path.parents[1] / "src").exists():
        return file_path.parents[1]
    return file_path.parents[2]


def _ensure_project_on_path(base_dir: Path) -> None:
    if str(base_dir) not in sys.path:
        sys.path.insert(0, str(base_dir))

    env_path = base_dir / ".env"
    if env_path.exists():
        from dotenv import load_dotenv

        load_dotenv(env_path, override=False)


def _get_eia_params() -> dict:
    return {
        "api_key": os.getenv("API_KEY"),
        "data[]": "value",
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "offset": 100,
        "length": 5000,
    }


@dag(
    dag_id="projeto_pipeline_eia_energy",
    default_args={
        "owner": "matheus",
        "depends_on_past": False,
        "retries": 3,
        "retry_delay": timedelta(minutes=5),
    },
    description="Pipeline ETL/ELT para dados de energia da EIA",
    schedule="0 */1 * * *",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    tags=["energy_data", "etl", "eia_pipeline"],
)
def eia_dag():
    url = "https://api.eia.gov/v2/electricity/rto/daily-region-data/data/"

    @task
    def extract() -> str:
        base_dir = _get_base_dir()
        _ensure_project_on_path(base_dir)

        from src.projeto_pipeline_eia_energy.bronze import extract_data

        raw_path = base_dir / "data" / "raw_data.json"
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        extract_data(url=url, params=_get_eia_params(), output_path=raw_path)
        return str(raw_path)

    @task
    def transform(raw_json_path: str) -> str:
        base_dir = _get_base_dir()
        _ensure_project_on_path(base_dir)

        from src.projeto_pipeline_eia_energy.silver import df_transformation

        df = df_transformation(path_name=raw_json_path)
        silver_path = base_dir / "data" / "pipeline_eia_energy.parquet"
        silver_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(silver_path, index=False)
        return str(silver_path)

    @task
    def load(parquet_path: str) -> None:
        base_dir = _get_base_dir()
        _ensure_project_on_path(base_dir)

        import pandas as pd
        from src.projeto_pipeline_eia_energy.load import load_eia_data

        df = pd.read_parquet(parquet_path)
        load_eia_data(df=df, table_name="pipeline_eia_energy")

    raw_file = extract()
    silver_file = transform(raw_file)
    load(silver_file)


eia_dag()