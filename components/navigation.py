import streamlit as st


def _go_previous():
    st.session_state.current_chunk_pos = max(0, st.session_state.current_chunk_pos - 1)


def _go_next():
    total = len(st.session_state.get("chunk_indices", []))
    st.session_state.current_chunk_pos = min(total - 1, st.session_state.current_chunk_pos + 1)


def render_navigation():
    total = len(st.session_state.get("chunk_indices", []))
    if total == 0:
        return

    col_prev, col_info, col_next = st.columns([1, 2, 1])

    current = st.session_state.current_chunk_pos
    chunk_idx = st.session_state.chunk_indices[current]

    with col_prev:
        st.button(
            "◀ Anterior",
            key="nav_prev",
            disabled=current <= 0,
            use_container_width=True,
            on_click=_go_previous,
        )

    with col_info:
        chunk_count = len(st.session_state.records_by_chunk.get(chunk_idx, []))
        st.markdown(
            f"<div style='text-align: center; padding: 6px 0; color: #8b8ba8; font-size: 14px;'>"
            f"<strong style='font-size: 16px; color: #e0e0e0;'>Chunk {chunk_idx}</strong>"
            f" &mdash; {current + 1} de {total} &mdash; {chunk_count} resultado(s)</div>",
            unsafe_allow_html=True,
        )

    with col_next:
        st.button(
            "Próximo ▶",
            key="nav_next",
            disabled=current >= total - 1,
            use_container_width=True,
            on_click=_go_next,
        )
