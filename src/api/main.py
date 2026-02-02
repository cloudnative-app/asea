"""FastAPI 백엔드 메인 애플리케이션"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uvicorn

from src.agents.orchestrator import OrchestratorAgent
from src.utils.config import settings

app = FastAPI(
    title="Azure Cloud Sentinel-Eye Agent API",
    description="Azure Python 코드 보안 분석 및 개선 제안 API",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Orchestrator 인스턴스
orchestrator = OrchestratorAgent()


class AnalysisRequest(BaseModel):
    """분석 요청 모델"""
    project_path: str
    options: Optional[Dict[str, Any]] = {}


class AnalysisResponse(BaseModel):
    """분석 응답 모델"""
    status: str
    message: Optional[str] = None
    report: Optional[Dict[str, Any]] = None


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "service": "Azure Cloud Sentinel-Eye Agent",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_code(request: AnalysisRequest):
    """코드 분석 실행"""
    try:
        project_path = request.project_path
        
        if not project_path:
            raise HTTPException(
                status_code=400,
                detail="프로젝트 경로가 제공되지 않았습니다."
            )
        
        # Orchestrator 실행
        report = orchestrator.execute(project_path)
        
        # 에러 확인
        errors = report.get("errors", [])
        if errors:
            return AnalysisResponse(
                status="error",
                message="; ".join(errors),
                report=report
            )
        
        return AnalysisResponse(
            status="success",
            message="분석이 완료되었습니다.",
            report=report
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"분석 중 오류 발생: {str(e)}"
        )


@app.get("/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    """분석 결과 조회 (향후 캐싱 구현 시)"""
    # 현재는 간단한 구현
    return {
        "analysis_id": analysis_id,
        "message": "캐싱 기능은 향후 구현 예정입니다."
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )