import base64
import html as _html
from typing import Any, Dict, List

import streamlit as st

from utils.markdown import md_to_html

LAYOUT_KEY = "chunk-layout"


def render_chunk_layout(records: List[Dict[str, Any]], chunk_index: int):
    if not records:
        st.info("Nenhum resultado para este chunk.")
        return

    chunk_text = records[0].get("chunk_text", "")

    metadata_html = _build_metadata_html(records, chunk_index)
    chunk_html = _build_chunk_text_html(chunk_text)
    passages_html = _build_passages_html(records)

    html = _build_resizable_html(metadata_html, chunk_html, passages_html)
    encoded = base64.b64encode(html.encode("utf-8")).decode("ascii")
    st.iframe(f"data:text/html;charset=utf-8;base64,{encoded}", height=700)


def _build_metadata_html(records: List[Dict[str, Any]], chunk_index: int) -> str:
    doc_path = records[0].get("doc_path", "")
    total = len(records)

    label_counts: Dict[str, int] = {}
    for r in records:
        lbl = r.get("label", "N/A")
        label_counts[lbl] = label_counts.get(lbl, 0) + 1

    labels_summary = ""
    for lbl in ["SUPPORTED", "UNSUPPORTED", "CONTRADICTED"]:
        count = label_counts.get(lbl, 0)
        if count > 0:
            badge_class = f"badge-{lbl.lower()}"
            labels_summary += f'<span class="metadata-badge {badge_class}">{lbl}: {count}</span> '

    scores = [r.get("score", 0) for r in records if isinstance(r.get("score"), (int, float))]
    avg_score = sum(scores) / len(scores) if scores else 0

    justifications_html = ""
    for i, rec in enumerate(records):
        justification = rec.get("justification", "")
        if not justification:
            continue
        label = rec.get("label", "")
        badge_class = "badge-default"
        if label == "SUPPORTED":
            badge_class = "badge-supported"
        elif label == "UNSUPPORTED":
            badge_class = "badge-unsupported"
        elif label == "CONTRADICTED":
            badge_class = "badge-contradicted"

        justifications_html += f"""
        <div class="just-card">
            <div class="just-header">
                <span class="just-num">Justification {i + 1}</span>
                <div class="just-header-right">
                    <span class="metadata-badge {badge_class}">{label or 'N/A'}</span>
                    <button class="copy-btn" onclick="copyText(this)">Copy</button>
                </div>
            </div>
            <div class="markdown-content" data-copy="true">{md_to_html(justification)}</div>
        </div>
        """

    return f"""
    <div class="section-title">Metadados</div>
    <div class="meta-summary">
        <div class="meta-row"><span class="meta-label">Documento</span><span class="meta-value path">{_escape_html(doc_path)}</span></div>
        <div class="meta-row"><span class="meta-label">Chunk</span><span class="meta-value">#{chunk_index}</span></div>
        <div class="meta-row"><span class="meta-label">Resultados</span><span class="meta-value">{total}</span></div>
        <div class="meta-row"><span class="meta-label">Score Médio</span><span class="meta-value">{avg_score:.2f}</span></div>
        <div class="meta-row"><span class="meta-label">Labels</span><span class="meta-value">{labels_summary}</span></div>
    </div>
    {justifications_html}
    """


def _build_chunk_text_html(chunk_text: str) -> str:
    rendered = md_to_html(chunk_text)
    return f"""
    <div class="section-title">Texto do Chunk</div>
    <div class="copy-container">
        <div class="copy-container-bar">
            <button class="copy-btn" onclick="copyText(this)">Copy</button>
        </div>
        <div class="markdown-content" data-copy="true">{rendered}</div>
    </div>
    """


def _build_passages_html(records: List[Dict[str, Any]]) -> str:
    sections = ""

    for i, rec in enumerate(records):
        passages_html = ""
        for j, p in enumerate(rec.get("passages", []), 1):
            passages_html += f"""
            <div class="passage-block">
                <div class="passage-block-header">
                    <span class="passage-label">Passage {j} (Resultado {i + 1})</span>
                    <button class="copy-btn" onclick="copyText(this)">Copy</button>
                </div>
                <div class="markdown-content" data-copy="true">{md_to_html(p)}</div>
            </div>
            """
        if not passages_html:
            continue
        sections += f"""
        <div class="passage-group">
            {passages_html}
        </div>
        """

    if not sections:
        return '<div class="section-title" style="color:#6c6c8a;">Nenhum passage disponível</div>'

    return f"""
    <div class="section-title">Passages ({len(records)} resultado(s))</div>
    {sections}
    """


