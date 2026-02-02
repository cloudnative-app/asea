"""Streamlit UI 애플리케이션"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st
import json
import requests
from typing import Dict, Any, Optional

from src.agents.orchestrator import OrchestratorAgent
from src.utils.config import settings

# 페이지 설정
st.set_page_config(
    page_title="Azure Cloud Sentinel-Eye Agent",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS 스타일링
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .severity-high {
        background-color: #ffebee;
        padding: 0.5rem;
        border-left: 4px solid #f44336;
        margin: 0.5rem 0;
    }
    .severity-medium {
        background-color: #fff3e0;
        padding: 0.5rem;
        border-left: 4px solid #ff9800;
        margin: 0.5rem 0;
    }
    .severity-low {
        background-color: #e8f5e9;
        padding: 0.5rem;
        border-left: 4px solid #4caf50;
        margin: 0.5rem 0;
    }
    .code-block {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 5px;
        font-family: 'Courier New', monospace;
        overflow-x: auto;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """세션 상태 초기화"""
    if "analysis_result" not in st.session_state:
        st.session_state.analysis_result = None
    if "project_path" not in st.session_state:
        st.session_state.project_path = ""
    if "is_analyzing" not in st.session_state:
        st.session_state.is_analyzing = False


def display_header():
    """헤더 표시"""
    st.markdown('<div class="main-header">🔒 Azure Cloud Sentinel-Eye Agent (ASEA)</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #666; margin-bottom: 2rem;">
        Azure Python 코드의 보안 취약점을 자동 탐지하고 개선 사항을 제안하는 AI 에이전트 시스템
    </div>
    """, unsafe_allow_html=True)


def display_sidebar():
    """사이드바 표시"""
    with st.sidebar:
        st.header("⚙️ 설정")
        
        st.subheader("프로젝트 경로")
        project_path = st.text_input(
            "분석할 프로젝트 경로를 입력하세요:",
            value=st.session_state.project_path,
            placeholder="C:/Users/.../your-azure-project"
        )
        st.session_state.project_path = project_path
        
        st.markdown("---")
        
        st.subheader("분석 옵션")
        use_api = st.checkbox("API 서버 사용", value=False)
        api_url = st.text_input(
            "API URL (선택):",
            value="http://localhost:8000",
            disabled=not use_api
        )
        
        st.markdown("---")
        
        st.subheader("정보")
        st.info("""
        **사용 방법:**
        1. 프로젝트 경로 입력
        2. '분석 시작' 버튼 클릭
        3. 분석 결과 확인
        4. 제안된 코드 수정사항 적용
        """)


def run_analysis_direct(project_path: str) -> Dict[str, Any]:
    """직접 실행 (Orchestrator 사용)"""
    try:
        orchestrator = OrchestratorAgent()
        result = orchestrator.execute(project_path)
        return result
    except Exception as e:
        return {
            "summary": {"status": "error"},
            "errors": [f"분석 중 오류: {str(e)}"]
        }


def run_analysis_api(project_path: str, api_url: str) -> Dict[str, Any]:
    """API를 통한 실행"""
    try:
        response = requests.post(
            f"{api_url}/analyze",
            json={"project_path": project_path},
            timeout=300  # 5분 타임아웃
        )
        response.raise_for_status()
        data = response.json()
        return data.get("report", {})
    except Exception as e:
        return {
            "summary": {"status": "error"},
            "errors": [f"API 요청 중 오류: {str(e)}"]
        }


