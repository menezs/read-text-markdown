import json
import os
from typing import List

import streamlit as st

from models.schema import NormalizedRecord
from services.normalizer import flatten_documents

DATA_DIR = "data"


def discover_models() -> List[str]:
    if not os.path.isdir(DATA_DIR):
        return []
    models = sorted(
        d
        for d in os.listdir(DATA_DIR)
        if os.path.isdir(os.path.join(DATA_DIR, d)) and not d.startswith(".")
    )
    return models


def discover_files(model: str) -> List[str]:
    model_dir = os.path.join(DATA_DIR, model)
    if not os.path.isdir(model_dir):
        return []
    files = sorted(f for f in os.listdir(model_dir) if f.endswith(".json"))
    return files


@st.cache_data(ttl=3600)
def load_and_flatten_json(path: str) -> List[NormalizedRecord]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError:
        st.error(f"Arquivo JSON inválido: {os.path.basename(path)}")
        return []
    except FileNotFoundError:
        st.error(f"Arquivo não encontrado: {path}")
        return []
    except Exception as e:
        st.error(f"Erro ao ler arquivo: {e}")
        return []

    if not isinstance(data, dict):
        st.error("Formato inválido: raiz do JSON deve ser um objeto.")
        return []

    try:
        records = flatten_documents(data)
    except Exception as e:
        st.error(f"Erro ao processar dados: {e}")
        return []

    if not records:
        st.info("Nenhum registro encontrado no arquivo.")

    return records