def _escape_html(text: str) -> str:
    text = _html.unescape(text)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _build_resizable_html(metadata_html: str, chunk_html: str, passages_html: str) -> str:
    return f"""
    <!DOCTYPE html>
    <html data-theme="dark">
    <head>
        <meta charset="utf-8">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
                background: #0e1117;
                color: #e0e0e0;
                height: 100vh;
                overflow: hidden;
            }}
            .container {{ display: flex; height: 100vh; width: 100%; }}
            .left-col {{ display: flex; flex-direction: column; overflow: hidden; }}
            .panel {{ overflow-y: auto; padding: 16px 20px; }}
            .panel::-webkit-scrollbar {{ width: 8px; }}
            .panel::-webkit-scrollbar-track {{ background: transparent; }}
            .panel::-webkit-scrollbar-thumb {{ background: #2e2e3e; border-radius: 4px; }}
            .panel::-webkit-scrollbar-thumb:hover {{ background: #3e3e5e; }}

            .gutter {{
                background: #1e1e2e;
                background-repeat: no-repeat;
                background-position: 50%;
            }}
            .gutter.gutter-horizontal {{
                cursor: col-resize;
                width: 6px !important;
                background-image: url('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAUAAAAeCAYAAADkftS9AAAAIklEQVQoU2M4c+bMfxAGAgYYmwGrIIiDjrELjpo5aiZeMwF+yNnOs5KSvgAAAABJRU5ErkJggg==');
            }}
            .gutter.gutter-vertical {{
                cursor: row-resize;
                height: 6px !important;
                background-image: url('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAB4AAAAFCAMAAABl/6zIAAAABlBMVEUAAADA0MpmLo3hAAAAAnRSTlMAxKGuHwAAACdJREFUeNqFwYEAAAAAw6D5U5/gBlUBAEBLAH4AAP4AAD4AAP4AAP4AAP4AAf4BEqgA7+bWAAAAAElFTkSuQmCC');
            }}
            .gutter:hover {{ background-color: #3b3b5c; }}
            .gutter:active {{ background-color: #5c5c8a; }}

            #metadata-panel {{ background: #0e1117; border-bottom: 1px solid #1e1e2e; }}
            #chunk-panel {{ background: #0e1117; }}
            #passages-panel {{ background: #111319; border-left: 1px solid #1e1e2e; }}

            .section-title {{
                font-size: 11px; font-weight: 600; text-transform: uppercase;
                letter-spacing: 0.8px; color: #6c6c8a;
                margin-bottom: 12px; padding-bottom: 6px;
                border-bottom: 1px solid #1e1e2e;
            }}

            .meta-summary {{ margin-bottom: 4px; }}
            .meta-row {{ display: flex; align-items: baseline; gap: 8px; margin-bottom: 6px; font-size: 13px; }}
            .meta-label {{ color: #6c6c8a; font-weight: 500; min-width: 80px; }}
            .meta-value {{ color: #e0e0e0; }}
            .meta-value.path {{ font-family: 'SF Mono', 'Fira Code', monospace; font-size: 12px; color: #8b8ba8; word-break: break-all; }}

            .just-card {{
                background: #0a0a12; border: 1px solid #1e1e2e; border-radius: 6px;
                padding: 10px 12px; margin-bottom: 8px;
            }}
            .just-header {{
                display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;
            }}
            .just-header-right {{
                display: flex; align-items: center; gap: 6px;
            }}
            .just-num {{ font-size: 11px; font-weight: 600; color: #a0a0b8; }}

            .passage-group {{
                margin-bottom: 12px;
            }}

            .metadata-badge {{
                display: inline-block; padding: 2px 8px; border-radius: 4px;
                font-size: 10px; font-weight: 600; text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            .badge-supported {{ background: #1a3a2a; color: #4ade80; }}
            .badge-unsupported {{ background: #3a1a1a; color: #f87171; }}
            .badge-contradicted {{ background: #3a2a1a; color: #fbbf24; }}
            .badge-default {{ background: #1e1e2e; color: #8b8ba8; }}

            .markdown-content h1 {{ font-size: 1.4em; margin: 0.5em 0 0.3em; color: #f0f0f0; }}
            .markdown-content h2 {{ font-size: 1.2em; margin: 0.5em 0 0.3em; color: #f0f0f0; }}
            .markdown-content h3 {{ font-size: 1.1em; margin: 0.5em 0 0.3em; color: #e8e8e8; }}
            .markdown-content p {{ margin: 0.4em 0; line-height: 1.65; }}
            .markdown-content ul, .markdown-content ol {{ margin: 0.4em 0; padding-left: 1.5em; }}
            .markdown-content li {{ margin: 0.2em 0; }}
            .markdown-content blockquote {{
                border-left: 3px solid #3b3b5c; margin: 0.5em 0;
                padding: 0.3em 1em; color: #a0a0b8;
                background: #0a0a12; border-radius: 0 4px 4px 0;
            }}
            .markdown-content code {{
                background: #1a1a2e; padding: 2px 6px; border-radius: 3px;
                font-family: 'SF Mono', 'Fira Code', monospace;
                font-size: 0.9em; color: #c0c0e0;
            }}
            .markdown-content pre {{
                background: #0a0a12; border: 1px solid #1e1e2e;
                border-radius: 6px; padding: 12px 16px;
                overflow-x: auto; margin: 0.5em 0;
            }}
            .markdown-content pre code {{ background: none; padding: 0; font-size: 13px; line-height: 1.5; }}
            .markdown-content table {{
                border-collapse: collapse; margin: 0.5em 0; width: 100%; font-size: 13px;
            }}
            .markdown-content th, .markdown-content td {{
                border: 1px solid #2e2e3e; padding: 8px 12px; text-align: left;
            }}
            .markdown-content th {{ background: #1a1a2e; font-weight: 600; color: #c0c0d8; }}
            .markdown-content td {{ background: #0e1117; }}
            .markdown-content a {{ color: #60a5fa; text-decoration: none; }}
            .markdown-content a:hover {{ text-decoration: underline; }}
            .markdown-content hr {{ border: none; border-top: 1px solid #1e1e2e; margin: 1em 0; }}
            .markdown-content img {{ max-width: 100%; border-radius: 6px; }}

            .passage-block {{
                margin-top: 8px; padding: 8px 10px;
                background: #0a0a12; border-radius: 6px;
                border-left: 2px solid #3b3b5c;
            }}
            .passage-block-header {{
                display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;
            }}
            .passage-label {{
                font-size: 10px; font-weight: 600; text-transform: uppercase;
                letter-spacing: 0.5px; color: #6c6c8a; margin-bottom: 4px;
            }}

            .copy-btn {{
                display: inline-flex; align-items: center; gap: 4px;
                padding: 2px 8px;
                font-size: 10px; font-weight: 500; text-transform: uppercase;
                letter-spacing: 0.5px;
                background: #1a1a2e; color: #8b8ba8; border: 1px solid #2e2e3e;
                border-radius: 4px; cursor: pointer; opacity: 0.7;
                transition: all 0.15s; font-family: inherit;
            }}
            .copy-btn:hover {{ opacity: 1; background: #2e2e3e; color: #c0c0d8; }}
            .copy-btn:active {{ background: #3e3e5e; }}

            @media (max-width: 768px) {{
                .panel {{ padding: 10px 12px; }}
                .section-title {{ font-size: 10px; }}
                .meta-row {{ font-size: 12px; flex-wrap: wrap; }}
                .just-card {{ padding: 8px 10px; }}
                .markdown-content p {{ font-size: 13px; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="left-col" id="left-col">
                <div class="panel" id="metadata-panel">{metadata_html}</div>
                <div class="panel" id="chunk-panel">{chunk_html}</div>
            </div>
            <div class="panel" id="passages-panel">{passages_html}</div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/split.js@1.6.5/dist/split.min.js"></script>
        <script>
            var hSizes = null, vSizes = null;
            try {{
                var saved = JSON.parse(localStorage.getItem('{LAYOUT_KEY}_sizes'));
                hSizes = saved ? saved.h : null;
                vSizes = saved ? saved.v : null;
            }} catch(e) {{}}

            var mainSplit = Split(['#left-col', '#passages-panel'], {{
                direction: 'horizontal',
                sizes: hSizes || [40, 60],
                minSize: [300, 300],
                gutterSize: 6,
                onDragEnd: function(sizes) {{ saveSizes(); }}
            }});

            var leftSplit = Split(['#metadata-panel', '#chunk-panel'], {{
                direction: 'vertical',
                sizes: vSizes || [45, 55],
                minSize: [120, 120],
                gutterSize: 6,
                onDragEnd: function(sizes) {{ saveSizes(); }}
            }});

            function copyText(btn) {{
                var el = btn.closest('.just-card,.passage-block,.copy-container');
                if (el) el = el.querySelector('[data-copy]');
                if (!el) return;
                var text = el.innerText || el.textContent;
                var ta = document.createElement('textarea');
                ta.value = text.trim();
                ta.style.position = 'fixed';
                ta.style.left = '-9999px';
                document.body.appendChild(ta);
                ta.select();
                try {{
                    document.execCommand('copy');
                    btn.textContent = 'Copied!';
                    setTimeout(function() {{ btn.textContent = 'Copy'; }}, 2000);
                }} catch(e) {{
                    btn.textContent = 'Error';
                }}
                document.body.removeChild(ta);
            }}

            function saveSizes() {{
                try {{
                    localStorage.setItem('{LAYOUT_KEY}_sizes', JSON.stringify({{
                        h: mainSplit.getSizes(),
                        v: leftSplit.getSizes()
                    }}));
                }} catch(e) {{}}
            }}
        </script>
    </body>
    </html>
    """
