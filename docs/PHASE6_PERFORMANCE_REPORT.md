# Phase 6 performance report

Run `python -m scripts.benchmark_phase6` from the checkout. This harness never
launches PAD or modifies a flow. Measurements from Windows 11 / Python 3.12.5:

| Measurement | Result |
|---|---:|
| Registered tool count | 62 |
| JSON tool schemas (SDK model serialization) | 58,491 bytes at initial measurement |
| Warm KB search median / p95 (30 samples) | 1.491 / 1.915 ms |
| Warm exact catalog resolution median / p95 (30 samples) | 0.656 / 0.735 ms |
| Previous full 200-adapter action array | 62,864 bytes |
| Default 20-adapter action array | 6,104 bytes |
| Action-array payload reduction | 90.29% |

Payload comparison applies identical row serialization to all rows versus the
first page; it excludes envelope metadata. It is not a measured reduction in
end-to-end native latency or token consumption. Schema size can change when
descriptions/contracts change. No before/after KB speed improvement is claimed.

Worker diagnostics now expose aggregate queue wait, caller-observed elapsed
time and call count. Timed-out work can continue in the native thread; observed
elapsed time does not measure its eventual completion. Native traversal,
dialog, persistence and external-model performance remain unmeasured.
