from typing import List, Optional

from models.schema import NormalizedRecord


def search_records(
    records: List[NormalizedRecord], query: str
) -> List[NormalizedRecord]:
    if not query or not query.strip():
        return records

    query = query.lower().strip()
    results: List[NormalizedRecord] = []

    for rec in records:
        if query_in_record(rec, query):
            results.append(rec)

    return results


def query_in_record(rec: NormalizedRecord, query: str) -> bool:
    if query in rec.get("claim", "").lower():
        return True
    if query in rec.get("justification", "").lower():
        return True
    if query in rec.get("chunk_text", "").lower():
        return True
    for p in rec.get("passages", []):
        if query in p.lower():
            return True
    return False


def filter_by_label(
    records: List[NormalizedRecord], label: str
) -> List[NormalizedRecord]:
    if not label or label == "Todos":
        return records
    return [r for r in records if r.get("label", "") == label]


def filter_by_doc(
    records: List[NormalizedRecord], doc_path: Optional[str]
) -> List[NormalizedRecord]:
    if not doc_path:
        return records
    return [r for r in records if r.get("doc_path", "") == doc_path]


def filter_by_chunk(
    records: List[NormalizedRecord], chunk_index: Optional[int]
) -> List[NormalizedRecord]:
    if chunk_index is None or chunk_index < 0:
        return records
    return [r for r in records if r.get("chunk_index", -1) == chunk_index]


def apply_all_filters(
    records: List[NormalizedRecord],
    search_query: str = "",
    label_filter: str = "Todos",
    doc_filter: Optional[str] = None,
    chunk_filter: Optional[int] = None,
) -> List[NormalizedRecord]:
    filtered = search_records(records, search_query)
    filtered = filter_by_label(filtered, label_filter)
    filtered = filter_by_doc(filtered, doc_filter)
    filtered = filter_by_chunk(filtered, chunk_filter)
    return filtered
