"""Minimal library usage without the CLI."""

from agent_lab.agent import Agent
from agent_lab.llm import OllamaClient
from agent_lab.orchestrator import Orchestrator
from agent_lab.roles import get_role


def single_role_example() -> None:
    llm = OllamaClient()  # needs local Ollama + pulled model
    agent = Agent(role=get_role("researcher"), llm=llm)
    reply = agent.run("Summarize trade-offs of local LLMs vs cloud APIs.")
    print(reply.content)


def pipeline_example() -> None:
    result = Orchestrator().run("Design a weekend study plan for learning Python agents.")
    print(result.text)


if __name__ == "__main__":
    # Prefer CLI for demos: agent-lab run "..."
    pipeline_example()
