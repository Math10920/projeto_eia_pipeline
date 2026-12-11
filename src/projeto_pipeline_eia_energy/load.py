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

def _ensure_tables_exist(conn, main_table: str) -> None:
    """
    Garante que as tabelas dimensionais e a tabela principal existem com suas chaves.
    """
    conn.execute(
        text("""
            CREATE TABLE IF NOT EXISTS "respondents" (
                "respondent_code" TEXT PRIMARY KEY,
                "respondent_name" TEXT
            );
        """)
    )
    conn.execute(
        text("""
            CREATE TABLE IF NOT EXISTS "series_types" (
                "type" TEXT PRIMARY KEY,
                "type_name" TEXT
            );
        """)
    )
    conn.execute(
        text("""
            CREATE TABLE IF NOT EXISTS "timezones" (
                "timezone" TEXT PRIMARY KEY,
                "timezone_description" TEXT
            );
        """)
    )
    conn.execute(
        text(f"""
            CREATE TABLE IF NOT EXISTS "{main_table}" (
                "period" TEXT NOT NULL,
                "respondent_code" TEXT NOT NULL,
                "type" TEXT NOT NULL,
                "timezone" TEXT NOT NULL,
                "value" DOUBLE PRECISION,
                "value_units" TEXT,
                "processed_at" TEXT,
                PRIMARY KEY ("period", "respondent_code", "type", "timezone")
            );
        """)
    )

def _upsert_dataframe(
    conn,
    df: pd.DataFrame,
    target_table: str,
    staging_table: str,
    conflict_cols: list[str],
    update_cols: list[str] | None = None,
) -> None:

    if df.empty:
        return

    
    df_clean = df.drop_duplicates(subset=conflict_cols).reset_index(drop=True)
    cols = list(df_clean.columns)
    cols_sql = ", ".join(f'"{c}"' for c in cols)
    conflict_sql = ", ".join(f'"{c}"' for c in conflict_cols)

    cols_to_update = (
        update_cols
        if update_cols is not None
        else [c for c in cols if c not in conflict_cols]
    )

    df_clean.to_sql(
        name=staging_table,
        con=conn,
        if_exists="replace",
        index=False,
    )

    if cols_to_update:
        update_sql = ", ".join(f'"{c}" = EXCLUDED."{c}"' for c in cols_to_update)
        conflict_action = f"DO UPDATE SET {update_sql}"
    else:
        conflict_action = "DO NOTHING"

    sql = text(f"""
        INSERT INTO "{target_table}" ({cols_sql})
        SELECT {cols_sql} FROM "{staging_table}"
        ON CONFLICT ({conflict_sql})
        {conflict_action};
    """)
    conn.execute(sql)
    conn.execute(text(f'DROP TABLE IF EXISTS "{staging_table}";'))