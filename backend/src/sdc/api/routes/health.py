from fastapi import APIRouter, Depends

from sdc import __version__
from sdc.api.container import Container, get_container

router = APIRouter(tags=["health"])


@router.get("/health")
def health(c: Container = Depends(get_container)) -> dict:
    return {"status": "ok", "version": __version__, "llm_provider": c.settings.llm_provider}
