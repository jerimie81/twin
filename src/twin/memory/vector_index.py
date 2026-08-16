"""Local lightweight BM25/keyword indexing for privacy-preserving semantic retrieval."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Optional

from twin.memory.types import MemoryRecord


class LocalMemoryIndex:
    """In-memory BM25 index over memory records with strict zero-cloud exposure."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._records: dict[str, MemoryRecord] = {}
        self._doc_tokens: dict[str, list[str]] = {}
        self._doc_lengths: dict[str, int] = {}
        self._avg_doc_length: float = 0.0
        self._df: Counter[str] = Counter()

    def _tokenize(self, text: str) -> list[str]:
        return [w.lower() for w in re.findall(r"\w+", text) if len(w) > 1]

    def index_record(self, record: MemoryRecord) -> None:
        """Index a single MemoryRecord."""
        full_text = f"{record.subject} {record.value} {record.context}"
        tokens = self._tokenize(full_text)
        self._records[record.id] = record
        self._doc_tokens[record.id] = tokens
        self._doc_lengths[record.id] = len(tokens)

        # Update document frequencies
        unique_tokens = set(tokens)
        for t in unique_tokens:
            self._df[t] += 1

        self._avg_doc_length = sum(self._doc_lengths.values()) / max(1, len(self._doc_lengths))

    def index_all(self, records: list[MemoryRecord]) -> None:
        """Index a collection of records."""
        self._records.clear()
        self._doc_tokens.clear()
        self._doc_lengths.clear()
        self._df.clear()
        for r in records:
            if not r.deletion_tombstone:
                self.index_record(r)

    def search(self, query: str, top_k: int = 5) -> list[tuple[MemoryRecord, float]]:
        """Rank records against query terms using standard BM25 weighting."""
        query_tokens = self._tokenize(query)
        if not query_tokens or not self._records:
            return []

        n_docs = len(self._records)
        scores: dict[str, float] = Counter()

        for term in query_tokens:
            df = self._df.get(term, 0)
            if df == 0:
                continue

            # Standard Robertson-Spärck Jones IDF
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))

            for doc_id, doc_tokens in self._doc_tokens.items():
                tf = doc_tokens.count(term)
                if tf == 0:
                    continue
                doc_len = self._doc_lengths[doc_id]
                denom = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / self._avg_doc_length))
                term_score = idf * (tf * (self.k1 + 1.0)) / denom
                scores[doc_id] += term_score

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        return [(self._records[doc_id], round(score, 4)) for doc_id, score in ranked if score > 0.0]
