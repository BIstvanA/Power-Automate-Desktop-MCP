"""Deterministic weak-client MCP benchmark; no external model or PAD mutation is required."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import server


WORKFLOWS = (
    "display_message",
    "set_variables",
    "text_manipulation",
    "create_folder",
    "read_text_csv",
    "launch_excel",
    "read_worksheet",
    "filter_table",
    "export_results",
    "supported_if",
    "supported_loop",
    "mixed_actions",
)


async def invoke(name: str, arguments: dict) -> dict:
    return await server.mcp.call_tool(name, arguments)


async def main() -> None:
    report = []
    tools = {tool.name for tool in await server.mcp.list_tools()}
    for workflow in WORKFLOWS:
        report.append({
            "workflow": workflow,
            "profile": "simple" if not tools.intersection({
                "pad_create_flow_from_spec", "pad_add_action"
            }) else "expert",
            "classification": "harness_only",
            "native_verified": False,
            "model_benchmarked": False,
        })
    print(json.dumps({"tool_profile": sorted(tools),
                      "tool_count": len(tools), "workflows": report},
                     indent=2, ensure_ascii=True))


if __name__ == "__main__":
    asyncio.run(main())
