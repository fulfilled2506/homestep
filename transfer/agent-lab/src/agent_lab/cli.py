from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from agent_lab.agent import Agent
from agent_lab.llm import OllamaClient, OllamaError
from agent_lab.orchestrator import Orchestrator
from agent_lab.roles import get_role, load_roles

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Local multi-agent lab (roles + Ollama).",
)
console = Console()


def _roles_path(path: Optional[Path]) -> Optional[Path]:
    env = os.getenv("AGENT_LAB_ROLES")
    if path:
        return path
    if env:
        return Path(env)
    return None


@app.command("roles")
def list_roles(
    roles_file: Optional[Path] = typer.Option(None, "--roles", help="Path to roles YAML"),
) -> None:
    """List configured agent roles."""
    roles = load_roles(_roles_path(roles_file))
    table = Table(title="Agent roles")
    table.add_column("ID")
    table.add_column("Name")
    table.add_column("Description")
    for role in roles.values():
        table.add_row(role.id, role.name, role.description)
    console.print(table)


@app.command("models")
def list_models(
    base_url: Optional[str] = typer.Option(None, "--base-url", help="Ollama base URL"),
) -> None:
    """List models available in the local Ollama instance."""
    client = OllamaClient(base_url=base_url)
    try:
        models = client.list_models()
    except OllamaError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    if not models:
        console.print("No models found. Try: [bold]ollama pull llama3.2[/bold]")
        raise typer.Exit(code=1)

    for name in models:
        console.print(f"- {name}")


@app.command("chat")
def chat(
    role: str = typer.Argument(..., help="Role id (see `agent-lab roles`)"),
    message: Optional[str] = typer.Option(None, "--message", "-m", help="Single-shot message"),
    model: Optional[str] = typer.Option(None, "--model", help="Ollama model name"),
    base_url: Optional[str] = typer.Option(None, "--base-url", help="Ollama base URL"),
    roles_file: Optional[Path] = typer.Option(None, "--roles", help="Path to roles YAML"),
) -> None:
    """Chat with a single role-assigned agent."""
    try:
        assigned = get_role(role, _roles_path(roles_file))
    except (KeyError, FileNotFoundError, ValueError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    llm = OllamaClient(base_url=base_url, model=model)
    agent = Agent(role=assigned, llm=llm)
    console.print(Panel(f"{assigned.name} ({assigned.id})", title="Role"))

    if message:
        try:
            reply = agent.run(message)
        except OllamaError as exc:
            console.print(f"[red]{exc}[/red]")
            raise typer.Exit(code=1) from exc
        console.print(Markdown(reply.content))
        return

    console.print("Interactive mode. Empty line or Ctrl-C to quit.\n")
    while True:
        try:
            user = console.input("[bold cyan]you>[/bold cyan] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\nbye")
            break
        if not user:
            console.print("bye")
            break
        try:
            reply = agent.run(user)
        except OllamaError as exc:
            console.print(f"[red]{exc}[/red]")
            continue
        console.print(Panel(Markdown(reply.content), title=assigned.name))


@app.command("run")
def run_pipeline(
    goal: str = typer.Argument(..., help="User goal for the multi-agent pipeline"),
    model: Optional[str] = typer.Option(None, "--model", help="Ollama model name"),
    base_url: Optional[str] = typer.Option(None, "--base-url", help="Ollama base URL"),
    roles_file: Optional[Path] = typer.Option(None, "--roles", help="Path to roles YAML"),
    show_steps: bool = typer.Option(True, "--steps/--final-only", help="Show each role output"),
) -> None:
    """Run researcher → planner → critic → writer pipeline."""
    llm = OllamaClient(base_url=base_url, model=model)
    try:
        roles = load_roles(_roles_path(roles_file))
        orch = Orchestrator(llm=llm, roles=roles)
        result = orch.run(goal)
    except (OllamaError, KeyError, FileNotFoundError, ValueError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    if show_steps:
        for step in result.steps:
            console.print(
                Panel(
                    Markdown(step.reply.content),
                    title=f"{step.reply.role_name} ({step.role_id})",
                )
            )
    else:
        console.print(Markdown(result.text))


if __name__ == "__main__":
    app()
