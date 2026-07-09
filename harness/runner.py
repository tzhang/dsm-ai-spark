"""Agent 执行引擎 · Anthropic-compatible tool loop"""
from pathlib import Path
import os, time, json, asyncio
from .config import Config
from .memory import MemoryManager
from .tools import ToolRegistry

class AgentRunner:
    def __init__(self, agent_id: str, config: Config):
        self.agent_id = agent_id
        self.config = config
        self.agent_def = config.get_agent(agent_id)
        self.memory = MemoryManager(Path(self.agent_def["path"]) / "memory")
        self.tools = ToolRegistry(self.agent_def.get("tools", []))

    async def run(self, prompt: str) -> dict:
        """单次 Agent 调用 · 完整 tool loop"""
        system_prompt = self._load_system_prompt()
        messages = [
            {"role": "system", "content": system_prompt},
            *self._load_context(),
            {"role": "user", "content": prompt},
        ]
        result = await self._tool_loop(messages)
        self._save_execution(prompt, result)
        return result

    def _load_system_prompt(self) -> str:
        path = Path(self.agent_def["path"]) / "AGENTS.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    def _load_context(self) -> list[dict]:
        """加载最近记忆作为上下文"""
        texts = self.memory.load_recent(limit_tokens=self.agent_def.get("memory_max_tokens", 8000))
        return [{"role": "user", "content": t} for t in texts[:3]]

    async def _tool_loop(self, messages: list) -> dict:
        """核心: 模型调用 → 工具执行 → 结果回传 → 循环"""
        max_turns = self.agent_def.get("max_turns", 30)
        for turn in range(max_turns):
            response = await self._call_model(messages)
            tool_calls = self._extract_tool_calls(response)
            if tool_calls:
                messages.append({"role": "assistant", "content": response.get("text", ""), "tool_calls": tool_calls})
                for tc in tool_calls:
                    result = await self.tools.execute(tc["name"], tc["parameters"])
                    messages.append({"role": "tool", "tool_call_id": tc["id"], "content": json.dumps(result, ensure_ascii=False)})
            else:
                return {"text": response.get("text", ""), "turns": turn + 1, "agent": self.agent_id}
        return {"text": response.get("text", ""), "turns": max_turns, "agent": self.agent_id, "truncated": True}

    async def _call_model(self, messages: list) -> dict:
        """调用 LLM API (Anthropic-compatible via proxy)"""
        import httpx
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{self.config.api_base}/v1/messages",
                headers={"x-api-key": self.config.api_key, "anthropic-version": "2023-06-01"},
                json={
                    "model": self.agent_def.get("model", self.config.default_model),
                    "max_tokens": self.agent_def.get("max_tokens", 4096),
                    "messages": messages,
                    "tools": self.tools.as_anthropic_schema(),
                }
            )
            return resp.json()

    def _extract_tool_calls(self, response: dict) -> list:
        """从 Anthropic response 提取 tool_use blocks"""
        blocks = response.get("content", [])
        return [b for b in blocks if b.get("type") == "tool_use"]

    def _save_execution(self, prompt: str, result: dict):
        """记录执行日志"""
        log = {"agent": self.agent_id, "prompt": prompt, "result": result, "timestamp": time.time()}
        self.memory.save(f"execution_{int(time.time())}.json", json.dumps(log, ensure_ascii=False, indent=2))
