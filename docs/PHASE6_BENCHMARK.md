# Phase 6 Benchmark Harness

Run:

```bash
PAD_MCP_PROFILE=simple python benchmarks/weak_client_harness.py
```

The harness records representative workflow identities and does not claim completion,
native verification or model success. It requires a separately implemented MCP transport
client for end-to-end protocol measurement.

Metrics to retain for real runs:

- model/scripted identity
- PAD and MCP build versions
- tool profile
- task completion and verified persistence
- tool calls and repeated no-progress calls
- response sizes
- native operations and duplicate mutations
- recovery attempts and interventions
- duration
