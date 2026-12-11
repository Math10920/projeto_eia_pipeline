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

def load_eia_data(
    table_name: str,
    df: pd.DataFrame,
    engine: Engine | None = None,
) -> pd.DataFrame:
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Esperado um pandas DataFrame em 'df'.")

    '''
    Criação dos Parâmetros e endpoint do psql_db
    '''
    db_engine = engine or get_engine()

    ''' 
    Se o DataFrame está vazio cria as tabelas dentro do psql
    '''

    if df.empty:
        print("Nenhum registro para carregar.")
        with db_engine.begin() as conn:
            _ensure_tables_exist(conn, main_table=table_name)
        return pd.read_sql(f'SELECT COUNT(*) AS total FROM "{table_name}"', con=db_engine)

    df_respondents = (
        df[["respondent_code", "respondent_name"]]
        .dropna(subset=["respondent_code"])
        .drop_duplicates(subset=["respondent_code"])
    )

    df_series_types = (
        df[["type", "type_name"]]
        .dropna(subset=["type"])
        .drop_duplicates(subset=["type"])
    )

    df_timezones = (
        df[["timezone", "timezone_description"]]
        .dropna(subset=["timezone"])
        .drop_duplicates(subset=["timezone"])
    )

    available_pipeline_cols = [c for c in PIPELINE_TARGET_COLS if c in df.columns]
    df_pipeline = df[available_pipeline_cols].dropna(subset=PIPELINE_CONFLICT_COLS)

    with db_engine.begin() as conn:
        _ensure_tables_exist(conn, main_table=table_name)

        _upsert_dataframe(
            conn=conn,
            df=df_respondents,
            target_table="respondents",
            staging_table="stg_respondents",
            conflict_cols=["respondent_code"],
            update_cols=["respondent_name"],
        )
        _upsert_dataframe(
            conn=conn,
            df=df_series_types,
            target_table="series_types",
            staging_table="stg_series_types",
            conflict_cols=["type"],
            update_cols=["type_name"],
        )
        _upsert_dataframe(
            conn=conn,
            df=df_timezones,
            target_table="timezones",
            staging_table="stg_timezones",
            conflict_cols=["timezone"],
            update_cols=["timezone_description"],
        )
        _upsert_dataframe(
            conn=conn,
            df=df_pipeline,
            target_table=table_name,
            staging_table=f"stg_{table_name}",
            conflict_cols=PIPELINE_CONFLICT_COLS,
        )

    print("Tabelas relacionadas e tabela principal carregadas com sucesso!")
    df_check = pd.read_sql(
        f'SELECT COUNT(*) AS total FROM "{table_name}"',
        con=db_engine,
    )
    print(f"Total de registros em {table_name}: {df_check['total'].iloc[0]}\n")
    return df_check