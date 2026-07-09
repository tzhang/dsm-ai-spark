"""事件总线 · Dashboard ↔ Agent 管道 · 替换 watch-prompts.sh + Monitor"""
import asyncio, json, time
from pathlib import Path
from watchfiles import awatch

class EventBus:
    def __init__(self, config):
        self.config = config
        self.prompt_dir = Path(config.prompt_dir)
        self.response_dir = Path(config.response_dir)

    async def start(self):
        """启动 Dashboard → Agent → Dashboard 全管道"""
        asyncio.create_task(self._watch_prompts())

    async def _watch_prompts(self):
        """监控 prompt 目录 · 自动路由到 Agent · 写 response"""
        self.prompt_dir.mkdir(parents=True, exist_ok=True)
        self.response_dir.mkdir(parents=True, exist_ok=True)
        async for changes in awatch(self.prompt_dir):
            for change_type, path_str in changes:
                if change_type == "added" and "prompt_" in str(path_str):
                    await self._handle_prompt(Path(path_str))

    async def _handle_prompt(self, path: Path):
        """处理一个 prompt → 路由 Agent → 写 response"""
        data = json.loads(path.read_text())
        text = data.get("prompt", "")
        # 路由: 简单关键词匹配
        from .runner import AgentRunner
        agent_id = self._route(text)
        runner = AgentRunner(agent_id, self.config)
        result = await runner.run(text)
        # 写 response
        resp_id = data["id"].replace("prompt-", "response-")
        resp = {"id": data["id"], "prompt": text, "status": "done",
                "answer": result.get("text", ""), "agent": agent_id,
                "answered": time.strftime("%Y-%m-%dT%H:%M:%S")}
        (self.response_dir / f"{resp_id}.json").write_text(json.dumps(resp, ensure_ascii=False))

    def _route(self, text: str) -> str:
        """简单关键词路由 → 后续用 LLM routing"""
        keywords = {"合规": "compliance-guard", "监管": "compliance-guard", "罚单": "compliance-guard",
                    "客户": "crm-manager", "巡检": "crm-manager", "SSOT": "data-steward",
                    "审计": "data-steward", "数据": "data-steward", "待办": "branch-butler"}
        for kw, agent in keywords.items():
            if kw in text:
                return agent
        return self.config.default_agent
