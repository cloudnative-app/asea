# Azure Cloud Sentinel-Eye Agent (ASEA) 아키텍처 및 워크플로우

## 1. 시스템 전체 구조도

```mermaid
graph TB
    subgraph "Client Layer"
        User[👤 사용자]
        Browser[🌐 웹 브라우저]
    end

    subgraph "Presentation Layer"
        StreamlitUI[📊 Streamlit UI<br/>- 분석 요청<br/>- 결과 시각화<br/>- 리포트 다운로드]
    end

    subgraph "API Layer"
        FastAPI[🚀 FastAPI<br/>RESTful API<br/>- /analyze<br/>- /health]
    end

    subgraph "Agent Orchestration Layer"
        Orchestrator[🎼 Orchestrator Agent<br/>LangGraph 기반<br/>워크플로우 제어]
    end

    subgraph "Multi-Agent System"
        Analyst[🔍 Azure Analyst<br/>코드 구조 분석]
        Auditor[🔐 Security Auditor<br/>보안 감사]
        Reviewer[✅ Reviewer<br/>코드 품질 검증<br/>A2A 협업]
    end

    subgraph "RAG System"
        KnowledgeBase[📚 Knowledge Base<br/>문서 관리]
        VectorStore[(🗄️ Vector Store<br/>FAISS)]
        Embedding[🔤 Embedding Model<br/>text-embedding-3-large]
    end

    subgraph "MCP Layer"
        FileReader[📁 MCP File Reader<br/>- 파일 스캔<br/>- 패턴 탐지<br/>- 코드 분석]
    end

    subgraph "Data Layer"
        ProjectFiles[📂 프로젝트 파일<br/>Python 코드]
        KnowledgeDocs[📄 보안 문서<br/>Azure WAF PDF]
    end

    subgraph "LLM Services"
        OpenAIGPT[🤖 Azure OpenAI<br/>GPT-4o<br/>- 코드 분석<br/>- 보안 평가<br/>- 코드 생성]
    end

    %% 사용자 흐름
    User --> Browser
    Browser --> StreamlitUI
    StreamlitUI --> FastAPI

    %% API 흐름
    FastAPI --> Orchestrator

    %% Orchestrator 흐름
    Orchestrator --> FileReader
    Orchestrator --> Analyst
    Orchestrator --> Auditor
    Orchestrator --> Reviewer

    %% Agent 간 협업
    Analyst --> Auditor
    Auditor --> Reviewer
    Reviewer --> Orchestrator

    %% RAG 시스템
    Auditor --> KnowledgeBase
    KnowledgeBase --> VectorStore
    VectorStore --> Embedding
    Embedding --> OpenAIGPT

    %% 데이터 소스
    FileReader --> ProjectFiles
    KnowledgeBase --> KnowledgeDocs

    %% LLM 사용
    Analyst --> OpenAIGPT
    Auditor --> OpenAIGPT
    Reviewer --> OpenAIGPT

    %% 결과 반환
    Orchestrator --> FastAPI
    FastAPI --> StreamlitUI
    StreamlitUI --> Browser

    style User fill:#e1f5ff
    style StreamlitUI fill:#ffeb3b
    style FastAPI fill:#4caf50
    style Orchestrator fill:#ff9800
    style Analyst fill:#2196f3
    style Auditor fill:#f44336
    style Reviewer fill:#9c27b0
    style VectorStore fill:#00bcd4
    style OpenAIGPT fill:#ff5722
```

## 2. Multi-Agent 구성도 및 워크플로우

