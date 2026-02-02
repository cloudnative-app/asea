"""지식 베이스 관리 모듈"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Optional
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader
import pypdf

from src.rag.vector_store import VectorStore
from src.utils.config import settings


class KnowledgeBase:
    """지식 베이스 관리 클래스"""
    
    def __init__(self):
        """지식 베이스 초기화"""
        self.vector_store = VectorStore()
        self.knowledge_base_path = settings.knowledge_base_path
    
    def load_documents_from_directory(self) -> List[Document]:
        """디렉토리에서 문서 로드"""
        documents = []
        
        if not self.knowledge_base_path.exists():
            print(f"지식 베이스 경로가 존재하지 않습니다: {self.knowledge_base_path}")
            return documents
        
        # PDF 파일 로드
        pdf_files = list(self.knowledge_base_path.glob("*.pdf"))
        for pdf_file in pdf_files:
            try:
                print(f"PDF 로드 중: {pdf_file.name}")
                loader = PyPDFLoader(str(pdf_file))
                docs = loader.load()
                # 메타데이터에 파일명 추가
                for doc in docs:
                    doc.metadata["source"] = pdf_file.name
                    doc.metadata["file_type"] = "pdf"
                documents.extend(docs)
            except Exception as e:
                print(f"PDF 로드 실패 ({pdf_file.name}): {e}")
        
        # 텍스트 파일 로드
        text_files = list(self.knowledge_base_path.glob("*.txt"))
        for text_file in text_files:
            try:
                print(f"텍스트 파일 로드 중: {text_file.name}")
                loader = TextLoader(str(text_file), encoding="utf-8")
                docs = loader.load()
                for doc in docs:
                    doc.metadata["source"] = text_file.name
                    doc.metadata["file_type"] = "text"
                documents.extend(docs)
            except Exception as e:
                print(f"텍스트 파일 로드 실패 ({text_file.name}): {e}")
        
        print(f"총 {len(documents)}개 문서 로드 완료")
        return documents
    
    def build_vector_store(self) -> None:
        """Vector Store 구축"""
        documents = self.load_documents_from_directory()
        
        if not documents:
            print("로드된 문서가 없습니다. 지식 베이스 디렉토리에 PDF 또는 텍스트 파일을 배치하세요.")
            return
        
        # 문서 청킹 (긴 문서 분할)
        chunked_documents = self._chunk_documents(documents)
        
        # Vector Store 생성
        self.vector_store.create_from_documents(chunked_documents)
    
    def _chunk_documents(
        self,
        documents: List[Document],
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> List[Document]:
        """문서를 청크로 분할"""
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
        
        chunked_docs = []
        for doc in documents:
            chunks = text_splitter.split_documents([doc])
            chunked_docs.extend(chunks)
        
        return chunked_docs
    
    def search(self, query: str, k: int = 5) -> List[Document]:
        """지식 베이스에서 검색"""
        if not self.vector_store.is_initialized():
            print("Vector Store가 초기화되지 않았습니다. 먼저 빌드하세요.")
            self.build_vector_store()
        
        return self.vector_store.similarity_search(query, k=k)
    
    def get_relevant_context(self, query: str, max_chunks: int = 3) -> str:
        """검색된 문서에서 관련 컨텍스트 추출"""
        documents = self.search(query, k=max_chunks)
        
        if not documents:
            return "관련 문서를 찾을 수 없습니다."
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get("source", "Unknown")
            content = doc.page_content.strip()
            context_parts.append(f"[{i}] 출처: {source}\n{content}\n")
        
        return "\n---\n".join(context_parts)