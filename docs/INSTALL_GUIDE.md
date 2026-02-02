# 설치 가이드

## 가상환경에서 의존성 설치

### 1. 가상환경 생성 및 활성화

```bash
# 가상환경 생성
python -m venv venv

# Linux/Mac에서 활성화
source venv/bin/activate

# Windows에서 활성화
venv\Scripts\activate
```

### 2. 필수 패키지 설치

프로젝트 루트 디렉토리에서 다음 명령 실행:

```bash
pip install -r requirements.txt
```

또는 개별 패키지 설치:

```bash
# Core dependencies
pip install python-dotenv==1.0.0
pip install pydantic==2.5.0
pip install pydantic-settings==2.1.0

# LangChain & LangGraph
pip install langchain
pip install langchain-openai
pip install langchain-community
pip install langgraph
pip install langchain-core
pip install langchain-text-splitters

# Vector Store & RAG
pip install faiss-cpu
pip install langchain-community[faiss]

# PDF Processing
pip install pypdf
pip install pdfplumber

# FastAPI
pip install fastapi
pip install uvicorn
pip install python-multipart

# Streamlit
pip install streamlit
pip install streamlit-option-menu

# Azure SDK
pip install azure-identity
pip install azure-keyvault-secrets
pip install azure-storage-blob

# Utilities
pip install typing-extensions
pip install json5
pip install requests
```

### 3. 설치 확인

```bash
python -c "import pypdf; import langgraph; import streamlit; print('All packages installed successfully!')"
```

## 문제 해결

### ModuleNotFoundError: No module named 'pypdf'

**해결 방법**:
```bash
pip install pypdf
```

### ModuleNotFoundError: No module named 'langgraph'

**해결 방법**:
```bash
pip install langgraph
```

### ModuleNotFoundError: No module named 'src'

**해결 방법**:
- 이미 코드에 자동 경로 추가 기능이 포함되어 있습니다
- 프로젝트 루트에서 실행해야 합니다
- PYTHONPATH 설정 (선택사항):
  ```bash
  export PYTHONPATH="${PYTHONPATH}:/path/to/project"
  ```

### 설치 권한 오류

가상환경이 활성화되지 않았을 수 있습니다. 가상환경을 활성화한 후 다시 시도:

```bash
# 가상환경 확인
which python  # Linux/Mac
where python  # Windows

# 가상환경 활성화
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

## 의존성 버전 충돌

버전 충돌이 발생하는 경우:

```bash
# requirements.txt의 특정 버전 무시하고 최신 버전 설치
pip install --upgrade pypdf langgraph langchain
```

또는 `requirements.txt`를 수정하여 버전 범위를 지정:

```txt
pypdf>=3.0.0
langgraph>=0.0.20
```
