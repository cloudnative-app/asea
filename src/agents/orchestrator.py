"""Orchestrator Agent - LangGraph 기반 워크플로우 제어"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import Dict, Any, List, TypedDict, Annotated
from langgraph.graph import StateGraph, END
import operator

from src.agents.azure_analyst import AzureAnalystAgent
from src.agents.security_auditor import SecurityAuditorAgent
from src.agents.reviewer import ReviewerAgent
from src.mcp.file_reader import MCPFileReader


class AgentState(TypedDict):
    """Agent 간 공유 상태"""
    project_path: str
    file_analyses: List[Dict[str, Any]]
    code_content: str
    analyst_result: Dict[str, Any]
    auditor_result: Dict[str, Any]
    reviewer_result: Dict[str, Any]
    final_report: Dict[str, Any]
    errors: Annotated[List[str], operator.add]


class OrchestratorAgent:
    """워크플로우 오케스트레이션 Agent"""
    
    def __init__(self):
        """Orchestrator 초기화"""
        self.analyst = AzureAnalystAgent()
        self.auditor = SecurityAuditorAgent()
        self.reviewer = ReviewerAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """LangGraph 워크플로우 구성"""
        workflow = StateGraph(AgentState)
        
        # 노드 추가
        workflow.add_node("file_collection", self._file_collection_node)
        workflow.add_node("analyst", self._analyst_node)
        workflow.add_node("auditor", self._auditor_node)
        workflow.add_node("reviewer", self._reviewer_node)
        workflow.add_node("generate_report", self._generate_report_node)
        
        # 엣지 정의
        workflow.set_entry_point("file_collection")
        workflow.add_edge("file_collection", "analyst")
        workflow.add_edge("analyst", "auditor")
        workflow.add_edge("auditor", "reviewer")
        workflow.add_edge("reviewer", "generate_report")
        workflow.add_edge("generate_report", END)
        
        return workflow.compile()
    
    def _file_collection_node(self, state: AgentState) -> AgentState:
        """파일 수집 노드"""
        try:
            project_path = state.get("project_path", "")
            if not project_path:
                state["errors"].append("프로젝트 경로가 제공되지 않았습니다.")
                return state
            
            file_reader = MCPFileReader(project_path)
            file_analyses = file_reader.read_python_files()
            
            # 각 파일 분석
            analyzed_files = []
            all_code = []
            
            for file_data in file_analyses:
                analysis = file_reader.analyze_file(file_data["path"])
                analyzed_files.append(analysis)
                all_code.append(f"=== {file_data['path']} ===\n{file_data['content']}")
            
            state["file_analyses"] = analyzed_files
            state["code_content"] = "\n\n".join(all_code)
            
            print(f"파일 수집 완료: {len(analyzed_files)}개 파일")
        except Exception as e:
            state["errors"].append(f"파일 수집 중 오류: {str(e)}")
        
        return state
    
    def _analyst_node(self, state: AgentState) -> AgentState:
        """Analyst Agent 실행 노드"""
        try:
            result = self.analyst.execute(state)
            state["analyst_result"] = result
            print(f"Analyst 실행 완료: {result.get('status')}")
        except Exception as e:
            state["errors"].append(f"Analyst 실행 중 오류: {str(e)}")
            state["analyst_result"] = {"status": "error", "message": str(e)}
        
        return state
    
    def _auditor_node(self, state: AgentState) -> AgentState:
        """Auditor Agent 실행 노드"""
        try:
            # Analyst 결과를 컨텍스트에 추가
            context = {
                **state,
                "analyst_result": state.get("analyst_result", {})
            }
            result = self.auditor.execute(context)
            state["auditor_result"] = result
            print(f"Auditor 실행 완료: {result.get('status')}")
        except Exception as e:
            state["errors"].append(f"Auditor 실행 중 오류: {str(e)}")
            state["auditor_result"] = {"status": "error", "message": str(e)}
        
        return state
    
    def _reviewer_node(self, state: AgentState) -> AgentState:
        """Reviewer Agent 실행 노드 (A2A 협업)"""
        try:
            context = {
                "analyst_result": state.get("analyst_result", {}),
                "auditor_result": state.get("auditor_result", {}),
                "code_content": state.get("code_content", "")
            }
            result = self.reviewer.execute(context)
            state["reviewer_result"] = result
            print(f"Reviewer 실행 완료: {result.get('status')}")
        except Exception as e:
            state["errors"].append(f"Reviewer 실행 중 오류: {str(e)}")
            state["reviewer_result"] = {"status": "error", "message": str(e)}
        
        return state
    
    def _generate_report_node(self, state: AgentState) -> AgentState:
        """최종 리포트 생성 노드"""
        try:
            final_report = {
                "summary": {
                    "files_analyzed": len(state.get("file_analyses", [])),
                    "analysis_status": state.get("analyst_result", {}).get("status"),
                    "audit_status": state.get("auditor_result", {}).get("status"),
                    "review_status": state.get("reviewer_result", {}).get("status")
                },
                "analyst_result": state.get("analyst_result", {}),
                "auditor_result": state.get("auditor_result", {}),
                "reviewer_result": state.get("reviewer_result", {}),
                "file_analyses": state.get("file_analyses", []),
                "errors": state.get("errors", [])
            }
            
            state["final_report"] = final_report
            print("최종 리포트 생성 완료")
        except Exception as e:
            state["errors"].append(f"리포트 생성 중 오류: {str(e)}")
        
        return state
    
    def execute(self, project_path: str) -> Dict[str, Any]:
        """전체 워크플로우 실행"""
        initial_state: AgentState = {
            "project_path": project_path,
            "file_analyses": [],
            "code_content": "",
            "analyst_result": {},
            "auditor_result": {},
            "reviewer_result": {},
            "final_report": {},
            "errors": []
        }
        
        try:
            # 그래프 실행
            final_state = self.graph.invoke(initial_state)
            return final_state.get("final_report", {})
        except Exception as e:
            return {
                "summary": {"status": "error"},
                "errors": [f"워크플로우 실행 중 오류: {str(e)}"]
            }