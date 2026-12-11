import importlib
import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import Engine, create_engine, text

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"


''' Validando se o .env existe '''
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)


''' '''
PIPELINE_CONFLICT_COLS = [
    "period",
    "respondent_code",
    "type",
    "timezone",
]

PIPELINE_TARGET_COLS = [
    "period",
    "respondent_code",
    "type",
    "timezone",
    "value",
    "value_units",
    "processed_at",
]

''' CRIANDO A CONEXÃO COM O BANCO DE DADOS '''
def get_engine() -> Engine:

    ''' Parâmetros do Banco de Dados '''
    user = os.getenv("DB_USER") or os.getenv("USER")
    password = os.getenv("PASSWORD")
    database = os.getenv("DATABASE_PSQL")
    host = os.getenv("EIA_DB_HOST") or os.getenv("DB_HOST")
    port = os.getenv("EIA_DB_PORT") or os.getenv("DB_PORT")

    if not all([user, password, database]):
        raise ValueError(
            "Variáveis DB_USER/USER, PASSWORD ou DATABASE_PSQL não configuradas no .env."
        )

    ''' ENDPOINT do PSQL_DB'''
    encoded_password = quote_plus(str(password))
    url = f"postgresql+psycopg2://{user}:{encoded_password}@{host}:{port}/{database}"
    return create_engine(url)
