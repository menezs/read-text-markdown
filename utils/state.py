import streamlit as st


def init_session_state():
    defaults = {
        "model": None,
        "file": None,
        "records": [],
        "records_by_chunk": {},
        "chunk_indices": [],
        "current_chunk_pos": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
