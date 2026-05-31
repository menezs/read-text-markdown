# Auditoria LLM — Visualizador de Resultados

Aplicação web para navegação e inspeção de resultados de auditoria de LLMs armazenados em arquivos JSON, agrupados por chunk.

## Requisitos

- Python 3.12+
- Streamlit 1.58.0

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Execução

```bash
streamlit run app.py
```

## Estrutura

```
├── app.py                    # Entrada principal
├── components/
│   ├── filters.py            # Sidebar: modelo, arquivo, seletor de chunk
│   ├── layout.py             # Painéis redimensionáveis (Split.js) via iframe
│   └── navigation.py         # Navegação por chunk (anterior/próximo)
├── services/
│   ├── data_loader.py        # Descoberta e carregamento de dados
│   └── normalizer.py         # Normalização dos registros
├── utils/
│   ├── markdown.py           # Renderização Markdown → HTML
│   └── state.py              # Gerenciamento de estado
├── assets/
│   └── styles.css            # Estilos customizados dark mode
└── data/                     # Diretório com os arquivos JSON
```

## Funcionalidades

- Navegação por chunk (anterior/próximo)
- Três painéis redimensionáveis: Metadados + Justifications, Texto do Chunk, Passages
- Renderização Markdown completa (sintaxe highlight, tabelas, blockquotes)
- Botão "Copy Prompt" que monta o prompt de verificação com claim + passagens atuais
- Botões "Copy" individuais em cada texto (justification, chunk, passages)
- Descoberta automática de modelos e arquivos em `./data/`
- Agrupamento de resultados por chunk_index
- Persistência de layout entre navegações (localStorage)
- Dark mode elegante e profissional
