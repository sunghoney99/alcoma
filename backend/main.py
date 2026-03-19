"""알코마(ALCOMA) FastAPI 메인 서버"""

import sys
import os
import logging
import traceback

# 백엔드 디렉토리를 모듈 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from database import engine, Base
from routers import master, rules, engine as engine_router, history

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# DB 테이블 자동 생성
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ALCOMA - Alloso Code Master",
    description="ERP 기준정보 코드 자동 생성 시스템",
    version="1.0.0",
)

# CORS 설정 (프론트엔드 연동용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 500 에러 시 상세 메시지를 프론트엔드에 전달
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    error_detail = traceback.format_exc()
    logger.error(f"서버 에러: {exc}\n{error_detail}")
    return JSONResponse(
        status_code=500,
        content={"detail": f"서버 내부 오류: {str(exc)}"},
    )

# 라우터 등록
app.include_router(master.router)
app.include_router(rules.router)
app.include_router(engine_router.router)
app.include_router(history.router)


@app.get("/")
def root():
    return {"message": "ALCOMA API 서버가 실행 중입니다.", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
