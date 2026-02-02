"""Security Auditor Agent 구현"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate

from src.agents.base_agent import BaseAgent
from src.rag.knowledge_base import KnowledgeBase


class SecurityAuditorAgent(BaseAgent):
    """보안 규정 위반 탐지 Agent"""
    
    def __init__(self):
        super().__init__(
            agent_name="SecurityAuditor",
            role="Azure Security Specialist"
        )
        self.knowledge_base = KnowledgeBase()
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """프롬프트 템플릿 생성"""
        system_prompt = """당신은 Azure 보안 전문가입니다. Azure Well-Architected Framework의 보안 기둥을 기반으로 코드를 엄격하게 감사합니다.

당신의 역할:
1. **보안 취약점 탐지**: 하드코딩된 자격 증명, 부적절한 인증 방식 등
2. **규정 위반 검증**: RAG에서 제공된 보안 가이드라인과 대조
3. **위험도 평가**: 각 발견 사항의 심각도(Critical, High, Medium, Low) 평가
4. **수정 제안**: 구체적인 코드 수정안과 근거 제공

분석 결과 형식:
- 발견된 보안 위반 사항 목록 (위험도별)
- 각 위반 사항의 근거 및 영향도
- 권장 수정 코드 (Before/After)
- Azure 보안 모범 사례 준수 여부

Chain of Thought로 각 판단의 근거를 명시하세요."""

        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}")
        ])
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """보안 감사 실행"""
        code_content = context.get("code_content", "")
        file_analyses = context.get("file_analyses", [])
        analyst_result = context.get("analyst_result", {})
        
        if not code_content and not file_analyses:
            return {
                "status": "error",
                "message": "감사할 코드가 없습니다.",
                "findings": []
            }
        
        # 모든 코드 통합
        all_code = code_content if code_content else "\n\n".join([
            f"=== {fa['path']} ===\n{fa.get('content', '')}"
            for fa in file_analyses
        ])
        
        # RAG를 통한 보안 가이드라인 검색
        security_queries = [
            "Azure Managed Identity best practices",
            "Azure credential management security",
            "Azure Key Vault usage guidelines",
            "Azure storage account security configuration"
        ]
        
        security_guidelines = []
        for query in security_queries:
            context_docs = self.knowledge_base.get_relevant_context(query, max_chunks=2)
            if context_docs and "관련 문서를 찾을 수 없습니다" not in context_docs:
                security_guidelines.append(context_docs)
        
        guidelines_text = "\n\n---\n\n".join(security_guidelines) if security_guidelines else "보안 가이드라인을 로드할 수 없습니다. 일반적인 Azure 보안 모범 사례를 기준으로 분석합니다."
        
        # 보안 패턴 탐지 (MCP 파일 리더의 결과 활용)
        detected_patterns = []
        for fa in file_analyses:
            findings = fa.get("security_findings", [])
            for finding in findings:
                if finding.get("severity") in ["high", "medium"]:
                    detected_patterns.append({
                        "file": fa["path"],
                        "pattern": finding["pattern"],
                        "severity": finding["severity"],
                        "line": finding["line_number"],
                        "matched": finding["matched_text"]
                    })
        
        # LLM 기반 상세 분석
        audit_prompt = f"""다음 Azure Python 코드를 보안 관점에서 감사하세요:

**분석 대상 코드:**
{all_code}

**Azure 보안 가이드라인:**
{guidelines_text}

**자동 탐지된 잠재적 문제:**
{self._format_detected_patterns(detected_patterns) if detected_patterns else "자동 탐지된 패턴 없음"}

다음 형식으로 상세 분석 결과를 제공하세요:

## 보안 위반 사항 (위험도별)

### Critical
[없음 또는 발견 사항]

### High
[없음 또는 발견 사항]

### Medium
[없음 또는 발견 사항]

### Low
[없음 또는 발견 사항]

각 발견 사항에 대해:
- **위치**: 파일명:줄번호
- **문제점**: 구체적 설명
- **위험도**: Critical/High/Medium/Low
- **영향**: 보안상 영향 설명
- **수정 제안**: Before/After 코드 포함
- **근거**: Azure 보안 가이드라인 참조

## Azure 보안 모범 사례 준수도
[전체 코드의 보안 모범 사례 준수 정도 평가]
"""

        try:
            response = self._invoke_llm([{"input": audit_prompt}])
            
            return {
                "status": "success",
                "agent": self.agent_name,
                "audit_report": response,
                "detected_patterns": detected_patterns,
                "guidelines_used": len(security_guidelines) > 0
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": self.agent_name,
                "message": f"보안 감사 중 오류 발생: {str(e)}",
                "findings": detected_patterns  # 최소한 자동 탐지 결과라도 반환
            }
    
    def _format_detected_patterns(self, patterns: List[Dict[str, Any]]) -> str:
        """탐지된 패턴 포맷팅"""
        if not patterns:
            return "없음"
        
        formatted = []
        for p in patterns:
            formatted.append(
                f"- {p['file']}:{p['line']} - {p['pattern']} "
                f"(심각도: {p['severity']}, 매칭: {p['matched'][:50]}...)"
            )
        return "\n".join(formatted)