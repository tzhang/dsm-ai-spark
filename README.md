# dsm-ai-spark

> 金融智能体群 · Phase 2 · **S**warming **P**rototype for **A**gent **R**untime & **K**nowledge

**后端**: Ollama + Qwen3 (本地部署,无需 API key)

## 是什么

dsm-ai-spark 是德胜门支行 AI 大脑的 Phase 2 产品化版本。Phase 1 (dsm-ai) 跑在 Claude Code CLI 上，Phase 2 用自己的 CLI + harness — 任何 Ollama 兼容模型均可驱动。

## 快速开始

```bash
# 1. 确保 Ollama 运行中 + Qwen 已拉取
ollama pull qwen3:14b

# 2. 安装
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# 3. 调用 Agent
dsm run compliance-guard "扫一下最新监管罚单"

# 4. 启动服务
dsm serve
```

## 模型配置

| 角色 | 模型 | 用途 |
|------|------|------|
| 默认Agent | `qwen3:14b` | 大多数 Agent 任务 |
| 轻量Agent | `qwen3:8b` | 合规扫描/日常巡检 |
| 深度调研 | `qwen3:32b` | 产业链分析/企业深研 |

环境变量: `OLLAMA_BASE_URL` (默认 `http://localhost:11434`), `DSM_MODEL` (默认 `qwen3:14b`)

## 架构

```
dsm (CLI)
  ├── dsm run <agent> <prompt>
  ├── dsm workflow <name>
  ├── dsm chat
  ├── dsm serve
  └── dsm schedule [start|stop|status]

Harness
  ├── AgentRunner   # Ollama /api/chat tool loop
  ├── Scheduler     # APScheduler (替换 CronCreate)
  ├── EventBus      # Dashboard ↔ Agent (替换 watch-prompts.sh)
  ├── ToolRegistry  # Read/Write/Edit/Bash/WebSearch/WebFetch/AgentCall
  ├── MCPGateway    # 14 Cue MCP (强制 data-steward)
  └── MemoryMgr     # 文件记忆 + wikilink
```
