from typing import List

import streamlit as st

from services.data_loader import discover_files, discover_models


def render_sidebar():
    models = discover_models()
    if not models:
        st.sidebar.warning("Nenhum diretório encontrado em ./data/")
        return

    with st.sidebar:
        st.markdown(
            "<h1 style='font-size: 1.2rem; font-weight: 600; margin-bottom: 0.5rem;'>🔍 Auditoria LLM</h1>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        _render_model_selector(models)
        _render_file_selector()
        st.markdown("---")
        _ensure_data_loaded()
        _render_chunk_selector()


def _ensure_data_loaded():
    model = st.session_state.get("model")
    file_ = st.session_state.get("file")
    if not model or not file_:
        return
    if st.session_state.get("records"):
        return

    import os

    from services.data_loader import load_and_flatten_json

    file_path = os.path.join("data", model, file_)
    records = load_and_flatten_json(file_path)
    if records:
        chunk_indices = sorted(set(r["chunk_index"] for r in records))
        records_by_chunk = {idx: [] for idx in chunk_indices}
        for r in records:
            records_by_chunk[r["chunk_index"]].append(r)

        st.session_state.records = records
        st.session_state.chunk_indices = chunk_indices
        st.session_state.records_by_chunk = records_by_chunk
        st.session_state.current_chunk_pos = 0
    else:
        st.warning("Nenhum registro encontrado.")


def _render_model_selector(models: List[str]):
    current_model = st.session_state.get("model")
    model_index = 0
    if current_model and current_model in models:
        model_index = models.index(current_model)

    selected_model = st.selectbox(
        "Modelo",
        options=models,
        index=model_index,
        key="sidebar_model",
    )

    if selected_model != st.session_state.get("model"):
        st.session_state.model = selected_model
        st.session_state.file = None
        st.session_state.records = []
        st.session_state.records_by_chunk = {}
        st.session_state.chunk_indices = []
        st.session_state.current_chunk_pos = 0


def _render_file_selector():
    model = st.session_state.get("model")
    if not model:
        st.info("Selecione um modelo primeiro")
        return

    files = discover_files(model)
    if not files:
        st.warning("Nenhum arquivo JSON encontrado")
        return

    current_file = st.session_state.get("file")
    file_index = 0
    if current_file and current_file in files:
        file_index = files.index(current_file)

    selected_file = st.selectbox(
        "Arquivo",
        options=files,
        index=file_index,
        key="sidebar_file",
    )

    if selected_file != st.session_state.get("file"):
        st.session_state.file = selected_file
        st.session_state.records = []
        st.session_state.records_by_chunk = {}
        st.session_state.chunk_indices = []
        st.session_state.current_chunk_pos = 0


def _render_chunk_selector():
    chunk_indices = st.session_state.get("chunk_indices", [])
    if not chunk_indices:
        return

    current_pos = st.session_state.get("current_chunk_pos", 0)
    current_idx = chunk_indices[current_pos]

    str_options = [str(idx) for idx in chunk_indices]
    current_str = str(current_idx)
    sel_index = str_options.index(current_str)

    selected_str = st.selectbox(
        "Chunk Index",
        options=str_options,
        index=sel_index,
    )

    if selected_str != current_str:
        new_pos = str_options.index(selected_str)
        st.session_state.current_chunk_pos = new_pos
