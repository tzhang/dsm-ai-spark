"""配置管理 · Ollama + Qwen 后端"""
import os
from pathlib import Path

class Config:
    def __init__(self, config_path: Path = None):
        # Ollama 默认配置
        self.api_base = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        self.api_key = "ollama"  # Ollama 无需认证
        self.default_model = os.environ.get("DSM_MODEL", "qwen3:14b")
        self.light_model = "qwen3:8b"       # 轻量(合规扫描等)
        self.deep_model = "qwen3:32b"       # 深度(产业链调研等)
        self.embed_model = "nomic-embed-text"
        self.default_agent = "branch-butler"
        self.prompt_dir = ".claude/jobs/prompts"
        self.response_dir = ".claude/jobs/responses"
        self.loop_registry_path = Path(".claude/agents/data-steward/memory/loop_registry.md")
        self.agent_registry = {}
        if config_path and config_path.exists():
            import yaml
            with open(config_path) as f:
                data = yaml.safe_load(f)
                for agent in data.get("agents", []):
                    self.agent_registry[agent["id"]] = agent

    def get_agent(self, agent_id: str) -> dict:
        if agent_id in self.agent_registry:
            return self.agent_registry[agent_id]
        return {
            "id": agent_id, "path": f"agents/{agent_id}",
            "model": self.default_model,
            "tools": ["Read", "Write", "Bash", "WebSearch"],
            "memory_max_tokens": 8000, "max_turns": 30
        }

_config = None
def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config()
    return _config
