from typing import List

import streamlit as st


def render_passages_panel(passages: List[str]):
    if not passages:
        st.info("Nenhuma passagem disponível.")
        return

    for i, passage in enumerate(passages, 1):
        col_label, col_copy = st.columns([6, 1])
        with col_label:
            st.markdown(f"**Passage {i}**")
        with col_copy:
            if st.button("📋", key=f"copy_passage_{i}", help="Copiar"):
                st.toast("Copiado!", icon="✅")

        st.markdown("---")
        st.markdown(passage)
        st.markdown("")
