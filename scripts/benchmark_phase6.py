"""Offline reproducible benchmark. Never writes to or launches PAD.

Run from the checkout: python -m scripts.benchmark_phase6
"""
import asyncio
import json
import platform
import statistics
import sys
from time import perf_counter

import server
from pad_mcp.authoring import ADAPTERS, ADAPTER_MATURITY
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.semantic import catalog, resolve


def measure(fn, samples=30):
    values = []
    for _ in range(samples):
        started = perf_counter()
        fn()
        values.append((perf_counter() - started) * 1000)
    return {"samples": samples, "median_ms": round(statistics.median(values), 3),
            "p95_ms": round(sorted(values)[int(.95 * (samples - 1))], 3)}


async def main():
    kb = KnowledgeBase()
    tools = await server.mcp.list_tools()
    schema_bytes = len(json.dumps([t.model_dump(mode="json") for t in tools]).encode())
    # Avoid installed-version native probing in an offline benchmark.
    from pad_mcp.authoring import ACTION_IDS, ACTION_SCHEMAS
    rows = []
    for name in sorted(ADAPTERS, key=lambda value: (value.casefold(), value)):
        required, optional = ACTION_SCHEMAS[name]
        verified = ADAPTER_MATURITY[name] == "native_verified"
        rows.append({"name": name, "action_id": ACTION_IDS[name], "parameters": sorted(required),
                     "optional_parameters": sorted(optional),
                     "compatibility": "tested_schema" if verified else "catalog_resolved_native_mapping_pending",
                     "native_verification_status": "offline_schema_and_dispatch" if verified else "native_windows_pending",
                     "offline_tests": "passed" if verified else "coverage_required"})
    full_bytes = len(json.dumps(rows).encode())
    page_bytes = len(json.dumps(rows[:20]).encode())
    print(json.dumps({
        "platform": platform.platform(), "python": sys.version.split()[0],
        "tool_count": len(tools), "tool_schema_bytes": schema_bytes,
        "registry_count": len(rows), "knowledge": kb.status(),
        "warm_kb_search": measure(lambda: kb.search("Launch Excel")),
        "warm_exact_resolution": measure(lambda: resolve(catalog(kb), "LanguageConstructs.Wait")),
        "adapter_action_array_bytes": {"previous_unpaginated": full_bytes, "page_20": page_bytes,
            "reduction_percent": round(100 * (1 - page_bytes / full_bytes), 2)},
        "native_metrics": "unmeasured; requires an authorized disposable live PAD flow",
        "external_model_metrics": "unmeasured",
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
