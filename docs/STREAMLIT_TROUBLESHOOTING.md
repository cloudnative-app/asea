# Streamlit 실행 문제 해결 가이드

## 502 Bad Gateway 오류 해결

### 원인

502 Bad Gateway 오류는 일반적으로 다음과 같은 경우에 발생합니다:

1. **Streamlit 서버가 시작되지 않음**
2. **포트 충돌**
3. **프록시 설정 문제** (nginx 등)
4. **네트워크 연결 문제**

### 해결 방법

#### 1. Streamlit 직접 실행 확인

프록시를 거치지 않고 Streamlit을 직접 실행하여 정상 동작하는지 확인:

```bash
# 가상환경 활성화
source venv/bin/activate  # Linux/Mac
# 또는
conda activate base

# 프로젝트 루트에서 실행
streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0
```

#### 2. 포트 확인 및 변경

다른 포트를 사용하여 실행:

```bash
streamlit run src/ui/streamlit_app.py --server.port 8502 --server.address 0.0.0.0
```

기존 포트 사용 여부 확인:

```bash
# Linux/Mac
netstat -tulpn | grep 8501
# 또는
lsof -i :8501

# Windows
netstat -ano | findstr :8501
```

#### 3. 로그 확인

Streamlit 실행 시 상세 로그 확인:

```bash
streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0 --logger.level=debug
```

#### 4. nginx 프록시 설정 확인 (서버 환경인 경우)

nginx가 Streamlit을 프록시하는 경우, `/etc/nginx/sites-available/` 또는 `/etc/nginx/conf.d/`에서 설정 확인:

```nginx
location / {
    proxy_pass http://127.0.0.1:8501;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 86400;
}
```

nginx 설정 후 재시작:

```bash
sudo nginx -t  # 설정 테스트
sudo systemctl reload nginx  # 또는 sudo service nginx reload
```

#### 5. 방화벽 확인

포트가 열려있는지 확인:

```bash
# Linux
sudo ufw status
sudo ufw allow 8501/tcp

# 또는 iptables
sudo iptables -L -n | grep 8501
```

#### 6. Python 경로 문제 해결

프로젝트 루트에서 실행해야 합니다:

```bash
cd /path/to/project/root
pwd  # 현재 경로 확인
streamlit run src/ui/streamlit_app.py
```

#### 7. 환경 변수 확인

필요한 환경 변수가 설정되어 있는지 확인:

```bash
echo $AOAI_ENDPOINT
echo $AOAI_API_KEY
```

#### 8. 백그라운드 실행 (서버 환경)

nohup이나 screen/tmux를 사용하여 백그라운드에서 실행:

```bash
# nohup 사용
nohup streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0 > streamlit.log 2>&1 &

# screen 사용
screen -S streamlit
streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0
# Ctrl+A, D로 detach

# tmux 사용
tmux new -s streamlit
streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0
# Ctrl+B, D로 detach
```

#### 9. 서비스로 실행 (systemd)

systemd 서비스 파일 생성 (`/etc/systemd/system/streamlit.service`):

```ini
[Unit]
Description=Streamlit App
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/project
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

서비스 시작:

```bash
sudo systemctl daemon-reload
sudo systemctl start streamlit
sudo systemctl enable streamlit
sudo systemctl status streamlit
```

## 일반적인 오류 해결

### ModuleNotFoundError

```bash
# 가상환경 활성화 확인
which python
which streamlit

# 패키지 재설치
pip install -r requirements.txt
```

### 포트 이미 사용 중

```bash
# 프로세스 종료
kill -9 $(lsof -t -i:8501)  # Linux/Mac
# 또는
taskkill /F /PID <pid>  # Windows

# 다른 포트 사용
streamlit run src/ui/streamlit_app.py --server.port 8502
```

### 접속 문제

```bash
# localhost에서 접속
streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address localhost

# 모든 인터페이스에서 접속 (서버 환경)
streamlit run src/ui/streamlit_app.py --server.port 8501 --server.address 0.0.0.0
```

## 디버깅 팁

1. **브라우저 콘솔 확인**: F12를 눌러 브라우저 콘솔에서 오류 확인
2. **Streamlit 로그 확인**: 터미널에서 Streamlit 실행 시 출력되는 로그 확인
3. **네트워크 탭 확인**: 브라우저 개발자 도구의 Network 탭에서 요청/응답 확인
