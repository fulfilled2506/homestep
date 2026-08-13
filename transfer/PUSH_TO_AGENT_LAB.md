# agent-lab 로컬 푸시

Cloud Agent의 Cursor GitHub App 토큰은 `homestep`만 접근 가능해서
`agent-lab`으로 직접 푸시가 불가합니다. 아래를 **본인 PC**에서 실행하세요.

```bash
# 1) 빈 저장소 clone
git clone https://github.com/fulfilled2506/agent-lab.git
cd agent-lab

# 2) 이 파일(transfer/agent-lab-initial.tar.gz)을 받은 뒤 압축 해제
#    (Homestep 브랜치 cursor/agent-lab-transfer-2cca 에서 다운로드)
tar -xzf /path/to/agent-lab-initial.tar.gz

# 3) 커밋 & 푸시 (본인 GitHub 로그인 필요)
git add .
git commit -m "Initial commit: local multi-agent lab (roles + Ollama)"
git branch -M main
git push -u origin main
```

또는 아카이브 없이 이 브랜치의 소스를 쓰려면, 아래 `agent-lab/` 디렉터리를
새 저장소 루트로 복사해도 됩니다.
