"""文件记忆管理 · 读取/写入/wikilink解析"""
from pathlib import Path
import os, time, re

class MemoryManager:
    def __init__(self, memory_dir: Path):
        self.dir = memory_dir

    def load_recent(self, limit_tokens: int = 8000) -> list[str]:
        """加载最近7天修改的记忆文件"""
        texts = []
        cutoff = time.time() - 7 * 86400
        files = sorted(self.dir.glob("*.md"), key=os.path.getmtime, reverse=True) if self.dir.exists() else []
        for f in files[:5]:
            if f.stat().st_mtime > cutoff:
                content = f.read_text(encoding="utf-8")
                texts.append(content[:limit_tokens])
        return texts

    def save(self, filename: str, content: str):
        self.dir.mkdir(parents=True, exist_ok=True)
        (self.dir / filename).write_text(content, encoding="utf-8")

    def resolve_wikilinks(self, text: str) -> list[str]:
        """[[文档名]] → 推测文件路径"""
        links = re.findall(r'\[\[([^\]]+)\]\]', text)
        return [str(self.dir / f"{link}.md") for link in links]
