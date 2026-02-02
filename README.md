# Azure Cloud Sentinel-Eye Agent (ASEA)

Azure 클라우드 환경에서 Python SDK 코드의 보안 취약점을 자동 탐지하고 개선 사항을 제안하는 AI 에이전트 시스템입니다.

## 🎯 프로젝트 개요

ASEA는 LangGraph 기반 Multi-Agent 시스템을 활용하여 Azure 리소스 설정 오류 및 비보안적인 Python SDK 코딩 관행을 자동으로 탐지하고 수정안을 제공합니다.

### 주요 기능

- **자동 보안 취약점 탐지**: Azure Python 코드에서 보안 위반 사항 자동 탐지
- **RAG 기반 가이드라인 제공**: Azure Well-Architected Framework 기반 검증된 가이드 제공
- **Multi-Agent 협업**: Analyst, Auditor, Reviewer 에이전트 간 A2A 협업
- **코드 수정 제안**: 취약점 발견 시 즉시 개선된 코드 생성
- **MCP 기반 파일 분석**: 로컬 파일 시스템의 다수 파일 자동 분석

## 🏗️ 아키텍처

```
User → Streamlit UI → FastAPI → LangGraph [Orchestrator, Analyst, Auditor, Reviewer] → RAG/Vector DB
```

### 상세 문서

- **[아키텍처 및 워크플로우](docs/ARCHITECTURE.md)**: 시스템 구조도, Multi-Agent 구성도, Agent 역할 및 워크플로우
- **[실행 결과](docs/DEMO_RESULTS.md)**: 서비스 실행 결과 텍스트 및 예시 리포트

## 📦 설치

### 1. 저장소 클론

```bash
git clone <repository-url>
cd ai-bootcamp
```

### 2. 가상 환경 생성 및 활성화

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정

```bash
cp .env.example .env
# .env 파일을 편집하여 Azure OpenAI API 키 등 설정
```

자세한 설정 방법은 [Azure OpenAI 설정 가이드](docs/AZURE_OPENAI_SETUP.md)를 참고하세요.

### 5. 지식 베이스 준비

`data/knowledge_base/` 디렉토리에 Azure Well-Architected Framework PDF 문서를 배치하세요.

## 🚀 실행

### Streamlit UI 실행

```bash
streamlit run src/ui/streamlit_app.py
```

### FastAPI 서버 실행

```bash
cd src/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Docker로 실행

```bash
docker-compose up --build
```

## 📁 프로젝트 구조

```
ai-bootcamp/
├── src/                          # 소스 코드
│   ├── agents/                   # Multi-Agent 시스템
│   │   ├── orchestrator.py       # Orchestrator Agent
│   │   ├── azure_analyst.py      # Azure Analyst Agent
│   │   ├── security_auditor.py   # Security Auditor Agent
│   │   ├── reviewer.py           # Reviewer Agent (A2A)
│   │   └── base_agent.py         # 기본 Agent 클래스
│   ├── rag/                      # RAG 시스템
│   │   ├── vector_store.py       # FAISS Vector Store
│   │   └── knowledge_base.py     # Knowledge Base 관리
│   ├── mcp/                      # MCP 파일 리더
│   │   └── file_reader.py        # 로컬 파일 시스템 리더
│   ├── api/                      # FastAPI 백엔드
│   │   └── main.py               # RESTful API
│   ├── ui/                       # Streamlit UI
│   │   └── streamlit_app.py      # 웹 인터페이스
│   └── utils/                    # 유틸리티
│       └── config.py             # 설정 관리
├── data/                         # 데이터 디렉토리
│   ├── knowledge_base/           # 지식 베이스 문서
│   └── vector_store/             # Vector Store 파일
├── examples/                     # 예제 코드
│   └── example_azure_code.py
├── scripts/                      # 스크립트
│   └── build_vector_store.py
├── docs/                         # 문서
│   ├── ARCHITECTURE.md           # 아키텍처 및 워크플로우
│   └── DEMO_RESULTS.md           # 실행 결과
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── README.md                     # 이 파일
└── SETUP.md                      # 설정 가이드
```

## 🔧 기술 스택

- **LLM**: Azure OpenAI (GPT-4o) 또는 OpenAI GPT-4
- **Agent Framework**: LangGraph
- **Vector DB**: FAISS
- **Backend**: FastAPI
- **Frontend**: Streamlit
- **Embedding**: text-embedding-3-large (Azure OpenAI 또는 OpenAI)

## 📝 사용 예시

1. Streamlit UI에서 프로젝트 경로 입력
2. 에이전트가 코드 분석 수행
3. 취약점 리스트 및 수정 제안 확인
4. 권장 코드 적용

## 🎬 실행 결과

실제 실행 결과는 다음 문서를 참고하세요:

- **[실행 결과 및 데모](docs/DEMO_RESULTS.md)**: 서비스 실행 결과 텍스트 및 예시 리포트

### 실행 결과 요약

```
✅ 분석 파일 수: 1개
✅ 취약점 탐지: 3개 (Critical 1개, High 2개)
✅ 수정 코드 생성: Managed Identity 기반 개선 코드 제공
✅ RAG 가이드라인: Azure Well-Architected Framework 참조
✅ 코드 품질 점수: 85/100
✅ 보안 커버리지: 90/100
✅ 분석 소요 시간: 12.5초
```

## 🤝 기여

프로젝트 개선을 위한 기여를 환영합니다!

## 📄 라이선스

MIT License