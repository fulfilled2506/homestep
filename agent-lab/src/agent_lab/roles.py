from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Role:
    id: str
    name: str
    description: str
    system_prompt: str
    temperature: float = 0.4

    @classmethod
    def from_dict(cls, role_id: str, data: dict[str, Any]) -> Role:
        return cls(
            id=role_id,
            name=str(data.get("name") or role_id),
            description=str(data.get("description") or ""),
            system_prompt=str(data["system_prompt"]).strip(),
            temperature=float(data.get("temperature", 0.4)),
        )


def default_roles_path() -> Path:
    # agent-lab/config/roles.yaml relative to package -> repo root of agent-lab
    return Path(__file__).resolve().parents[2] / "config" / "roles.yaml"


def load_roles(path: Path | str | None = None) -> dict[str, Role]:
    roles_path = Path(path) if path else default_roles_path()
    if not roles_path.is_file():
        raise FileNotFoundError(f"Roles file not found: {roles_path}")

    raw = yaml.safe_load(roles_path.read_text(encoding="utf-8")) or {}
    roles_data = raw.get("roles") or {}
    if not isinstance(roles_data, dict) or not roles_data:
        raise ValueError(f"No roles defined in {roles_path}")

    return {
        role_id: Role.from_dict(role_id, data)
        for role_id, data in roles_data.items()
    }


def get_role(role_id: str, path: Path | str | None = None) -> Role:
    roles = load_roles(path)
    if role_id not in roles:
        available = ", ".join(sorted(roles))
        raise KeyError(f"Unknown role '{role_id}'. Available: {available}")
    return roles[role_id]
