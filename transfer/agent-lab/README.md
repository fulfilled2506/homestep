# agent-lab

홈스텝(HomeStep)과 **분리된** 범용 로컬 멀티에이전트 실험 프로젝트입니다.

- **역할 부여:** `config/roles.yaml`에서 페르소나(시스템 프롬프트) 정의
- **로컬 LLM:** [Ollama](https://ollama.com) (`/api/chat`)
- **스택:** Python 3.11+ (Typer CLI)

## 구조

```
agent-lab/
  config/roles.yaml          # 역할 정의
  src/agent_lab/
    roles.py                 # 역할 로더
    llm.py                   # Ollama 클라이언트
    agent.py                 # 단일 역할 에이전트
    orchestrator.py          # multi-role 파이프라인
    cli.py                   # CLI
  examples/basic_usage.py
  tests/
```

기본 파이프라인: `researcher → planner → critic → writer`

## 사전 준비

1. [Ollama 설치](https://ollama.com/download) 후 실행
2. 모델 pull:

```bash
ollama pull llama3.2
```

## 설치

```bash
cd agent-lab
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

환경 변수는 `.env.example` 참고 (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`).

## 사용

```bash
# 역할 목록
agent-lab roles

# Ollama에 있는 모델 확인
agent-lab models

# 단일 역할 대화
agent-lab chat researcher -m "Compare RAG vs fine-tuning for FAQ bots."

# 인터랙티브 채팅
agent-lab chat writer

# 멀티 에이전트 파이프라인
agent-lab run "Draft an outline for a CLI multi-agent tutorial."
```

## 역할 커스터마이즈

`config/roles.yaml`에 역할을 추가/수정한 뒤:

```bash
agent-lab roles
agent-lab chat <role-id> -m "..."
```

다른 YAML을 쓰려면 `--roles path/to/roles.yaml` 또는 `AGENT_LAB_ROLES`.

## 테스트

```bash
cd agent-lab
pytest
```

Ollama 연결 테스트는 로컬에 서버가 있을 때만 수동으로 `agent-lab models` / `chat`을 사용하세요.

## 범위 (의도적으로 작게)

- 홈스텝 도메인/의료·발달 코칭과 무관
- 툴 호출·장기 메모리·웹 UI는 포함하지 않음 (이후 확장 가능)
