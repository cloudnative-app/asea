"""Base Agent 클래스"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.utils.config import settings


class BaseAgent(ABC):
    """모든 Agent의 기본 클래스"""
    
    def __init__(self, agent_name: str, role: str):
        """Agent 초기화"""
        self.agent_name = agent_name
        self.role = role
        
        # Azure OpenAI 또는 OpenAI 사용
        if settings.use_azure_openai:
            self.llm = AzureChatOpenAI(
                azure_endpoint=settings.aoai_endpoint,
                azure_deployment=settings.llm_model,
                api_key=settings.aoai_api_key,
                api_version=settings.aoai_api_version,
                temperature=0.1
            )
        else:
            self.llm = ChatOpenAI(
                model=settings.llm_model,
                temperature=0.1,
                openai_api_key=settings.openai_api_key or settings.aoai_api_key
            )
        
        self.output_parser = StrOutputParser()
        self.prompt_template = self._create_prompt_template()
    
    @abstractmethod
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """프롬프트 템플릿 생성 (서브클래스에서 구현)"""
        pass
    
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Agent 실행 (서브클래스에서 구현)"""
        pass
    
    def _invoke_llm(self, messages: List[Dict[str, str]]) -> str:
        """LLM 호출"""
        chain = self.prompt_template | self.llm | self.output_parser
        response = chain.invoke({"messages": messages})
        return response