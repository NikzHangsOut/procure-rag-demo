"""CPU lexical BM25: standard positive-IDF formula; no model service or package required."""
from __future__ import annotations
import math
import re
from collections import Counter
from dataclasses import dataclass

from .chunking import Chunk
from .queries import retrieval_query

_TOKEN = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")
_STOP = set("a an and are as at be by can for from in is it may of on or shall that the this to was were will with".split())

def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text) if t.lower() not in _STOP]

@dataclass(frozen=True)
class ScoredChunk:
    chunk: Chunk
    score: float
    rank: int
    method: str = "bm25"

class BM25Retriever:
    """Rank positive-overlap chunks with BM25 using k1=1.5, b=0.75."""

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.corpus = [Counter(tokenize(c.text)) for c in chunks]
        self.lengths = [sum(c.values()) for c in self.corpus]
        self.avg = sum(self.lengths) / len(self.lengths) if self.lengths else 0.0
        self.df = Counter(word for counts in self.corpus for word in counts)

    def search(self, query: str, top_k: int = 10) -> list[ScoredChunk]:
        if top_k < 1:
            raise ValueError("top_k must be positive")
        if not self.avg:
            return []
        terms = sorted(set(tokenize(query)))
        scores = []
        for i, counts in enumerate(self.corpus):
            total = 0.0
            for term in terms:
                f = counts[term]
                if f:
                    df = self.df[term]
                    n = len(self.chunks)
                    idf = math.log1p((n - df + 0.5) / (df + 0.5))
                    norm = 1.5 * (0.25 + 0.75 * self.lengths[i] / self.avg)
                    total += idf * f * 2.5 / (f + norm)
            if total > 0.0:
                scores.append((total, i))
        scores.sort(key=lambda p: (-p[0], p[1]))
        return [
            ScoredChunk(self.chunks[i], score, rank)
            for rank, (score, i) in enumerate(scores[:top_k], 1)
        ]

def build_query(category: str) -> str:
    # Do not add generic words like "contract" to otherwise unmatched categories.
    return retrieval_query(category)
