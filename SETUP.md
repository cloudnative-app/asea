# 설정 가이드

## 1. 환경 설정

### 1.1 가상 환경 생성 및 활성화

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 1.2 의존성 설치

```bash
pip install -r requirements.txt
```

### 1.3 환경 변수 설정

`.env` 파일을 생성하고 다음 내용을 추가하세요:

```env
# Azure OpenAI 설정 (필수)
AOAI_ENDPOINT=https://your-openai-endpoint.openai.azure.com/
AOAI_API_KEY=your_azure_openai_api_key_here
AOAI_DEPLOY_GPT4O_MINI=gpt-4o-mini
AOAI_DEPLOY_GPT4O=gpt-4o
AOAI_DEPLOY_EMBED_3_LARGE=text-embedding-3-large
AOAI_DEPLOY_EMBED_3_SMALL=text-embedding-3-small
AOAI_DEPLOY_EMBED_ADA=text-embedding-ada-002

# Vector Store 설정
VECTOR_STORE_PATH=./data/vector_store
KNOWLEDGE_BASE_PATH=./data/knowledge_base

# API 설정
API_HOST=0.0.0.0
API_PORT=8000

# Streamlit 설정
STREAMLIT_PORT=8501
```

### Azure OpenAI 환경 변수 설정 상세

Azure OpenAI 서비스를 사용하기 위해 다음 환경 변수를 설정해야 합니다:

```bash
# Linux/Mac
export AOAI_ENDPOINT=https://skcc-atl-dev-openai-01.openai.azure.com/
export AOAI_API_KEY=your_azure_openai_api_key_here
export AOAI_DEPLOY_GPT4O_MINI=gpt-4o-mini
export AOAI_DEPLOY_GPT4O=gpt-4o
export AOAI_DEPLOY_EMBED_3_LARGE=text-embedding-3-large
export AOAI_DEPLOY_EMBED_3_SMALL=text-embedding-3-small
export AOAI_DEPLOY_EMBED_ADA=text-embedding-ada-002

# Windows PowerShell
$env:AOAI_ENDPOINT="https://skcc-atl-dev-openai-01.openai.azure.com/"
$env:AOAI_API_KEY="your_azure_openai_api_key_here"
$env:AOAI_DEPLOY_GPT4O_MINI="gpt-4o-mini"
$env:AOAI_DEPLOY_GPT4O="gpt-4o"
$env:AOAI_DEPLOY_EMBED_3_LARGE="text-embedding-3-large"
$env:AOAI_DEPLOY_EMBED_3_SMALL="text-embedding-3-small"
$env:AOAI_DEPLOY_EMBED_ADA="text-embedding-ada-002"
```

**참고**: 환경 변수가 설정되면 자동으로 Azure OpenAI를 사용하며, 없으면 OpenAI API를 사용합니다.

## 2. 지식 베이스 구축

### 2.1 문서 준비

`data/knowledge_base/` 디렉토리에 다음 문서를 배치하세요:
- Azure Well-Architected Framework PDF
- Azure 보안 모범 사례 문서
- Azure SDK 공식 문서 (선택)

### 2.2 Vector Store 구축

```bash
python scripts/build_vector_store.py
```

## 3. 실행

### 3.1 Streamlit UI 실행

```bash
streamlit run src/ui/streamlit_app.py
```

브라우저에서 `http://localhost:8501` 접속

### 3.2 FastAPI 서버 실행 (선택)

```bash
cd src/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3.3 Docker로 실행

```bash
docker-compose up --build
```

## 4. 사용 방법

1. Streamlit UI 접속
2. 사이드바에서 분석할 프로젝트 경로 입력
3. "분석 시작" 버튼 클릭
4. 분석 결과 확인 및 제안된 코드 수정사항 적용

## 5. 예제 테스트

`examples/` 디렉토리에 예제 코드가 있습니다:

```bash
# 예제 코드가 포함된 프로젝트 경로로 분석
# Streamlit UI에서 examples 디렉토리 경로 입력
```

## 문제 해결

### Vector Store 로드 오류
- `data/vector_store/` 디렉토리가 비어있을 수 있습니다
- `scripts/build_vector_store.py` 실행하여 Vector Store 구축

### OpenAI API 오류
- `.env` 파일에 올바른 `OPENAI_API_KEY` 설정 확인
- API 키 유효성 확인

### 파일 읽기 오류
- 프로젝트 경로가 올바른지 확인
- Python 파일이 존재하는지 확인