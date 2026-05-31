from typing import Any, Dict, List

from models.schema import NormalizedRecord


def flatten_documents(data: Dict[str, Any]) -> List[NormalizedRecord]:
    records: List[NormalizedRecord] = []
    answer_path = data.get("answer_path", "")
    documents = data.get("documents", [])

    if not isinstance(documents, list):
        return records

    for doc in documents:
        if not isinstance(doc, dict):
            continue
        doc_path = doc.get("doc_path", "")
        chunks = doc.get("chunks_audit", [])

        if not isinstance(chunks, list):
            continue

        for chunk in chunks:
            if not isinstance(chunk, dict):
                continue
            chunk_index = chunk.get("chunk_index", 0)
            chunk_text = chunk.get("chunk_text", "")
            score = chunk.get("score", 0.0)
            total_supported = chunk.get("total_supported", 0)
            total_unsupported = chunk.get("total_unsupported", 0)
            total_contradicted = chunk.get("total_contradicted", 0)
            results = chunk.get("results", [])

            if not isinstance(results, list):
                continue

            for result in results:
                if not isinstance(result, dict):
                    continue
                record: NormalizedRecord = {
                    "answer_path": answer_path,
                    "doc_path": doc_path,
                    "chunk_index": chunk_index,
                    "chunk_text": chunk_text,
                    "score": score,
                    "total_supported": total_supported,
                    "total_unsupported": total_unsupported,
                    "total_contradicted": total_contradicted,
                    "label": result.get("label", ""),
                    "claim": result.get("claim", ""),
                    "justification": result.get("justification", ""),
                    "passages": result.get("passages", []),
                }
                records.append(record)

    return records
