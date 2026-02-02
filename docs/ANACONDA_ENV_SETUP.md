# Anaconda 환경에서 환경 변수 설정 방법

## Windows에서 Anaconda 환경 변수 설정

Anaconda 환경에서 Azure OpenAI 환경 변수를 설정하는 여러 방법이 있습니다.

### 방법 1: PowerShell에서 현재 세션에 설정 (일시적)

PowerShell에서 Anaconda 환경을 활성화한 후 환경 변수를 설정합니다:

```powershell
# Anaconda 환경 활성화
conda activate base  # 또는 사용 중인 환경 이름

# 환경 변수 설정
$env:AOAI_ENDPOINT="https://skcc-atl-dev-openai-01.openai.azure.com/"
$env:AOAI_API_KEY="your_api_key_here"
$env:AOAI_DEPLOY_GPT4O_MINI="gpt-4o-mini"
$env:AOAI_DEPLOY_GPT4O="gpt-4o"
$env:AOAI_DEPLOY_EMBED_3_LARGE="text-embedding-3-large"
$env:AOAI_DEPLOY_EMBED_3_SMALL="text-embedding-3-small"
$env:AOAI_DEPLOY_EMBED_ADA="text-embedding-ada-002"

# 선택적: API 버전 설정
$env:AOAI_API_VERSION="2024-02-15-preview"

# 확인
echo $env:AOAI_ENDPOINT
```

**주의**: 이 방법은 현재 PowerShell 세션에서만 유효합니다. 새 터미널을 열면 사라집니다.

### 방법 2: Anaconda Prompt (CMD)에서 설정

Anaconda Prompt를 열고 다음과 같이 설정:

```cmd
REM Anaconda 환경 활성화
conda activate base

REM 환경 변수 설정
set AOAI_ENDPOINT=https://skcc-atl-dev-openai-01.openai.azure.com/
set AOAI_API_KEY=your_api_key_here
set AOAI_DEPLOY_GPT4O_MINI=gpt-4o-mini
set AOAI_DEPLOY_GPT4O=gpt-4o
set AOAI_DEPLOY_EMBED_3_LARGE=text-embedding-3-large
set AOAI_DEPLOY_EMBED_3_SMALL=text-embedding-3-small
set AOAI_DEPLOY_EMBED_ADA=text-embedding-ada-002

REM 확인
echo %AOAI_ENDPOINT%
```

**주의**: 이 방법도 현재 CMD 세션에서만 유효합니다.

### 방법 3: .env 파일 사용 (권장)

프로젝트 루트 디렉토리에 `.env` 파일을 생성하고 환경 변수를 설정합니다:

```env
# Azure OpenAI 설정
AOAI_ENDPOINT=https://skcc-atl-dev-openai-01.openai.azure.com/
AOAI_API_KEY=your_api_key_here
AOAI_DEPLOY_GPT4O_MINI=gpt-4o-mini
AOAI_DEPLOY_GPT4O=gpt-4o
AOAI_DEPLOY_EMBED_3_LARGE=text-embedding-3-large
AOAI_DEPLOY_EMBED_3_SMALL=text-embedding-3-small
AOAI_DEPLOY_EMBED_ADA=text-embedding-ada-002

# 선택적: API 버전
AOAI_API_VERSION=2024-02-15-preview
```

이 방법은 `python-dotenv`를 통해 자동으로 로드되므로 가장 편리합니다.

### 방법 4: Conda 환경 변수로 영구 설정

특정 conda 환경에 환경 변수를 영구적으로 설정:

```powershell
# 환경 활성화
conda activate base

# 환경 변수 설정 (현재 환경에만 적용)
conda env config vars set AOAI_ENDPOINT=https://skcc-atl-dev-openai-01.openai.azure.com/
conda env config vars set AOAI_API_KEY=your_api_key_here
conda env config vars set AOAI_DEPLOY_GPT4O_MINI=gpt-4o-mini
conda env config vars set AOAI_DEPLOY_GPT4O=gpt-4o
conda env config vars set AOAI_DEPLOY_EMBED_3_LARGE=text-embedding-3-large
conda env config vars set AOAI_DEPLOY_EMBED_3_SMALL=text-embedding-3-small
conda env config vars set AOAI_DEPLOY_EMBED_ADA=text-embedding-ada-002

# 환경 비활성화 후 다시 활성화 (변경사항 적용)
conda deactivate
conda activate base
```

또는 한 번에 여러 변수를 설정:

```powershell
conda env config vars set AOAI_ENDPOINT=https://skcc-atl-dev-openai-01.openai.azure.com/ AOAI_API_KEY=your_api_key_here AOAI_DEPLOY_GPT4O=gpt-4o
```

설정된 환경 변수 확인:

```powershell
conda env config vars list
```

### 방법 5: Windows 시스템 환경 변수로 설정 (전역)

Windows 시스템 환경 변수로 설정하면 모든 프로그램에서 사용 가능합니다:

1. **GUI 방식**:
   - `Win + R` → `sysdm.cpl` 입력
   - "고급" 탭 → "환경 변수" 클릭
   - "시스템 변수" 또는 "사용자 변수"에서 "새로 만들기" 클릭
   - 변수 이름과 값 입력

2. **PowerShell (관리자 권한)**:
   ```powershell
   # 사용자 환경 변수로 설정
   [System.Environment]::SetEnvironmentVariable('AOAI_ENDPOINT', 'https://skcc-atl-dev-openai-01.openai.azure.com/', 'User')
   [System.Environment]::SetEnvironmentVariable('AOAI_API_KEY', 'your_api_key_here', 'User')
   # ... 기타 변수들
   
   # 적용을 위해 새 터미널을 열어야 합니다
   ```

## 추천 방법

### 개발 중 (일시적):
- **방법 1 또는 2**: PowerShell/CMD에서 현재 세션에만 설정

### 프로젝트별 설정 (권장):
- **방법 3**: `.env` 파일 사용 (Git에 커밋하지 않도록 주의!)

### 영구적 설정:
- **방법 4**: Conda 환경 변수로 설정 (특정 conda 환경에서만 유효)
- **방법 5**: Windows 시스템 환경 변수 (모든 프로그램에서 사용)

## 환경 변수 확인

설정한 환경 변수가 제대로 읽히는지 확인:

```python
import os
print("AOAI_ENDPOINT:", os.getenv("AOAI_ENDPOINT"))
print("AOAI_API_KEY:", "설정됨" if os.getenv("AOAI_API_KEY") else "설정되지 않음")
```

또는 애플리케이션에서 직접 확인:

```python
from src.utils.config import settings
print(f"Endpoint: {settings.aoai_endpoint}")
print(f"Use Azure OpenAI: {settings.use_azure_openai}")
```

## 주의사항

1. **.env 파일 보안**: `.env` 파일은 절대 Git에 커밋하지 마세요. `.gitignore`에 이미 포함되어 있습니다.

2. **환경별 설정**: 개발/테스트/프로덕션 환경별로 다른 설정을 사용하는 경우, `.env` 파일을 여러 개 만들어 관리하는 것을 권장합니다.

3. **API 키 보안**: 환경 변수에 저장된 API 키는 보안에 주의하세요.
