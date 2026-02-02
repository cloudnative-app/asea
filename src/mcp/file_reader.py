"""MCP 기반 파일 리더 모듈"""
from pathlib import Path
from typing import List, Dict, Optional, Any
import re


class MCPFileReader:
    """MCP (Model Context Protocol) 기반 파일 읽기 클래스"""
    
    def __init__(self, project_path: str):
        """파일 리더 초기화"""
        self.project_path = Path(project_path)
        if not self.project_path.exists():
            raise ValueError(f"프로젝트 경로가 존재하지 않습니다: {project_path}")
    
    def read_file(self, file_path: str) -> Optional[str]:
        """단일 파일 읽기"""
        full_path = self.project_path / file_path
        if not full_path.exists():
            return None
        
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"파일 읽기 실패 ({file_path}): {e}")
            return None
    
    def find_python_files(self, exclude_patterns: Optional[List[str]] = None) -> List[Path]:
        """Python 파일 찾기"""
        if exclude_patterns is None:
            exclude_patterns = ["__pycache__", ".venv", "venv", "node_modules", ".git"]
        
        python_files = []
        for py_file in self.project_path.rglob("*.py"):
            # 제외 패턴 확인
            if any(excluded in str(py_file) for excluded in exclude_patterns):
                continue
            python_files.append(py_file)
        
        return python_files
    
    def read_python_files(self) -> List[Dict[str, str]]:
        """모든 Python 파일 읽기"""
        python_files = self.find_python_files()
        file_contents = []
        
        for py_file in python_files:
            relative_path = py_file.relative_to(self.project_path)
            content = self.read_file(str(relative_path))
            if content:
                file_contents.append({
                    "path": str(relative_path),
                    "content": content,
                    "file_name": py_file.name
                })
        
        return file_contents
    
    def extract_azure_imports(self, content: str) -> List[str]:
        """Azure SDK import 문 추출"""
        azure_pattern = r'from\s+azure\.[\w.]+|import\s+azure\.[\w.]+'
        matches = re.findall(azure_pattern, content)
        return matches
    
    def find_security_patterns(self, content: str) -> List[Dict[str, Any]]:
        """보안 관련 패턴 탐지"""
        patterns = {
            "access_key": {
                "regex": r'(access.?key|account.?key|api.?key)\s*[=:]\s*["\']([^"\']+)["\']',
                "severity": "high"
            },
            "connection_string": {
                "regex": r'connection.?string\s*[=:]\s*["\']([^"\']+)["\']',
                "severity": "high"
            },
            "secret_hardcoded": {
                "regex": r'(password|secret|token)\s*[=:]\s*["\']([^"\']+)["\']',
                "severity": "medium"
            },
            "managed_identity_missing": {
                "regex": r'(DefaultAzureCredential|ManagedIdentityCredential)',
                "severity": "info",
                "inverse": True  # 없는 경우 문제
            }
        }
        
        findings = []
        lines = content.split("\n")
        
        for pattern_name, pattern_info in patterns.items():
            regex = pattern_info["regex"]
            severity = pattern_info["severity"]
            inverse = pattern_info.get("inverse", False)
            
            matches = re.finditer(regex, content, re.IGNORECASE)
            for match in matches:
                line_num = content[:match.start()].count("\n") + 1
                line_content = lines[line_num - 1] if line_num <= len(lines) else ""
                
                findings.append({
                    "pattern": pattern_name,
                    "severity": severity,
                    "line_number": line_num,
                    "matched_text": match.group(0),
                    "line_content": line_content.strip(),
                    "inverse": inverse
                })
        
        return findings
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """파일 분석 (Azure import 및 보안 패턴)"""
        content = self.read_file(file_path)
        if not content:
            return {}
        
        return {
            "path": file_path,
            "azure_imports": self.extract_azure_imports(content),
            "security_findings": self.find_security_patterns(content),
            "content": content
        }