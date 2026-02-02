"""Reviewer Agent 구현 - A2A 협업용"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate

from src.agents.base_agent import BaseAgent


class ReviewerAgent(BaseAgent):
    """생성된 코드 및 리포트 검증 Agent (A2A 협업)"""
    
    def __init__(self):
        super().__init__(
            agent_name="Reviewer",
            role="Code Quality Reviewer"
        )
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """프롬프트 템플릿 생성"""
        system_prompt = """당신은 시니어 코드 리뷰어입니다. 다른 에이전트들이 생성한 코드 수정안과 분석 리포트를 검토합니다.

당신의 역할:
1. **코드 품질 검증**: 제안된 수정 코드가 실제로 보안 문제를 해결하는지 확인
2. **완성도 평가**: 분석 리포트가 충분히 상세하고 실행 가능한지 평가
3. **개선 제안**: 누락된 부분이나 추가 개선 사항 제안
4. **최종 승인/반려**: 결과물의 품질을 평가하여 승인 또는 추가 작업 요청

검토 시 고려 사항:
- 제안된 코드가 실제로 작동하는가?
- 보안 문제가 완전히 해결되었는가?
- Azure 모범 사례를 준수하는가?
- 문서화가 충분한가?"""

        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}")
        ])
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """리뷰 실행"""
        analyst_result = context.get("analyst_result", {})
        auditor_result = context.get("auditor_result", {})
        original_code = context.get("code_content", "")
        
        if not auditor_result:
            return {
                "status": "error",
                "message": "검토할 감사 결과가 없습니다.",
                "review": None
            }
        
        # 리뷰 프롬프트 구성
        review_prompt = f"""다음 코드 분석 및 보안 감사 결과를 검토하세요:

**원본 코드:**
{original_code[:2000] if original_code else "제공되지 않음"}

**Azure Analyst 결과:**
{analyst_result.get('analysis', '없음')[:1500] if analyst_result else '없음'}

**Security Auditor 결과:**
{auditor_result.get('audit_report', '없음')[:2000] if auditor_result else '없음'}

다음 관점에서 검토하세요:

## 검토 항목

### 1. 코드 수정안의 타당성
- 제안된 수정 사항이 실제로 보안 문제를 해결하는가?
- 코드가 실제로 동작할 수 있는가?

### 2. 분석 리포트의 완성도
- 발견 사항이 충분히 상세한가?
- 실행 가능한 수정 가이드가 제공되었는가?

### 3. 추가 개선 사항
- 누락된 보안 고려 사항이 있는가?
- 더 나은 대안이 있는가?

### 4. 최종 평가
- 승인 / 추가 작업 필요 / 반려
- 승인 시: 최종 권장 사항 요약
- 추가 작업 시: 구체적으로 무엇이 필요한지 명시

검토 결과를 JSON 형식으로 제공하세요:
{{
    "status": "approved" | "needs_revision" | "rejected",
    "summary": "검토 요약",
    "code_quality_score": 0-100,
    "security_coverage_score": 0-100,
    "recommendations": ["추가 권장 사항 리스트"],
    "final_verdict": "최종 판단 및 근거"
}}
"""

        try:
            response = self._invoke_llm([{"input": review_prompt}])
            
            return {
                "status": "success",
                "agent": self.agent_name,
                "review": response,
                "approved": "approved" in response.lower()
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": self.agent_name,
                "message": f"리뷰 중 오류 발생: {str(e)}",
                "review": None
            }