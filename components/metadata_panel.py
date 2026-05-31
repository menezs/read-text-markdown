from typing import Dict, Any

import streamlit as st

from utils.markdown import md_to_html


def render_metadata_panel(record: Dict[str, Any]):
    if not record:
        st.info("Nenhum registro selecionado.")
        return

    label = record.get("label", "")
    score = record.get("score", 0)
    score_str = f"{score:.2f}" if isinstance(score, float) else str(score)

    cols = st.columns([1, 3])
    with cols[0]:
        _render_badge(label)
    with cols[1]:
        st.metric("Score", score_str, delta=None)

    mcol1, mcol2, mcol3 = st.columns(3)
    mcol1.metric("Supported", record.get("total_supported", 0))
    mcol2.metric("Unsupported", record.get("total_unsupported", 0))
    mcol3.metric("Contradicted", record.get("total_contradicted", 0))

    with st.expander("Chunk Index", expanded=False):
        st.code(f"#{record.get('chunk_index', '-')}", language=None)

    with st.expander("Documento", expanded=False):
        st.code(record.get("doc_path", "-"), language=None)

    with st.expander("Arquivo Resposta", expanded=False):
        st.code(record.get("answer_path", "-"), language=None)

    with st.expander("Claim", expanded=True):
        claim = record.get("claim", "")
        st.markdown(claim)

    with st.expander("Justification", expanded=True):
        justification = record.get("justification", "")
        st.markdown(justification)


def _render_badge(label: str):
    color_map = {
        "SUPPORTED": ("#4ade80", "#1a3a2a"),
        "UNSUPPORTED": ("#f87171", "#3a1a1a"),
        "CONTRADICTED": ("#fbbf24", "#3a2a1a"),
    }
    fg, bg = color_map.get(label, ("#8b8ba8", "#1e1e2e"))
    st.markdown(
        f"<span style='display:inline-block;padding:2px 10px;border-radius:4px;"
        f"font-size:12px;font-weight:600;text-transform:uppercase;"
        f"letter-spacing:0.5px;color:{fg};background:{bg};'>{label}</span>",
        unsafe_allow_html=True,
    )
