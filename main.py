from pathlib import Path
import os
from collections.abc import Callable

from dotenv import load_dotenv

from src.projeto_pipeline_eia_energy.bronze import extract_data
from src.projeto_pipeline_eia_energy.silver import df_transformation
from src.projeto_pipeline_eia_energy.load import load_eia_data

BASE_DIR = Path(__file__).resolve().parent
PATH_ENV = BASE_DIR / ".env"

load_dotenv(PATH_ENV)

api_key = os.getenv("API_KEY")
url = "https://api.eia.gov/v2/electricity/rto/daily-region-data/data/"

params = {
    "api_key": api_key,
    "data[]": "value",
    "sort[0][column]": "period",
    "sort[0][direction]": "desc",
    "offset": 0,
    "length": 5000,
}

table_name = "pipeline_eia_energy_projeto"


def pipeline() -> None:
    if not api_key:
        raise ValueError("Variável API_KEY não configurada no arquivo .env.")

    print("ETAPA 1: EXTRACT")
    extract_data(url, params)

    print("ETAPA 2: TRANSFORM")
    df_silver = df_transformation()

    print("ETAPA 3: LOAD")
    load_eia_data(table_name=table_name, df=df_silver)

    print("\n" + "=" * 60)
    print("Pipeline concluído com sucesso!")


if __name__ == "__main__":
    pipeline()