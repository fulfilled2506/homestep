from agent_lab.agent import Agent
from agent_lab.orchestrator import Orchestrator
from agent_lab.roles import Role


class FakeLLM:
    def __init__(self) -> None:
        self.calls: list[list[dict[str, str]]] = []

    def chat(self, messages, temperature=0.4):  # noqa: ANN001
        self.calls.append(messages)
        role_hint = messages[0]["content"][:40]
        return f"ok:{temperature}:{role_hint}"


def _role(role_id: str) -> Role:
    return Role(
        id=role_id,
        name=role_id.title(),
        description="test",
        system_prompt=f"You are {role_id}.",
        temperature=0.1,
    )


def test_agent_remembers_history():
    llm = FakeLLM()
    agent = Agent(role=_role("writer"), llm=llm)  # type: ignore[arg-type]
    agent.run("hello")
    agent.run("again")
    assert len(agent.history) == 4
    assert agent.history[0]["role"] == "user"
    assert agent.history[1]["role"] == "assistant"


def test_orchestrator_pipeline_order():
    llm = FakeLLM()
    roles = {rid: _role(rid) for rid in ("researcher", "planner", "critic", "writer")}
    orch = Orchestrator(llm=llm, roles=roles)  # type: ignore[arg-type]
    result = orch.run("Ship a demo")
    assert [s.role_id for s in result.steps] == [
        "researcher",
        "planner",
        "critic",
        "writer",
    ]
    assert result.final.role_id == "writer"
    assert len(llm.calls) == 4
