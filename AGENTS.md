# Codex development instructions

Read README.md, docs/CAPABILITIES.md and docs/NEXT.md first. This repository targets native Windows PAD, not cloud APIs. Use official SDK stdio and real observed UIA metadata; never fabricate PAD action schemas. Test in an explicitly user-approved disposable flow. Keep writes disabled by default; do not edit production flows, execute flows, access credentials or change global configuration. Never claim success from a click alone. Do not edit undocumented PAD storage. Add verified semantic adapters incrementally, tests and capability status for each. Run python -m pytest -q after changes. Never send screenshot contents or raw control values to logs. Preserve user files and avoid broad permissions.

pad_list_console_flows is incomplete by design; pad_reopen_flow only opens an exact visible flow, never a production flow. Recovered dialogs never regain automatic execution eligibility. Verify live reopen only in an explicitly approved disposable flow. Do not overwrite the portable/ directory; it may contain user-owned flows and launch scripts.

Verified Save draft may record a DPAPI-protected semantic checkpoint, but restoring execution requires explicit confirmation, exact UI fingerprint/version and separate execution opt-in. Never silently recover execution authority, run a restored flow automatically, or treat the tool inventory as PAD action schemas. Do not modify the existing portable folder containing user flows.

