"""Vector Store 구현 모듈"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import os
from typing import List, Optional
import faiss
import numpy as np
from langchain_openai import OpenAIEmbeddings, AzureOpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from src.utils.config import settings


class VectorStore:
    """FAISS 기반 Vector Store 클래스"""
    
    def __init__(self):
        """Vector Store 초기화"""
        # Azure OpenAI 또는 OpenAI 사용
        if settings.use_azure_openai:
            self.embeddings = AzureOpenAIEmbeddings(
                azure_endpoint=settings.aoai_endpoint,
                azure_deployment=settings.embedding_model,
                api_key=settings.aoai_api_key,
                api_version=settings.aoai_api_version
            )
        else:
            self.embeddings = OpenAIEmbeddings(
                model=settings.embedding_model,
                openai_api_key=settings.openai_api_key or settings.aoai_api_key
            )
        self.vector_store: Optional[FAISS] = None
        self.store_path = settings.vector_store_path
        
    def _load_existing_store(self) -> bool:
        """기존 Vector Store 로드"""
        index_path = self.store_path / "index.faiss"
        pkl_path = self.store_path / "index.pkl"
        
        if index_path.exists() and pkl_path.exists():
            try:
                self.vector_store = FAISS.load_local(
                    str(self.store_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                return True
            except Exception as e:
                print(f"Vector Store 로드 실패: {e}")
                return False
        return False
    
    def create_from_documents(self, documents: List[Document]) -> None:
        """문서로부터 Vector Store 생성"""
        if not documents:
            raise ValueError("문서 리스트가 비어있습니다.")
        
        print(f"Vector Store 생성 중... (문서 수: {len(documents)})")
        self.vector_store = FAISS.from_documents(
            documents=documents,
            embedding=self.embeddings
        )
        self.save()
        print("Vector Store 생성 완료")
    
    def save(self) -> None:
        """Vector Store를 디스크에 저장"""
        if self.vector_store is None:
            raise ValueError("저장할 Vector Store가 없습니다.")
        
        self.store_path.mkdir(parents=True, exist_ok=True)
        self.vector_store.save_local(str(self.store_path))
        print(f"Vector Store 저장 완료: {self.store_path}")
    
    def load(self) -> None:
        """Vector Store 로드"""
        if not self._load_existing_store():
            print("기존 Vector Store가 없습니다. 새로 생성해야 합니다.")
            self.vector_store = None
    
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        score_threshold: Optional[float] = None
    ) -> List[Document]:
        """유사도 기반 검색"""
        if self.vector_store is None:
            self.load()
        
        if self.vector_store is None:
            return []
        
        # 하이브리드 검색: 유사도 검색 + 필터링
        docs_with_scores = self.vector_store.similarity_search_with_score(
            query=query,
            k=k
        )
        
        # Score threshold 적용
        if score_threshold is not None:
            docs_with_scores = [
                (doc, score) for doc, score in docs_with_scores
                if score >= score_threshold
            ]
        
        return [doc for doc, _ in docs_with_scores]
    
    def add_documents(self, documents: List[Document]) -> None:
        """문서 추가"""
        if self.vector_store is None:
            self.create_from_documents(documents)
        else:
            self.vector_store.add_documents(documents)
            self.save()
    
    def is_initialized(self) -> bool:
        """Vector Store 초기화 여부 확인"""
        return self.vector_store is not None