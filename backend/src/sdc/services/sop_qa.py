"""Cited SOP question answering (Sprint 2 exit: RAG assistant with citations)."""

from __future__ import annotations

from pydantic import BaseModel

from sdc.config import Settings
from sdc.domain.models import Citation
from sdc.llm.client import LLMClient, StubLLM
from sdc.observability.tracing import record_llm_call
from sdc.rag.retriever import Retriever

QA_SYSTEM = """Answer the analyst's question using ONLY the SOP excerpts provided.
Cite every claim as [doc_id §section]. If the excerpts do not answer the question, say so.
If excerpts contradict each other, point out the contradiction and prefer the newest version."""


class SopAnswer(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    grounded: bool


def answer_question(
    question: str, retriever: Retriever, llm: LLMClient, settings: Settings, k: int = 4
) -> SopAnswer:
    citations = retriever.retrieve(question, k=k)
    if not citations:
        return SopAnswer(
            question=question,
            citations=[],
            grounded=False,
            answer="I could not find this in the SOPs. Please ask a senior analyst.",
        )
    context = "\n\n".join(f"[{c.doc_id} §{c.section}] ({c.title})\n{c.snippet}" for c in citations)
    if isinstance(llm, StubLLM):
        top = citations[0]
        answer = f"{top.snippet.strip()} [{top.doc_id} §{top.section}]"
    else:
        resp = llm.converse(QA_SYSTEM, f"Excerpts:\n{context}\n\nQuestion: {question}")
        record_llm_call("sop_qa", resp, settings)
        answer = resp.text
    return SopAnswer(question=question, answer=answer, citations=citations, grounded=True)
