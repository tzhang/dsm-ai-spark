"""MCP 网关 · 强制路由到 data-steward · 14 Cue MCP servers"""
import httpx, json

class MCPGateway:
    """data-steward 是外部数据的唯一入口，此网关强制执行该规则"""
    MCP_SERVERS = {
        "cue_entity_data": "https://mcp.cuecue.cn/api/entity_data/mcp/",
        "cue_disclosure_cn": "https://mcp.cuecue.cn/api/disclosure_cn/mcp/",
        "cue_disclosure": "https://mcp.cuecue.cn/api/disclosure/mcp/",
        "cue_regulatory_cn": "https://mcp.cuecue.cn/api/regulatory_cn/mcp/",
        "cue_fr_fact_index": "https://mcp.cuecue.cn/api/fr_fact_index/mcp/",
        "cue_macro": "https://mcp.cuecue.cn/api/macro/mcp/",
        "cue_buyback": "https://mcp.cuecue.cn/api/buyback/mcp/",
        "cue_margin": "https://mcp.cuecue.cn/api/margin/mcp/",
        "cue_institutional": "https://mcp.cuecue.cn/api/institutional/mcp/",
        "cue_academic": "https://mcp.cuecue.cn/api/academic/mcp/",
        "cue_esop": "https://mcp.cuecue.cn/api/esop/mcp/",
        "cue_fr_footnote": "https://mcp.cuecue.cn/api/fr_footnote/mcp/",
    }

    def __init__(self, api_key: str, caller_agent: str):
        self.api_key = api_key
        self.caller = caller_agent

    async def call(self, server: str, method: str, params: dict) -> dict:
        """调用 MCP 工具 · 仅 data-steward 可调用所有 MCP"""
        if self.caller != "data-steward" and server not in self._allowed_for(self.caller):
            return {"error": f"Agent '{self.caller}' 无权直接调用 MCP server '{server}' · 请经过 data-steward"}
        url = self.MCP_SERVERS.get(server)
        if not url:
            return {"error": f"Unknown MCP server: {server}"}
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers={"Authorization": f"Bearer {self.api_key}"},
                                     json={"method": method, "params": params})
            return resp.json()

    def _allowed_for(self, agent_id: str) -> list[str]:
        return [s for s in self.MCP_SERVERS if agent_id == "data-steward"]
