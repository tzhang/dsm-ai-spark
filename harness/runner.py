"""Agent 执行引擎 · Ollama OpenAI-compatible tool loop"""
from pathlib import Path
import time, json, asyncio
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
        return f"You are {self.agent_id}, a banking AI agent."

    def _load_context(self) -> list[dict]:
        texts = self.memory.load_recent(limit_tokens=self.agent_def.get("memory_max_tokens", 8000))
        return [{"role": "assistant", "content": t} for t in texts[:2]]

    async def _tool_loop(self, messages: list) -> dict:
        """Ollama tool loop: 模型调用 → 工具执行 → 结果回传"""
        max_turns = self.agent_def.get("max_turns", 30)
        model = self.agent_def.get("model", self.config.default_model)
        tools = self.tools.as_openai_schema()

        for turn in range(max_turns):
            response = await self._call_ollama(messages, model, tools)
            msg = response.get("message", {})
            tool_calls = msg.get("tool_calls", [])

            if tool_calls:
                messages.append(msg)
                for tc in tool_calls:
                    func = tc.get("function", {})
                    result = await self.tools.execute(func.get("name", ""), json.loads(func.get("arguments", "{}")))
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.get("id", ""),
                        "content": json.dumps(result, ensure_ascii=False)
                    })
            else:
                return {
                    "text": msg.get("content", ""),
                    "turns": turn + 1,
                    "agent": self.agent_id,
                    "model": model
                }

        return {
            "text": msg.get("content", ""),
            "turns": max_turns,
            "agent": self.agent_id,
            "model": model,
            "truncated": True
        }

    async def _call_ollama(self, messages: list, model: str, tools: list) -> dict:
        """Ollama /api/chat (OpenAI-compatible)"""
        import httpx
        body = {"model": model, "messages": messages, "stream": False}
        if tools:
            body["tools"] = tools
        async with httpx.AsyncClient(timeout=300) as client:
            resp = await client.post(f"{self.config.api_base}/api/chat", json=body)
            resp.raise_for_status()
            return resp.json()

    def _save_execution(self, prompt: str, result: dict):
        log = {"agent": self.agent_id, "prompt": prompt, "result": result,
               "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
        self.memory.save(f"exec_{time.strftime('%Y%m%d_%H%M%S')}.json",
                        json.dumps(log, ensure_ascii=False, indent=2))
