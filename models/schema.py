from typing import List, TypedDict


class NormalizedRecord(TypedDict):
    answer_path: str
    doc_path: str
    chunk_index: int
    chunk_text: str
    score: float
    total_supported: int
    total_unsupported: int
    total_contradicted: int
    label: str
    claim: str
    justification: str
    passages: List[str]
