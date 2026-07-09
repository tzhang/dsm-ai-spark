"""配置管理 · 环境变量 + agent 注册表"""
import os, yaml
from pathlib import Path

class Config:
    def __init__(self, config_path: Path = None):
        self.api_base = os.environ.get("ANTHROPIC_BASE_URL", "http://127.0.0.1:15721")
        self.api_key = os.environ.get("ANTHROPIC_AUTH_TOKEN", "PROXY_MANAGED")
        self.default_model = os.environ.get("ANTHROPIC_DEFAULT_SONNET_MODEL", "claude-sonnet-4-6")
        self.default_agent = "branch-butler"
        self.prompt_dir = ".claude/jobs/prompts"
        self.response_dir = ".claude/jobs/responses"
        self.loop_registry_path = Path(".claude/agents/data-steward/memory/loop_registry.md")
        self.agent_registry = {}
        if config_path and config_path.exists():
            with open(config_path) as f:
                data = yaml.safe_load(f)
                for agent in data.get("agents", []):
                    self.agent_registry[agent["id"]] = agent

    def get_agent(self, agent_id: str) -> dict:
        if agent_id in self.agent_registry:
            return self.agent_registry[agent_id]
        return {"id": agent_id, "path": f"agents/{agent_id}", "model": self.default_model, "tools": ["Read", "Write", "Bash", "WebSearch"], "memory_max_tokens": 8000, "max_turns": 30}

_config = None
def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config()
    return _config