```mermaid
graph LR
    subgraph "LangGraph State Machine"
        Start([시작])
        
        subgraph "Node 1: File Collection"
            FC[📁 파일 수집 노드<br/>MCP File Reader<br/>- Python 파일 탐색<br/>- 보안 패턴 탐지<br/>- 코드 구조 분석]
        end

        subgraph "Node 2: Analyst Agent"
            AA[🔍 Azure Analyst<br/>- 코드 구조 분석<br/>- Azure 서비스 식별<br/>- 아키텍처 평가]
        end

        subgraph "Node 3: Auditor Agent"
            SA[🔐 Security Auditor<br/>- RAG 검색<br/>- 보안 규정 대조<br/>- 취약점 탐지<br/>- 수정 코드 생성]
        end

        subgraph "Node 4: Reviewer Agent"
            RA[✅ Reviewer<br/>A2A 협업<br/>- 코드 품질 검증<br/>- 완성도 평가<br/>- 최종 승인/반려]
        end

        subgraph "Node 5: Report Generation"
            RG[📊 리포트 생성<br/>- 결과 통합<br/>- JSON 형식 변환<br/>- 최종 리포트]
        end

        End([종료])
    end

    subgraph "Shared State (AgentState)"
        State[📋 공유 상태<br/>- project_path<br/>- file_analyses<br/>- code_content<br/>- analyst_result<br/>- auditor_result<br/>- reviewer_result<br/>- final_report<br/>- errors]
    end

    subgraph "External Resources"
        RAG[(RAG System<br/>Knowledge Base)]
        LLM[🤖 Azure OpenAI GPT-4o]
    end

    %% 워크플로우
    Start --> FC
    FC --> State
    State --> AA
    AA --> State
    State --> SA
    SA --> RAG
    RAG --> SA
    SA --> LLM
    LLM --> SA
    SA --> State
    State --> RA
    RA --> State
    RA --> LLM
    LLM --> RA
    State --> RG
    RG --> End

    %% 피드백 루프 (A2A 협업)
    RA -.반려 시.-> SA
    SA -.개선.-> RA

    style Start fill:#4caf50
    style End fill:#f44336
    style FC fill:#2196f3
    style AA fill:#00bcd4
    style SA fill:#ff9800
    style RA fill:#9c27b0
    style RG fill:#ffeb3b
    style State fill:#e0e0e0
    style RAG fill:#00acc1
    style LLM fill:#ff5722
```

## 3. Agent 역할 및 책임

### Orchestrator Agent
**역할**: 전체 워크플로우 제어 및 작업 분배  
**기능**: LangGraph State Machine 관리, Agent 간 실행 순서 제어, 상태 전달 및 관리

### Azure Analyst Agent
**역할**: Azure Python 코드의 구조 및 아키텍처 분석  
**기능**: 코드 구조 분석, Azure 서비스 식별, Azure Well-Architected Framework 관점 평가  
**프롬프트**: AZ-500 페르소나, Chain of Thought (CoT)

### Security Auditor Agent
**역할**: RAG 기반 보안 규정 위반 탐지 및 수정 코드 생성  
**기능**: RAG 검색, 위험도별 분류, Before/After 코드 생성  
**프롬프트**: Few-shot 예시, RAG 컨텍스트 활용

### Reviewer Agent (A2A 협업)
**역할**: 생성된 코드 및 리포트 검증  
**기능**: 코드 품질 평가, 실행 가능성 검증, 최종 승인/반려  
**A2A 협업**: 반려 시 Auditor에게 피드백 → 재분석 → 재검토 (피드백 루프)

## 4. 워크플로우 실행 순서

1. **File Collection**: MCP File Reader가 프로젝트 경로 스캔, Python 파일 탐색, 보안 패턴 자동 탐지
2. **Analyst**: 코드 구조 분석, Azure 서비스 식별, 아키텍처 평가
3. **Auditor**: RAG 시스템에서 보안 가이드라인 검색, 자동 탐지 패턴과 LLM 분석 결합, 위험도별 분류, 수정 코드 생성
4. **Reviewer**: Analyst 및 Auditor 결과 종합 검토, 품질 평가, 승인/반려 결정 (반려 시 Auditor 재분석)
5. **Report Generation**: 모든 결과 통합, JSON 형식 구조화, 최종 리포트 생성

## 5. 기술 스택

- **LLM**: Azure OpenAI GPT-4o 또는 OpenAI GPT-4
- **Agent Framework**: LangGraph 0.0.20
- **Vector DB**: FAISS-CPU 1.7.4
- **Backend**: FastAPI 0.104.1
- **Frontend**: Streamlit 1.28.1
- **Embedding**: text-embedding-3-large
- **RAG**: LangChain 기반 하이브리드 검색
