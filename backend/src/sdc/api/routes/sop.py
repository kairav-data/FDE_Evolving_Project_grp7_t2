from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from sdc.api.container import Container, get_container
from sdc.services.sop_qa import SopAnswer, answer_question

router = APIRouter(prefix="/sop", tags=["sop"])


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


@router.post("/ask", response_model=SopAnswer)
def ask(q: Question, c: Container = Depends(get_container)) -> SopAnswer:
    return answer_question(q.question, c.retriever, c.llm, c.settings)
