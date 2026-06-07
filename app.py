import base64
import os
import urllib.parse

import streamlit as st

from components.filters import render_sidebar
from components.layout import render_chunk_layout
from components.navigation import render_navigation
from services.data_loader import load_and_flatten_json
from utils.state import init_session_state

PROMPT_TEMPLATE = """\
You are a strict evidence-grounded verification system.

Your task is to classify the relationship between the CLAIM and the PROVIDED EVIDENCE.
- The claim will be between the tags: <claim>...</claim>
- The evidence will be between the tags: <evidence>...</evidence>

You **MUST** evaluate the claim using **ONLY** the provided evidence.
You MUST completely ignore:
- prior conversation context
- chat history
- world knowledge
- assumptions
- common sense not explicitly supported by the evidence
- information outside the evidence block

Claim:
<claim>
{claim}
</claim>

Evidence:
<evidence>
{joined_passages}
</evidence>

Definitions:

- SUPPORTED:
  The claim is explicitly stated or can be directly inferred ONLY from the provided evidence.

- UNSUPPORTED:
  The evidence does not contain enough information to verify the claim.
  This includes cases where:
  - the claim may be true in reality, but is not grounded in the evidence
  - the evidence is incomplete, vague, or insufficient
  - verification would require external knowledge or assumptions

- CONTRADICTED:
  The evidence explicitly conflicts with or disproves the claim.

Critical Rules:
- Treat the evidence as the ONLY source of truth
- Never use external knowledge
- Never use information from previous messages or conversation history
- Never infer missing facts unless they are directly supported by the evidence
- If the evidence is ambiguous or incomplete, return UNSUPPORTED
- Prefer UNSUPPORTED over SUPPORTED when uncertain
- Only classify as CONTRADICTED when the evidence clearly conflicts with the claim

Instructions:
- Always reply in Brazilian Portuguese.
- Respond ONLY with valid JSON
- Do not include markdown
- Do not include explanations outside the JSON
- The JSON must contain exactly these fields:
  - "label"
  - "justification"

Output format:
{
  "label": "SUPPORTED | UNSUPPORTED | CONTRADICTED",
  "justification": "brief evidence-grounded explanation"
}
"""

st.set_page_config(
    page_title="Auditoria LLM",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

with open(os.path.join(os.path.dirname(__file__), "assets", "styles.css")) as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

init_session_state()

render_sidebar()

model = st.session_state.get("model")
file = st.session_state.get("file")

if not model or not file:
    st.info("👈 Selecione um modelo e um arquivo na barra lateral para começar.")
    st.stop()

file_path = os.path.join("data", model, file)

if not st.session_state.get("records"):
    with st.spinner("Carregando dados..."):
        records = load_and_flatten_json(file_path)
        if not records:
            st.warning("Nenhum registro encontrado no arquivo selecionado.")
            st.stop()

        chunk_indices = sorted(set(r["chunk_index"] for r in records))
        records_by_chunk = {idx: [] for idx in chunk_indices}
        for r in records:
            records_by_chunk[r["chunk_index"]].append(r)

        st.session_state.records = records
        st.session_state.chunk_indices = chunk_indices
        st.session_state.records_by_chunk = records_by_chunk
        st.session_state.current_chunk_pos = 0

chunk_indices = st.session_state.chunk_indices
current_pos = st.session_state.current_chunk_pos

if current_pos >= len(chunk_indices):
    current_pos = max(0, len(chunk_indices) - 1)
    st.session_state.current_chunk_pos = current_pos

current_chunk_idx = chunk_indices[current_pos]
chunk_records = st.session_state.records_by_chunk.get(current_chunk_idx, [])

chunk_text = chunk_records[0].get("chunk_text", "")

joined_passages = "\n---\n".join(
    p for r in chunk_records for p in r.get("passages", [])
)

prompt = PROMPT_TEMPLATE.replace("{claim}", chunk_text).replace("{joined_passages}", joined_passages)
prompt_url = urllib.parse.quote(prompt, safe="")

col1, col2 = st.columns([4, 1])
with col1:
    st.markdown(
        f"""
        <div class="context-indicator">
            <span class="context-item">
                <span class="context-label">Modelo</span>
                <span class="context-value">{model}</span>
            </span>
            <span class="context-item">
                <span class="context-label">Arquivo</span>
                <span class="context-value">{file}</span>
            </span>
            <span class="context-item">
                <span class="context-label">Chunk</span>
                <span class="context-value">#{current_chunk_idx}</span>
            </span>
            <span class="context-item">
                <span class="context-label">Resultados</span>
                <span class="context-value">{len(chunk_records)}</span>
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    button_html = f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"><style>
        body {{ margin: 0; padding: 0; display: flex; align-items: center; height: 44px; }}
        button {{
            padding:6px 14px; font-size:11px; font-weight:700;
            text-transform:uppercase; letter-spacing:0.5px;
            background:#1a1a2e; color:#fbbf24;
            border:1.5px solid #fbbf24; border-radius:6px;
            cursor:pointer; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
            transition:all 0.15s; white-space:nowrap; width:100%;
            box-shadow:0 0 6px rgba(251,191,36,0.15);
        }}
        button:hover {{ background:#2a2a1e; border-color:#fcd34d; }}
    </style></head>
    <body>
        <button onclick="
            var ta=document.createElement('textarea');
            ta.value=decodeURIComponent('{prompt_url}');
            document.body.appendChild(ta);
            ta.select();
            document.execCommand('copy');
            document.body.removeChild(ta);
            this.textContent='Copied!';
            var s=this;
            setTimeout(function(){{s.textContent='Copy Prompt';}},2000);
        ">Copy Prompt</button>
    </body>
    </html>
    """
    button_b64 = base64.b64encode(button_html.encode("utf-8")).decode("ascii")
    st.iframe(f"data:text/html;charset=utf-8;base64,{button_b64}", height=44)

st.markdown("---")

render_chunk_layout(records=chunk_records, chunk_index=current_chunk_idx)

st.markdown("---")

render_navigation()
