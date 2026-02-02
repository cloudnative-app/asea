"""프로젝트 경로 설정 유틸리티"""
import sys
from pathlib import Path


def setup_project_path():
    """프로젝트 루트를 Python 경로에 추가"""
    # 현재 파일의 위치에서 프로젝트 루트 찾기
    # src/utils/path_setup.py -> 프로젝트 루트는 2단계 위
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent.parent
    
    # 프로젝트 루트가 이미 경로에 없으면 추가
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    return project_root
