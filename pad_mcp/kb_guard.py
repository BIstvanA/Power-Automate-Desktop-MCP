from pad_mcp.knowledge import KnowledgeBase

class KBGuard:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    def check(self, operation, actions=(), kind="actions", query=None):
        status = self.kb.status()
        counts = status.get("counts", {})
        needed = ("actions", "action_details") if kind == "actions" else (kind,)
        def fail(reason):
            return {"ok": False, "error": {"code": "KB_VERIFICATION_REQUIRED", "operation": operation, "message": reason}}
        if any(not isinstance(counts.get(k), int) for k in needed):
            return fail("Knowledge Base unavailable")
        evidence = []
        if actions and kind == "actions":
            from .semantic import catalog, resolve
            from .models import PadError
            try:
                records = catalog(self.kb)
                evidence = [{"action_id": resolve(records, target)["action_id"]} for target in actions]
                return {"ok": True, "kb_enforced": True, "kb_evidence": evidence}
            except PadError as exc:
                return fail(exc.message)
        for target in list(actions) if actions else ([query] if query else []):
            result = self.kb.search(str(target), kind=kind, limit=20)
            if not result.get("ok"):
                return fail("Knowledge Base search failed")
            matches = [r for r in result.get("results", []) if
                str(r.get("name") or r.get("target") or "").casefold() == str(target).casefold()
                or str(r.get("automation_id") or "").casefold() == str(target).casefold()
                or str(r.get("action_id") or "").casefold() == str(target).casefold()]
            if not matches:
                return fail("No exact documented match: " + str(target))
            record = matches[0]
            if kind == "actions":
                detail = self.kb.action(record.get("action_id", ""))
                if not detail.get("ok"):
                    return fail("Action detail unavailable: " + str(target))
                evidence.append({"action_id": record["action_id"]})
        return {"ok": True, "kb_enforced": True, "kb_evidence": evidence}
