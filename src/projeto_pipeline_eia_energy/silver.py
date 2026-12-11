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

'''
Retirando dados duplicados
'''
def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        print("DataFrame vazio")
        return df
    return df.drop_duplicates().reset_index(drop=True)

'''
Normalizando as colunas retirando " " e "-" para "_"
'''
def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [
        col.strip().lower().replace(" ", "_").replace("-", "_")
        for col in df.columns
    ]
    return df

'''
transformando valores
'''
def transform_values(df: pd.DataFrame) -> pd.DataFrame:
    if "value" in df.columns:
        df["value"] = pd.to_numeric(df["value"], errors="coerce").astype("float64")

    if "period" in df.columns:
        df["period"] = pd.to_datetime(df["period"], errors="coerce")

    return df

'''
Renomeando colunas
'''
def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    if "respondent" in df.columns:
        df = df.rename(columns={"respondent": "respondent_code"})
    return df

'''
Função responsável pela chamada das outras funções para deixar o código mais pythônico
'''
def df_transformation(path_name: str | Path = PATH_NAME) -> pd.DataFrame:
    df = load_dataframe(path_name)
    df = drop_duplicates(df)
    df = normalize_columns(df)
    df = transform_values(df)
    df = rename_columns(df)
    df["processed_at"] = datetime.now(timezone.utc)

    print(df.info())
    return df

'''
Validando __name__ -> main para chamada da função
'''
if __name__ == "__main__":
    df_transformation()