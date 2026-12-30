"""Offset-preserving slices of synthetic contract text."""
from __future__ import annotations
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Chunk:
    text: str
    start: int
    end: int
    chunk_id: int

def fixed_size_chunks(text: str, size: int = 512, stride: int = 256) -> list[Chunk]:
    if size < 1 or stride < 1 or stride > size:
        raise ValueError("Require 0 < stride <= size")
    chunks = []
    for start in range(0, len(text), stride):
        end = min(start + size, len(text))
        chunks.append(Chunk(text[start:end], start, end, len(chunks)))
        if end == len(text):
            break
    return chunks

def sentence_aware_chunks(
    text: str, target_size: int = 512, max_size: int = 768
) -> list[Chunk]:
    """Prefer paragraph and sentence boundaries; never normalize whitespace."""
    if not (0 < target_size <= max_size):
        raise ValueError("Require 0 < target_size <= max_size")
    if not text:
        return []
    boundaries = [0]
    boundaries.extend(m.end() for m in re.finditer(r"\n[ \t]*\n+", text))
    boundaries.append(len(text))
    chunks = []
    for start, end in zip(boundaries, boundaries[1:]):
        pos = start
        while pos < end:
            limit = min(pos + max_size, end)
            if end <= pos + max_size:
                stop = end
            else:
                candidates = [
                    m.end() + pos
                    for m in re.finditer(r"(?<=[.!?;])\s+", text[pos:limit])
                ]
                preferred = [p for p in candidates if p >= pos + target_size]
                stop = preferred[0] if preferred else (candidates[-1] if candidates else limit)
            if text[pos:stop].strip():
                chunks.append(Chunk(text[pos:stop], pos, stop, len(chunks)))
            pos = stop
    return chunks

def chunk_contract(text: str, strategy: str = "sentence") -> list[Chunk]:
    if strategy == "fixed":
        return fixed_size_chunks(text)
    if strategy == "sentence":
        return sentence_aware_chunks(text)
    raise ValueError(f"Unknown chunking strategy: {strategy}")
