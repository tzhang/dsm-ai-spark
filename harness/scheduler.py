"""定时调度 · 替换 CronCreate · 读取 loop_registry.md"""
import asyncio
import time
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .config import Config

class AgentScheduler:
    def __init__(self, config: Config):
        self.config = config
        self.scheduler = AsyncIOScheduler()
        self.registry_path = config.loop_registry_path

    def start(self):
        """加载注册表 → 注册 cron 任务 → 启动"""
        if not self.registry_path.exists():
            return
        entries = self._parse_registry()
        from .runner import AgentRunner
        for entry in entries:
            self.scheduler.add_job(
                func=AgentRunner(entry["agent"], self.config).run,
                trigger="cron", **self._to_cron_kwargs(entry["cron"]),
                args=[entry["action"]],
                id=entry["id"],
                replace_existing=True,
            )
        self.scheduler.start()

    def _parse_registry(self) -> list[dict]:
        """解析 loop_registry.md → cron 条目列表"""
        return []

    def _to_cron_kwargs(self, expr: str) -> dict:
        parts = expr.split()
        return {"minute": parts[0], "hour": parts[1], "day": parts[2], "month": parts[3], "day_of_week": parts[4]}

    def status(self) -> list:
        return [{"id": j.id, "next": str(j.next_run_time)} for j in self.scheduler.get_jobs()]
