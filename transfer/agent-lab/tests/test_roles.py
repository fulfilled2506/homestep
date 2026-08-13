from agent_lab.roles import Role, load_roles


def test_load_default_roles():
    roles = load_roles()
    assert "researcher" in roles
    assert "writer" in roles
    role = roles["planner"]
    assert isinstance(role, Role)
    assert "planner" in role.system_prompt.lower() or len(role.system_prompt) > 20


def test_role_temperature_defaults():
    roles = load_roles()
    assert 0.0 <= roles["critic"].temperature <= 1.0
