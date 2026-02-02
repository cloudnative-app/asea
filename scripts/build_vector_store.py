"""Vector Store 구축 스크립트"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.rag.knowledge_base import KnowledgeBase


def main():
    """Vector Store 구축 메인 함수"""
    print("=" * 50)
    print("Azure Cloud Sentinel-Eye Agent - Vector Store 구축")
    print("=" * 50)
    
    kb = KnowledgeBase()
    
    print("\n지식 베이스 디렉토리에서 문서를 로드합니다...")
    kb.build_vector_store()
    
    print("\n✅ Vector Store 구축이 완료되었습니다!")
    print(f"저장 위치: {kb.vector_store.store_path}")


if __name__ == "__main__":
    main()