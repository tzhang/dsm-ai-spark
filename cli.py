"""dsm-ai-spark · 金融智能体群 CLI"""
import click
from rich.console import Console

console = Console()

@click.group()
def main():
    """dsm — 金融智能体群 · Phase 2 · Agent CLI + Harness"""

@main.command()
@click.argument("agent_id")
@click.argument("prompt")
def run(agent_id: str, prompt: str):
    """调用单个 Agent"""
    console.print(f"[bold cyan]dsm run[/] [dim]{agent_id}[/] {prompt}")

@main.command()
@click.argument("name")
def workflow(name: str):
    """执行 Workflow"""
    console.print(f"[bold cyan]dsm workflow[/] [dim]{name}[/]")

@main.command()
def chat():
    """交互式对话"""
    console.print("[bold cyan]dsm chat[/] 启动中...")

@main.command()
def serve():
    """启动 HTTP server + 后台调度"""
    console.print("[bold cyan]dsm serve[/] 启动中...")

@main.command()
@click.argument("action", type=click.Choice(["start", "stop", "status"]))
def schedule(action: str):
    """调度管理"""
    console.print(f"[bold cyan]dsm schedule[/] [dim]{action}[/]")

if __name__ == "__main__":
    main()
