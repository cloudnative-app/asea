"""Azure Analyst Agent 구현"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate

from src.agents.base_agent import BaseAgent


class AzureAnalystAgent(BaseAgent):
    """Azure 코드 및 아키텍처 분석 Agent"""
    
    def __init__(self):
        super().__init__(
            agent_name="AzureAnalyst",
            role="Azure Certified Architect"
        )
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """프롬프트 템플릿 생성"""
        system_prompt = """당신은 Azure Certified Security Engineer (AZ-500) 자격을 보유한 시니어 클라우드 아키텍트입니다.
당신의 역할은 제공된 Azure Python 코드를 분석하여 다음을 수행하는 것입니다:

1. **코드 구조 분석**: Azure SDK 사용 패턴, 리소스 구성 방식 분석
2. **아키텍처 평가**: Azure Well-Architected Framework 관점에서 평가
3. **잠재적 문제점 식별**: 보안, 성능, 비용, 운영 측면의 이슈 도출

분석 결과는 다음과 같은 구조로 제공하세요:
- 코드 구조 요약
- 사용된 Azure 서비스 목록
- 아키텍처 특성 분석
- 잠재적 문제점 목록

Chain of Thought 방식으로 단계별 분석 근거를 명시하세요."""

        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}")
        ])
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """코드 분석 실행"""
        project_path = context.get("project_path", "")
        file_analyses = context.get("file_analyses", [])
        
        if not file_analyses:
            return {
                "status": "error",
                "message": "분석할 파일이 없습니다.",
                "analysis": None
            }
        
        # 모든 파일 내용 통합
        all_code = "\n\n".join([
            f"=== 파일: {fa['path']} ===\n{fa.get('content', '')}"
            for fa in file_analyses
        ])
        
        # Azure 서비스 및 리소스 추출
        azure_services = set()
        for fa in file_analyses:
            azure_services.update(fa.get("azure_imports", []))
        
        # 프롬프트 구성
        analysis_prompt = f"""다음 Azure Python 코드를 분석하세요:

**분석 대상 코드:**
{all_code}

**발견된 Azure 서비스/모듈:**
{', '.join(azure_services) if azure_services else '없음'}

다음 형식으로 분석 결과를 제공하세요:

## 코드 구조 분석
[코드의 전반적인 구조와 패턴 설명]

## 사용된 Azure 서비스
[각 서비스별 사용 방식 분석]

## 아키텍처 특성
[보안, 신뢰성, 성능, 비용, 운영 측면 평가]

## 잠재적 문제점
[발견된 문제점 및 개선 필요 사항]
"""

        try:
            response = self._invoke_llm([{"input": analysis_prompt}])
            
            return {
                "status": "success",
                "agent": self.agent_name,
                "analysis": response,
                "azure_services": list(azure_services),
                "files_analyzed": len(file_analyses)
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": self.agent_name,
                "message": f"분석 중 오류 발생: {str(e)}",
                "analysis": None
            }