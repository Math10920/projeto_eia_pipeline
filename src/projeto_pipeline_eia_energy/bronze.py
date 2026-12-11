import json
import os
from pathlib import Path
from dotenv import load_dotenv
import requests


''' Criando caminho do arquivo .env'''
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"
DEFAULT_OUTPUT_PATH = BASE_DIR / "data" / "raw_data.json"

if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)

URL = "https://api.eia.gov/v2/electricity/rto/daily-region-data/data/"

''' Parâmetros da url que serão utilizados para o request '''
def get_default_params() -> dict:
    return {
        "api_key": os.getenv("API_KEY"),
        "data[]": "value",
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "offset": 0,
        "length": 5000,
    }


def extract_data(
    url: str = URL,
    params: dict | None = None,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> dict:

    ''' Parâmetro de requisição e Response'''
    request_params = dict(params or get_default_params())
    if not request_params.get("api_key"):
        raise ValueError("Variável API_KEY não configurada no arquivo .env.")

    
    response = requests.get(url, params=request_params, timeout=30)
    response.raise_for_status()


    ''' Validando status_code == 200 '''
    if response.status_code != 200:
        print("Nenhum dado retornado!")
        return {}

    data = response.json()
        
    ''' Validando caminho (Path)'''
    target_path = Path(output_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    ''' Guardando os dados dentro do caminho alvo -> pasta "data"'''
    with target_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    print(f"Arquivo salvo em {target_path}")
    return data

''' Iniciando chamada de função '''
if __name__ == "__main__":
    extract_data()