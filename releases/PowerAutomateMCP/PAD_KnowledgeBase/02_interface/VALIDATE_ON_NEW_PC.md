# Phase 02 — Validation on another PC

The KB is designed to work across PAD installations. Historical observed PAD versions are provenance metadata, never a fixed requirement.

## Procedure

1. Copy the complete portable knowledge base, excluding 01_environment/runtime and raw 10_evidence machine logs. Do not copy credentials, account names, production flow data or runtime handles.
2. On the destination Windows PC, open the Power Automate Desktop Console. For Designer checks, open a safe isolated test flow with no production-side effects.
3. From 02_interface, run in PowerShell:

    .\Test_On_New_PC.ps1

4. Inspect the returned current_pad_version and the status of each UI locator. The test only reads the environment and active UIA hierarchy; it does not click or invoke anything.
5. Where a locator is missing, ambiguous, off-screen, disabled or its interaction pattern is missing, revalidate that control only. Do not rebuild the entire knowledge base.
6. If the destination version differs from the historical versions, treat all controls as candidates needing live validation; do not reject the KB globally.
7. For an auditable local runtime result, use:

    .\Test_On_New_PC.ps1 -PersistResult

   The output is stored in 01_environment/runtime/portability_smoke_test.json. This runtime cache is not suitable for distribution.
8. Confirm separately that the test was actually run on a different computer. The script does not infer a second PC from usernames, computer names or other identifiers.

## Interpretation

- candidate_ready_after_live_selector_checks: current selector matched uniquely, is visible/enabled and exposes the required UIA interaction pattern. It is not proof of action behavior.
- targeted_revalidation_or_navigation_required: the control is not instantiated in the current state or needs targeted inspection.
- requires_targeted_window_discovery: the expected window is absent or ambiguous.
- blocked_historical_gap: the knowledge base explicitly records an unresolved area.

## Remaining Phase 02 limitations

Settings page contents and the populated action-row context menu were not fully mapped on the original PC. Keyboard shortcuts were observed from accessibility properties but never pressed. The relocation simulation is not an actual second-PC test.
