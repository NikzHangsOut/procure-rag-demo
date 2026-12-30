"""Chunk, rank and return evidence candidates with exact character offsets.

Offset validation is mechanical, not legal or semantic verification.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass

from .categories import CATEGORY_BY_NAME, CATEGORY_NAMES
from .chunking import chunk_contract
from .retrievers import BM25Retriever, build_query

@dataclass(frozen=True)
class Finding:
    category: str
    span_text: str
    start: int
    end: int
    retrieval_score: float
    chunk_id: int
    source_match: bool
    status: str = "candidate"

@dataclass(frozen=True)
class PipelineResult:
    findings: list[Finding]
    categories_without_candidates: list[str]
    chunk_count: int

class ProcureRAGPipeline:
    def __init__(self, chunk_strategy: str = "sentence", top_k: int = 1):
        if chunk_strategy not in ("sentence", "fixed"):
            raise ValueError("Unsupported chunking strategy")
        if not 1 <= top_k <= 5:
            raise ValueError("top_k must be between 1 and 5")
        self.chunk_strategy = chunk_strategy
        self.top_k = top_k

    def analyze_contract(
        self, text: str, categories: list[str] | None = None
    ) -> PipelineResult:
        if len(text) > 50000:
            raise ValueError("Showcase input limited to 50,000 characters")
        chosen = CATEGORY_NAMES if categories is None else list(dict.fromkeys(categories))
        unknown = set(chosen) - CATEGORY_BY_NAME.keys()
        if unknown:
            raise ValueError("Unknown category")
        chunks = chunk_contract(text, self.chunk_strategy)
        retriever = BM25Retriever(chunks)
        findings, missing = [], []
        for cat in chosen:
            hits = retriever.search(build_query(cat), self.top_k)
            if not hits:
                missing.append(cat)
                continue
            for hit in hits:
                c = hit.chunk
                # Preserve exact characters and trim only by updating both offsets.
                leading = len(c.text) - len(c.text.lstrip())
                start = c.start + leading
                snippet = c.text.strip()[:400]
                end = start + len(snippet)
                if not snippet or text[start:end] != snippet:
                    raise RuntimeError("Source offset invariant violated")
                findings.append(Finding(
                    category=cat, span_text=snippet, start=start, end=end,
                    retrieval_score=hit.score, chunk_id=c.chunk_id, source_match=True
                ))
        return PipelineResult(findings, missing, len(chunks))

    def findings_as_dicts(self, result: PipelineResult) -> list[dict]:
        return [asdict(f) for f in result.findings]
