import streamlit as st


def render_chunk_panel(chunk_text: str):
    if not chunk_text:
        st.info("Nenhum texto de chunk disponível.")
        return

    if st.button("📋 Copiar Chunk", key="copy_chunk", help="Copiar texto do chunk"):
        st.toast("Copiado!", icon="✅")

    st.markdown("---")
    st.markdown(chunk_text)
