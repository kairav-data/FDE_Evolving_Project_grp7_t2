"""Retrievers returning cited chunks.

* ``LocalRetriever``        - BM25 over local Markdown; zero infra, used in tests and the stub mode.
* ``BedrockKBRetriever``    - Bedrock Knowledge Base ``Retrieve`` API (Increment 2.3).
"""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path
from typing import Protocol

from sdc.domain.models import Citation
from sdc.rag.ingest import Chunk, load_corpus

_TOKEN = re.compile(r"[a-z0-9]+")
_STOP = {
    "the",
    "a",
    "an",
    "of",
    "to",
    "and",
    "or",
    "is",
    "in",
    "on",
    "for",
    "what",
    "how",
    "do",
    "we",
    "i",
    "be",
    "by",
    "with",
    "it",
    "are",
    "does",
    "when",
    "should",
}


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP]


class Retriever(Protocol):
    def retrieve(self, query: str, k: int = 4) -> list[Citation]: ...


class LocalRetriever:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1, self.b = k1, b
        self._docs = [tokenize(f"{c.title} {c.section} {c.text}") for c in chunks]
        self._tf = [Counter(d) for d in self._docs]
        self._avgdl = sum(map(len, self._docs)) / max(len(self._docs), 1)
        df: Counter[str] = Counter()
        for d in self._docs:
            df.update(set(d))
        n = len(self._docs)
        self._idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    @classmethod
    def from_dirs(cls, *dirs: Path) -> LocalRetriever:
        return cls(load_corpus(*dirs))

    def _score(self, q: list[str], i: int) -> float:
        tf, dl = self._tf[i], len(self._docs[i])
        s = 0.0
        for t in q:
            if t not in tf:
                continue
            f = tf[t]
            s += (
                self._idf[t]
                * f
                * (self.k1 + 1)
                / (f + self.k1 * (1 - self.b + self.b * dl / self._avgdl))
            )
        return s

    def retrieve(self, query: str, k: int = 4) -> list[Citation]:
        q = tokenize(query)
        scored = sorted(((self._score(q, i), i) for i in range(len(self.chunks))), reverse=True)
        out = []
        for score, i in scored[:k]:
            if score <= 0:
                break
            c = self.chunks[i]
            out.append(
                Citation(
                    doc_id=c.doc_id,
                    title=c.title,
                    section=c.section,
                    source=c.source,
                    snippet=c.text[:400],
                    score=round(score, 3),
                )
            )
        return out


class BedrockKBRetriever:  # pragma: no cover - needs AWS
    def __init__(self, kb_id: str, region: str) -> None:
        import boto3

        self.kb_id = kb_id
        self._client = boto3.client("bedrock-agent-runtime", region_name=region)

    def retrieve(self, query: str, k: int = 4) -> list[Citation]:
        resp = self._client.retrieve(
            knowledgeBaseId=self.kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": k}},
        )
        out = []
        for r in resp.get("retrievalResults", []):
            uri = r.get("location", {}).get("s3Location", {}).get("uri", "")
            meta = r.get("metadata", {})
            out.append(
                Citation(
                    doc_id=str(meta.get("doc_id", Path(uri).stem)),
                    title=str(meta.get("title", Path(uri).stem)),
                    section=str(meta.get("section", "")),
                    source=uri,
                    snippet=r["content"]["text"][:400],
                    score=float(r.get("score", 0.0)),
                )
            )
        return out
