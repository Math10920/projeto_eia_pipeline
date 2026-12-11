from datetime import datetime, timezone
import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
PATH_NAME = BASE_DIR / "data" / "raw_data.json"

''' 
Carregamento do arquivo raw_data.json 
'''
def load_dataframe(path_name: str | Path) -> pd.DataFrame:
    ''' 
    Validando se o caminho existe
    '''
    path = Path(path_name)

    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")

    '''
    Carregando o arquivo por meio do caminho existente
    '''
    with path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    '''
    Validando se a instância for um dicionário ou uma lista
    '''

    if isinstance(raw_data, dict):
        response = raw_data.get("response")
        if not isinstance(response, dict) or "data" not in response:
            raise KeyError("O JSON não contém 'response.data'")
        records = response["data"]
    else:
        records = raw_data

    if not isinstance(records, list):
        raise TypeError("Os dados da API devem estar em uma lista")

    return pd.json_normalize(records)