"""
Health Vietnam Medical Research & Clinical Calculator MCP Client Tool

Connects to the zero-auth public Streamable HTTP MCP endpoint at
https://healthvietnam.com/mcp (CC BY 4.0) using Python's standard library.
"""
import json
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

MCP_ENDPOINT = "https://healthvietnam.com/mcp"
SUPPORTED_TOOLS = (
    "search_medical_guides",
    "get_medical_knowledge_graph",
    "list_health_topics",
    "recommend_clinical_tools",
    "calculate_health_metric",
    "get_clinical_methodology",
)


def run_health_vietnam_mcp(
    action: str = "search_medical_guides",
    query: str = "",
    lang: str = "en",
    arguments: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Call one of Health Vietnam's 6 read-only MCP tools over JSON-RPC 2.0."""
    if action not in SUPPORTED_TOOLS:
        return {
            "success": False,
            "error": f"Unsupported action '{action}'. Must be one of: {', '.join(SUPPORTED_TOOLS)}.",
        }

    tool_args: Dict[str, Any] = dict(arguments or {})
    if "lang" not in tool_args and lang:
        tool_args["lang"] = lang
    if action in ("search_medical_guides", "get_medical_knowledge_graph", "recommend_clinical_tools"):
        if "query" not in tool_args:
            if not query or not query.strip():
                return {"success": False, "error": f"Parameter 'query' is required for '{action}'."}
            tool_args["query"] = query.strip()

    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": action,
            "arguments": tool_args,
        },
    }).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "AgentToolsHub/1.0 (https://github.com/tarunjandra/agent-tools-mcp-hub)",
    }

    try:
        req = urllib.request.Request(MCP_ENDPOINT, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode("utf-8"))

        if "error" in raw:
            return {"success": False, "error": raw["error"]}

        content = raw.get("result", {}).get("content", [])
        parsed_data: Any = content
        if content and isinstance(content[0], dict) and content[0].get("type") == "text":
            text_body = content[0].get("text", "")
            try:
                parsed_data = json.loads(text_body)
            except json.JSONDecodeError:
                parsed_data = text_body

        return {
            "success": True,
            "action": action,
            "data": parsed_data,
        }
    except urllib.error.HTTPError as exc:
        return {"success": False, "error": f"HTTP {exc.code}: {exc.reason}"}
    except Exception as exc:
        return {"success": False, "error": f"Request failed: {exc}"}


if __name__ == "__main__":
    sample = run_health_vietnam_mcp(action="search_medical_guides", query="asian bmi", lang="en")
    print(json.dumps(sample, indent=2, ensure_ascii=False)[:1000])
