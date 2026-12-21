# Phase 15 - Read-only MCP integration proposal
Status: proposal only; MCP source not modified.
1. Discover runtime PAD environment dynamically; version is metadata, not a gate.
2. Resolve intent through 11_index/SEARCH_INDEX.json and existing INTENT_INDEX.json.
3. Retrieve only matching records from unified action, conditional, selector and syntax collections.
4. Preserve verification labels; selectively inspect missing details only when authorized.
5. Require unique live UI selector matches before interaction; no flow execution without explicit authorization.
6. Exclude machine-specific caches and raw evidence from portable distribution.
Implementation and performance testing are deferred; this is not an MCP integration deployment.
