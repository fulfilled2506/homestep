from __future__ import annotations

from dataclasses import dataclass

from agent_lab.agent import Agent, AgentReply
from agent_lab.llm import OllamaClient
from agent_lab.roles import Role, load_roles


@dataclass
class PipelineStep:
    role_id: str
    reply: AgentReply


@dataclass
class PipelineResult:
    goal: str
    steps: list[PipelineStep]
    final: AgentReply

    @property
    def text(self) -> str:
        return self.final.content


class Orchestrator:
    """Runs a fixed multi-role pipeline against one user goal."""

    DEFAULT_PIPELINE = ("researcher", "planner", "critic", "writer")

    def __init__(
        self,
        llm: OllamaClient | None = None,
        roles: dict[str, Role] | None = None,
        pipeline: tuple[str, ...] | None = None,
    ) -> None:
        self.llm = llm or OllamaClient()
        self.roles = roles or load_roles()
        self.pipeline = pipeline or self.DEFAULT_PIPELINE

    def _agent(self, role_id: str) -> Agent:
        if role_id not in self.roles:
            available = ", ".join(sorted(self.roles))
            raise KeyError(f"Unknown role '{role_id}'. Available: {available}")
        return Agent(role=self.roles[role_id], llm=self.llm)

    def run(self, goal: str) -> PipelineResult:
        context_parts: list[str] = [f"User goal:\n{goal.strip()}"]
        steps: list[PipelineStep] = []
        last: AgentReply | None = None

        for role_id in self.pipeline:
            agent = self._agent(role_id)
            prompt = (
                "\n\n---\n\n".join(context_parts)
                + "\n\n---\n\n"
                + f"Your turn as {self.roles[role_id].name}. "
                "Respond only with your role's deliverable."
            )
            reply = agent.run(prompt, remember=False)
            steps.append(PipelineStep(role_id=role_id, reply=reply))
            context_parts.append(f"{reply.role_name} output:\n{reply.content}")
            last = reply

        if last is None:
            raise RuntimeError("Pipeline is empty")

        return PipelineResult(goal=goal, steps=steps, final=last)
