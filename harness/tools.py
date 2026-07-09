"""工具注册表 · Read/Write/Edit/Bash/WebSearch/WebFetch/MCP + AgentCall"""
import subprocess, json, asyncio
from pathlib import Path

class ToolRegistry:
    def __init__(self, tool_names: list[str]):
        self._tools = {}
        for name in tool_names:
            if name in _IMPLEMENTATIONS:
                self._tools[name] = _IMPLEMENTATIONS[name]

    async def execute(self, name: str, params: dict) -> dict:
        impl = self._tools.get(name)
        if impl is None:
            return {"error": f"Unknown tool: {name}"}
        try:
            return await impl(params)
        except Exception as e:
            return {"error": str(e)}

    def as_openai_schema(self) -> list:
        schemas = []
        for name, impl in self._tools.items():
            s = getattr(impl, 'SCHEMA', getattr(impl, '_openai_schema', None))
            if s:
                if 'input_schema' in s:  # Anthropic format → OpenAI format
                    s = {"type":"function","function":{"name":s["name"],"description":s["description"],"parameters":s["input_schema"]}}
                schemas.append(s)
        return schemas

# ═══ 工具实现 ═══

async def _tool_read(params: dict) -> dict:
    path = Path(params["file_path"])
    if not path.exists():
        return {"error": f"File not found: {path}"}
    content = path.read_text(encoding="utf-8")
    return {"content": content, "lines": len(content.splitlines())}

async def _tool_write(params: dict) -> dict:
    path = Path(params["file_path"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(params["content"], encoding="utf-8")
    return {"ok": True, "path": str(path)}

async def _tool_edit(params: dict) -> dict:
    path = Path(params["file_path"])
    content = path.read_text(encoding="utf-8")
    old = params["old_string"]
    new = params["new_string"]
    if params.get("replace_all"):
        content = content.replace(old, new)
    else:
        content = content.replace(old, new, 1)
    path.write_text(content, encoding="utf-8")
    return {"ok": True}

async def _tool_bash(params: dict) -> dict:
    proc = await asyncio.create_subprocess_shell(
        params["command"],
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    return {"stdout": stdout.decode(), "stderr": stderr.decode(), "code": proc.returncode}

async def _tool_websearch(params: dict) -> dict:
    return {"results": [], "note": "WebSearch stub — 需配置 API"}

async def _tool_webfetch(params: dict) -> dict:
    import httpx
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(params["url"])
        return {"content": resp.text[:5000], "status": resp.status_code}

async def _tool_agent_call(params: dict) -> dict:
    """Agent 互调 · wrapper 避免循环 import"""
    agent_id = params["agent_id"]
    prompt = params["prompt"]
    from .runner import AgentRunner
    from .config import get_config
    runner = AgentRunner(agent_id, get_config())
    return await runner.run(prompt)

_IMPLEMENTATIONS = {
    "Read": _tool_read,
    "Write": _tool_write,
    "Edit": _tool_edit,
    "Bash": _tool_bash,
    "WebSearch": _tool_websearch,
    "WebFetch": _tool_webfetch,
    "AgentCall": _tool_agent_call,
}
# 注入静态 SCHEMA 用于模型 tool definition
_tool_read.SCHEMA = {"name": "Read", "description": "读取文件", "input_schema": {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}}
_tool_write.SCHEMA = {"name": "Write", "description": "写入文件", "input_schema": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}
_tool_edit.SCHEMA = {"name": "Edit", "description": "编辑文件", "input_schema": {"type": "object", "properties": {"file_path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}, "replace_all": {"type": "boolean"}}, "required": ["file_path", "old_string", "new_string"]}}
_tool_bash.SCHEMA = {"name": "Bash", "description": "执行命令", "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}
_tool_websearch.SCHEMA = {"name": "WebSearch", "description": "搜索", "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}
_tool_webfetch.SCHEMA = {"name": "WebFetch", "description": "获取网页", "input_schema": {"type": "object", "properties": {"url": {"type": "string"}, "prompt": {"type": "string"}}, "required": ["url"]}}
_tool_agent_call.SCHEMA = {"name": "AgentCall", "description": "调用另一个Agent", "input_schema": {"type": "object", "properties": {"agent_id": {"type": "string"}, "prompt": {"type": "string"}, "wait": {"type": "boolean"}}, "required": ["agent_id", "prompt"]}}
