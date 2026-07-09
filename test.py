#!/usr/bin/env python3
"""dsm-ai-spark 全链路测试 · Ollama + Qwen"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from harness.config import Config
from harness.runner import AgentRunner
from harness.tools import ToolRegistry

async def test_ollama_connection():
    """测试 Ollama 是否在运行"""
    import httpx
    try:
        async with httpx.AsyncClient(timeout=5) as c:
            r = await c.get("http://localhost:11434/api/tags")
            data = r.json()
            models = [m["name"] for m in data.get("models", [])]
            print(f"✅ Ollama 连接成功 · 模型: {', '.join(models[:5])}")
            return True
    except Exception as e:
        print(f"❌ Ollama 连接失败: {e}")
        return False

async def test_tool_registry():
    """测试工具注册表"""
    tr = ToolRegistry(["Read", "Write", "Edit", "Bash", "WebSearch", "WebFetch"])
    schemas = tr.as_openai_schema()
    print(f"✅ 工具注册: {len(tr._tools)} 个工具, {len(schemas)} 个 schema")
    for s in schemas:
        print(f"   - {s['function']['name']}: {s['function']['description'][:30]}...")

async def test_tool_execute():
    """测试工具执行"""
    tr = ToolRegistry(["Read", "Bash"])
    r = await tr.execute("Bash", {"command": "echo hello spark"})
    print(f"✅ Bash 工具: {r.get('stdout','').strip()}")
    r = await tr.execute("Read", {"file_path": "README.md"})
    print(f"✅ Read 工具: {r.get('lines', 0)} 行")

async def test_agent_runner():
    """测试 Agent 执行 · 最简单调用"""
    config = Config()
    config.api_base = "http://localhost:11434"
    config.default_model = "qwen3:14b"
    # 创建一个最小 agent (不依赖外部 AGENTS.md)
    config.agent_registry["test"] = {
        "id": "test", "path": "/tmp",
        "model": "qwen3:14b",
        "tools": ["Read", "Bash"],
        "memory_max_tokens": 500,
    }
    runner = AgentRunner("test", config)
    runner._load_system_prompt = lambda: "You are a helpful banking AI assistant. Be concise."
    result = await runner.run("回复: 德胜门支行AI大脑核心架构包含几个Agent? (一句话回答)")
    text = result.get("text", "")
    turns = result.get("turns", 0)
    print(f"✅ Agent 执行: {turns} turns · 回复 {len(text)} 字符")
    print(f"   {text[:200]}")

async def main():
    print("=" * 60)
    print("dsm-ai-spark 全链路测试 · Ollama + Qwen")
    print("=" * 60)
    if not await test_ollama_connection():
        print("\n请先启动 Ollama: ollama serve")
        return
    print()
    await test_tool_registry()
    print()
    await test_tool_execute()
    print()
    await test_agent_runner()
    print()
    print("=" * 60)
    print("✅ 全链路测试完成")

if __name__ == "__main__":
    asyncio.run(main())
