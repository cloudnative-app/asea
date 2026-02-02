"""설정 관리 모듈"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import field_validator
from dotenv import load_dotenv

# .env 파일 로드 (환경 변수가 이미 설정되어 있으면 우선 사용)
# export로 설정한 환경 변수는 시스템 환경 변수로 직접 읽을 수 있음
load_dotenv()


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # Azure OpenAI 설정
    # 환경 변수에서 읽기 (export로 설정한 값 또는 .env 파일 값)
    # Pydantic BaseSettings가 자동으로 환경 변수를 읽음
    aoai_endpoint: str = ""  # 기본값, 환경 변수에서 자동으로 읽힘
    aoai_api_key: str = ""
    aoai_api_version: str = "2024-02-15-preview"
    aoai_deploy_gpt4o_mini: str = "gpt-4o-mini"
    aoai_deploy_gpt4o: str = "gpt-4o"
    aoai_deploy_embed_3_large: str = "text-embedding-3-large"
    aoai_deploy_embed_3_small: str = "text-embedding-3-small"
    aoai_deploy_embed_ada: str = "text-embedding-ada-002"
    
    # OpenAI 설정 (호환성을 위해 유지, Azure OpenAI 우선 사용)
    openai_api_key: str = ""
    
    # Azure 설정 (선택적)
    azure_client_id: Optional[str] = None
    azure_client_secret: Optional[str] = None
    azure_tenant_id: Optional[str] = None
    
    # Vector Store 설정
    vector_store_path: Path = Path("./data/vector_store")
    knowledge_base_path: Path = Path("./data/knowledge_base")
    
    # API 설정
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Streamlit 설정
    streamlit_port: int = 8501
    
    # LLM 모델 설정 (Azure OpenAI 배포명 사용)
    llm_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-large"
    
    @field_validator("aoai_endpoint", mode="before")
    @classmethod
    def normalize_endpoint(cls, v):
        """엔드포인트 URL 끝 슬래시 제거"""
        if isinstance(v, str):
            return v.rstrip('/')
        return v or ""
    
    @property
    def use_azure_openai(self) -> bool:
        """Azure OpenAI 사용 여부 확인"""
        return bool(self.aoai_endpoint and self.aoai_api_key)
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 전역 설정 인스턴스
settings = Settings()

# 디렉토리 생성
settings.vector_store_path.mkdir(parents=True, exist_ok=True)
settings.knowledge_base_path.mkdir(parents=True, exist_ok=True)