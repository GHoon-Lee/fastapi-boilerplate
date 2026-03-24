from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """헬스체크 엔드포인트.

    로드밸런서나 오케스트레이터에서 사용합니다.
    """
    return {"status": "ok"}
