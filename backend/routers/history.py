"""히스토리 로그 API (메인 랜딩 화면용)"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import HistoryLog
from schemas import HistoryLogResponse

router = APIRouter(prefix="/api/history", tags=["히스토리"])


@router.get("/", response_model=list[HistoryLogResponse])
def get_history(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """최근 변경 이력 조회 (최신순)"""
    return (
        db.query(HistoryLog)
        .order_by(HistoryLog.created_at.desc())
        .limit(limit)
        .all()
    )
