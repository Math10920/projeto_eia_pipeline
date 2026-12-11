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