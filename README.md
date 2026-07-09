# dsm-ai-spark

> 金融智能体群 · Phase 2 · **S**warming **P**rototype for **A**gent **R**untime & **K**nowledge

## 是什么

dsm-ai-spark 是德胜门支行 AI 大脑的 **Phase 2 产品化版本**。Phase 1 (dsm-ai) 跑在 Claude Code CLI 上，14 个 Agent + 11 个 Workflow 全部依赖 Anthropic 私有运行环境。Phase 2 去掉了这个依赖 — 用自己的 CLI + harness 把整个 Agent 群跑起来。

## 架构

```
dsm (CLI)
  ├── dsm run <agent>     # 调用单个 Agent
  ├── dsm workflow <name> # 执行 Workflow
  ├── dsm chat            # 交互式对话
  ├── dsm serve           # HTTP server + 后台调度
  └── dsm schedule        # 调度管理

Harness
  ├── AgentRunner   # Agent 执行引擎 (tool loop)
  ├── Scheduler     # 定时调度 (替换 CronCreate)
  ├── EventBus      # Dashboard ↔ Agent 事件管道
  ├── MemoryMgr     # 文件记忆管理
  ├── ToolRegistry  # 工具实现
  └── MCPGateway    # MCP 路由 (强制走 data-steward)
```

## 与 Phase 1 的关系

```
dsm-ai (Phase 1 · Claude Code 原型)    dsm-ai-spark (Phase 2 · 自建 CLI)
─────────────────────────────          ─────────────────────────
AGENTS.md  ───── symlink ────→         agents/*/AGENTS.md
memory/    ───── symlink ────→         agents/*/memory/
server.py  ───── copy+enhance →        server.py
dashboard  ───── symlink ────→         dashboard/
data/SSOT  ───── shared ────→         data/SSOT
```

## 快速开始

```bash
# 安装
pip install -e .

# 调用单个 Agent
dsm run compliance-guard "扫一下最新监管罚单"

# 启动服务
dsm serve

# 交互式对话
dsm chat
```

## 构建路线

- [x] Phase 2a: CLI + AgentRunner (最小可用)
- [ ] Phase 2b: Scheduler + serve
- [ ] Phase 2c: EventBus + Dashboard 联动
