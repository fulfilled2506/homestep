from __future__ import annotations

from dataclasses import dataclass, field

from agent_lab.llm import OllamaClient
from agent_lab.roles import Role


@dataclass
class AgentReply:
    role_id: str
    role_name: str
    content: str


@dataclass
class Agent:
    """An agent is a role + conversation memory + LLM client."""

    role: Role
    llm: OllamaClient
    history: list[dict[str, str]] = field(default_factory=list)

    def reset(self) -> None:
        self.history.clear()

    def _messages(self, user_content: str) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self.role.system_prompt},
            *self.history,
            {"role": "user", "content": user_content},
        ]

    def run(self, user_content: str, *, remember: bool = True) -> AgentReply:
        messages = self._messages(user_content)
        content = self.llm.chat(messages, temperature=self.role.temperature)
        if remember:
            self.history.append({"role": "user", "content": user_content})
            self.history.append({"role": "assistant", "content": content})
        return AgentReply(
            role_id=self.role.id,
            role_name=self.role.name,
            content=content,
        )
