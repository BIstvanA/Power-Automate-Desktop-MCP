# Windows nested draft evidence

PAD 2.75.152.26342, source server via official SDK stdio. A new approved
disposable designer began with one subflow and zero actions. No execution.

The original single-row verifier rejected the two-row Loop and If results.
The updated checker verified an If inserted inside Loop and text actions at
depth two. The final visible order was Loop, If, Trim text, Change text case,
Hash text, End, End, If, Reverse text, Hash text, Change text case, End.
PAD reported zero errors. The last save returned Saved draft. The designer
closed and a different designer reopened from one exact visible row.
The complete 12-row digest including visible details matched. Execution
provenance was not restored. Hidden values and runtime results remain unknown.

## Reproduction

Use an explicitly approved MCP_Test_ flow. Review the exact live category IDs
with pad_list_native_categories. Use pad_begin_discovered_action with the KB
identity and optional one-based before_end row. Review the dry run first.
Confirm begin, inspect the fields, preview bindings, then confirm
pad_commit_discovered_action. Compare both surrounding row sequences and
the expected generated End. Review draft_sequence in pad_review_plan for
explicitly mapped Loop/If nodes from empty Main. It describes insertions,
does not apply them and cannot infer missing operators or defaults.

After pad_save_flow verifies the save, preview pad_verify_saved_draft with
hwnd and expected_name. Confirm only for the same unchanged disposable
designer. If focus or row visibility interrupts reopen, inspect windows and
preview again in the same process. resume_reopen means no second close.
Never retry a quarantined worker. A transient saving state hides the action
count. Ready can follow Saved draft. Only an existing save proof permits
the comparison. Live verification used a temporary 100-second operation
timeout. Source persistence calls now allow at least 75 seconds by default.
Set the client timeout above the server budget.
