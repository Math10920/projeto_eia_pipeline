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