def display_analysis_result(result: Dict[str, Any]):
    """분석 결과 표시"""
    if not result:
        st.warning("분석 결과가 없습니다.")
        return
    
    # 요약 정보
    summary = result.get("summary", {})
    st.markdown('<div class="section-header">📊 분석 요약</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("분석 파일 수", summary.get("files_analyzed", 0))
    with col2:
        status = summary.get("analysis_status", "unknown")
        st.metric("분석 상태", "✅ 완료" if status == "success" else "❌ 오류")
    with col3:
        audit_status = summary.get("audit_status", "unknown")
        st.metric("감사 상태", "✅ 완료" if audit_status == "success" else "❌ 오류")
    with col4:
        review_status = summary.get("review_status", "unknown")
        st.metric("리뷰 상태", "✅ 완료" if review_status == "success" else "❌ 오류")
    
    # Analyst 결과
    analyst_result = result.get("analyst_result", {})
    if analyst_result.get("status") == "success":
        st.markdown('<div class="section-header">🔍 코드 구조 분석</div>', unsafe_allow_html=True)
        st.markdown(f"**분석 결과:**")
        st.markdown(f'<div class="code-block">{analyst_result.get("analysis", "")}</div>', unsafe_allow_html=True)
        
        azure_services = analyst_result.get("azure_services", [])
        if azure_services:
            st.markdown("**발견된 Azure 서비스:**")
            st.code(", ".join(azure_services))
    
    # Auditor 결과
    auditor_result = result.get("auditor_result", {})
    if auditor_result.get("status") == "success":
        st.markdown('<div class="section-header">🔐 보안 감사 결과</div>', unsafe_allow_html=True)
        
        audit_report = auditor_result.get("audit_report", "")
        st.markdown(f'<div class="code-block">{audit_report}</div>', unsafe_allow_html=True)
        
        # 탐지된 패턴 표시
        detected_patterns = auditor_result.get("detected_patterns", [])
        if detected_patterns:
            st.markdown("**자동 탐지된 보안 패턴:**")
            for pattern in detected_patterns:
                severity = pattern.get("severity", "low")
                severity_class = f"severity-{severity}" if severity in ["high", "medium", "low"] else "severity-low"
                st.markdown(f"""
                <div class="{severity_class}">
                    <strong>{pattern.get("file")}:{pattern.get("line")}</strong><br>
                    패턴: {pattern.get("pattern")}<br>
                    심각도: {severity.upper()}<br>
                    매칭: {pattern.get("matched", "")[:100]}
                </div>
                """, unsafe_allow_html=True)
    
    # Reviewer 결과
    reviewer_result = result.get("reviewer_result", {})
    if reviewer_result.get("status") == "success":
        st.markdown('<div class="section-header">✅ 최종 리뷰</div>', unsafe_allow_html=True)
        review = reviewer_result.get("review", "")
        st.markdown(f'<div class="code-block">{review}</div>', unsafe_allow_html=True)
    
    # 에러 표시
    errors = result.get("errors", [])
    if errors:
        st.markdown('<div class="section-header">⚠️ 오류</div>', unsafe_allow_html=True)
        for error in errors:
            st.error(error)
    
    # 원본 코드 표시 (탭)
    file_analyses = result.get("file_analyses", [])
    if file_analyses:
        st.markdown('<div class="section-header">📄 분석된 파일</div>', unsafe_allow_html=True)
        
        tabs = st.tabs([fa.get("path", "Unknown") for fa in file_analyses])
        for tab, file_analysis in zip(tabs, file_analyses):
            with tab:
                st.code(file_analysis.get("content", ""), language="python")
                
                security_findings = file_analysis.get("security_findings", [])
                if security_findings:
                    st.markdown("**보안 발견 사항:**")
                    for finding in security_findings:
                        st.warning(f"줄 {finding.get('line_number')}: {finding.get('pattern')} (심각도: {finding.get('severity')})")


def main():
    """메인 애플리케이션"""
    initialize_session_state()
    display_header()
    display_sidebar()
    
    # 메인 콘텐츠
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 분석 시작", type="primary", use_container_width=True):
            project_path = st.session_state.project_path
            
            if not project_path:
                st.error("프로젝트 경로를 입력해주세요.")
                return
            
            if not Path(project_path).exists():
                st.error(f"경로가 존재하지 않습니다: {project_path}")
                return
            
            st.session_state.is_analyzing = True
            
            with st.spinner("분석 중입니다... (수분 소요될 수 있습니다)"):
                # 사이드바에서 API 사용 여부 확인 (간단 구현)
                # 실제로는 세션 상태로 관리
                try:
                    result = run_analysis_direct(project_path)
                    st.session_state.analysis_result = result
                    st.session_state.is_analyzing = False
                    st.success("분석이 완료되었습니다!")
                    st.rerun()
                except Exception as e:
                    st.error(f"분석 중 오류 발생: {str(e)}")
                    st.session_state.is_analyzing = False
    
    # 분석 결과 표시
    if st.session_state.analysis_result:
        st.markdown("---")
        display_analysis_result(st.session_state.analysis_result)
        
        # JSON 다운로드 버튼
        st.markdown("---")
        st.download_button(
            label="📥 분석 결과 다운로드 (JSON)",
            data=json.dumps(st.session_state.analysis_result, indent=2, ensure_ascii=False),
            file_name="asea_analysis_result.json",
            mime="application/json"
        )


if __name__ == "__main__":
    main()