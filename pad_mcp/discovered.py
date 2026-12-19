"""Supervised authoring for observed native leaves beyond the semantic allowlist.

The real PAD dialog is the authority for fields. No inferred parameter schemas,
selector capture, credential entry, or execution of dynamically authored flows.
"""
import time
from typing import Literal
from pydantic import Field, model_validator
from .models import StrictModel, PadError
from .authoring import candidates, one, wait_for, fail
from .native_text import validate_native_text

class FieldBinding(StrictModel):
    automation_id: str = Field(min_length=1,max_length=512)
    name: str = Field(max_length=512)
    operation: Literal["text","choice","toggle"]
    value: str = Field(max_length=16384)

    @model_validator(mode="after")
    def validate_value(self):
        if self.operation=="text":
            validate_native_text(self.value)
        if self.operation=="toggle" and self.value not in {"on","off"}:
            raise ValueError("Toggle value must be on or off.")
        if self.operation=="choice" and not self.value:
            raise ValueError("Choose an exact nonempty native option label.")
        import re
        if re.search(r"password|credential|secret|token|api.?key",self.name+" "+self.automation_id,re.I):
            raise ValueError("Credential and secret fields are not supported.")
        return self

PAIRED = {"LanguageConstructs.Loop": "Loop", "LanguageConstructs.If": "If"}


def inserted_rows(entry, prior, rows):
    """Compare both sides of an insertion, allowing only suffix renumbering."""
    at = entry.get("before_end", len(prior)+1) - 1
    delta = len(rows) - len(prior)
    if delta < 1 or not 0 <= at <= len(prior) or rows[:at] != prior[:at]:
        return []
    for old, new in zip(prior[at:], rows[at+delta:]):
        if {**old, "index": old["index"] + delta} != new:
            return []
    return rows[at:at+delta]


class DiscoveredAuthoring:
    def __init__(self,author,library):
        self.author=author
        self.library=library
        if self.library is not None and getattr(self.library, "author", None) is None:
            self.library.author = author
        self.pending={}

    def _entry(self,category_id,action_id):
        matches=[x for x in self.library.entries.values() if x["category_id"]==category_id and x["action_id"]==action_id]
        if len(matches)!=1:
            fail("ACTION_NOT_OBSERVED","Scan the exact category in this MCP session first; action ID must be unique.")
        return matches[0]

    def _resolve_kb_entry(self, target):
        from .semantic import catalog, resolve
        item = resolve(catalog(self.author.guard.kb), target)
        return {
            "name": item["display_name"],
            "action_id": item["pad_automation_id"],
            "kb_action_id": item["action_id"],
            "category_id": item["category_name"],
        }

    def _draft_bindings_check(self, entry, bindings):
        from .semantic import AUTO, catalog, resolve
        item = resolve(catalog(self.author.guard.kb), entry.get("kb_action_id") or entry["action_id"])
        if item["display_name"] != entry["name"]:
            fail("ACTION_IDENTITY_MISMATCH", "Native dialog differs from its Knowledge Base record.")
        known = {(field["ui_automation_id"], field["label"]): field for group in
                 ("initially_visible_fields", "initially_visible_boolean_options")
                 for field in item.get(group, [])}
        seen, enabled = set(), set()
        for binding in bindings:
            key = (binding.automation_id, binding.name)
            if key in seen:
                fail("DUPLICATE_FIELD", "Bind each exact field once.")
            seen.add(key)
            timeout_key = ("EditableTextBox", "Timeout")
            if item["display_name"] == "Display message" and key == timeout_key:
                if AUTO not in enabled or binding.operation != "text" or not binding.value.strip():
                    fail("INVALID_TIMEOUT", "A nonempty timeout requires auto-close to be enabled first.")
                continue
            field = known.get(key)
            if field is None and key == ("ActionDialogVariableEditableTextBox", ""):
                field = known.get(("ActionDialogVariableEditableTextBox",
                                   "Produced variable (label not exposed)"))
            if field is None:
                fail("UNDOCUMENTED_FIELD", "Binding does not match a documented Knowledge Base field.")
            if field.get("direction") == "output":
                import re
                if (key[0] != "ActionDialogVariableEditableTextBox"
                        or field.get("control_type") != "ControlType.Edit"
                        or binding.operation != "text"
                        or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", binding.value)):
                    fail("INVALID_OUTPUT_NAME", "Documented output fields require a simple PAD variable identifier.")
                continue
            expected = {"ControlType.Edit": "text", "ControlType.ComboBox": "choice"}.get(
                field.get("control_type"))
            if field in item.get("initially_visible_boolean_options", []):
                expected = "toggle"
            if binding.operation != expected:
                fail("UNSUPPORTED_FIELD", "Binding operation differs from the documented field control type.")
            if binding.operation == "toggle" and binding.value == "on":
                enabled.add(key)

        timeout_key = ("EditableTextBox", "Timeout")
        if item["display_name"] == "Display message" and timeout_key in seen:
            timeout = next(b for b in bindings if (b.automation_id, b.name) == timeout_key)
            if AUTO not in enabled or not timeout.value.strip():
                fail("INVALID_TIMEOUT", "A nonempty automatic timeout requires auto-close to be enabled.")
        if item["display_name"] == "Display message" and AUTO in enabled and timeout_key not in seen:
            fail("INVALID_TIMEOUT", "Specify a nonempty timeout after enabling auto-close.")
        return {"action_id": item["action_id"], "documented_binding_count": len(bindings),
                "draft_only": True, "execution_eligible": False}

    def _fields(self,dialog):
        entries=[]
        for x in dialog.descendants():
            i=x.element_info
            if i.control_type not in {"Edit","ComboBox","CheckBox","RadioButton","Button"}:
                continue
            if not x.is_visible() or not x.is_enabled() or not i.automation_id:
                continue
            try:
                if i.element.CurrentIsPassword:
                    continue
            except Exception:
                continue
            import re
            if re.search(r"password|credential|secret|token|api.?key",i.name+" "+i.automation_id,re.I):
                continue
            if i.control_type=="Button" and "Toggle" not in i.automation_id:
                continue
            entries.append({"control_type":i.control_type,"automation_id":i.automation_id,"name":i.name})
        return entries

    def inspect_dialog(self,hwnd):
        root,meta,name=self.author._designer(hwnd)
        dialogs=candidates(root,"Window","DialogWindow")
        if len(dialogs)>1:
            fail("UI_AMBIGUOUS","Multiple PAD action dialogs detected; inspect the UI manually.")
        dialog=dialogs[0] if dialogs else None
        pending=self.pending.get(hwnd)
        if not dialog:
            if pending:
                self.pending.pop(hwnd,None)
            return {"dialog_open":False,"pending_record":False,
                    "note":"No observed native action dialog. No changes were made."}
        return {"dialog_open":True,"title":dialog.element_info.name,"dialog_hwnd":dialog.handle,
                "fields":self._fields(dialog),
                "pending_record":bool(pending and pending["dialog_hwnd"]==dialog.handle
                                      and pending["process_created"]==meta["process_created"]),
                "note":"Observed fields only. No requiredness or native action schema inferred; no secrets are read."}

    def recover_dialog(self,hwnd,expected_title,dry_run,confirm):
        root,meta,name=self.author._designer(hwnd)
        self.author._policy(name)
        dialogs=candidates(root,"Window","DialogWindow")
        if len(dialogs)!=1 or dialogs[0].element_info.name!=expected_title:
            fail("DIALOG_NOT_MATCHED","Require exactly one open native dialog with the exact expected title.")
        dialog=dialogs[0]
        before=self.author._snapshot(root,meta)
        if not before["complete_single_subflow"] or before["error_count"]!=0:
            fail("FLOW_STATE_UNVERIFIED","Inspect the visible single-subflow sequence and errors before recovery.")
        current=self.pending.get(hwnd)
        if current and (current["dialog_hwnd"]!=dialog.handle or
                        current["process_created"]!=meta["process_created"]):
            fail("PENDING_CONFLICT","Existing pending dialog identity differs; inspect manually.")
        if dry_run:
            return {"dry_run":True,"title":expected_title,"fields":self._fields(dialog),
                    "before_count":before["action_count"],"pending_record":bool(current)}
        if not confirm:
            fail("CONFIRM_REQUIRED","Explicit confirmation required to attach to an existing action dialog.")
        self.author._designer(hwnd,True,True)
        self.author._focus(dialog)
        self.pending[hwnd]={"entry":{"name":expected_title,"category_id":None,
                                   "action_id":None,"recovered_from_ui":True},
                            "before":before,"dialog_hwnd":dialog.handle,
                            "process_created":meta["process_created"]}
        # Prevent any automatic run, even if a dialog was recovered after a restart.
        self.author.created.pop(hwnd,None)
        self.author.drafts.pop(hwnd,None)
        self.author.restored.pop(hwnd,None)
        self.author.checkpoints.revoke(name)
        return {"recovered":True,"title":expected_title,"fields":self._fields(dialog),
                "before_count":before["action_count"],
                "note":"Can commit/cancel observed controls, but cannot infer full action semantics or restore execution eligibility."}

    def begin(self,hwnd,category_id,action_id,dry_run,confirm,before_end=None):
        expected = self._resolve_kb_entry(action_id)
        action_id = expected["action_id"]
        if expected["category_id"] != category_id:
            if dry_run:
                return {"dry_run": True, "scan_required": True, "category_verified": False,
                        "expected_category_label": expected["category_id"],
                        "requested_category_id": category_id, "resolved_action_id": action_id}
            if not confirm:
                fail("ACTION_CATEGORY_MISMATCH", "Require a confirmed live category match.")
            self.author._designer(hwnd, True, confirm)
            categories = self.library.list_categories(hwnd, True)
            ids = [c["category_id"] for c in categories if c["name"] == expected["category_id"]]
            if ids != [category_id]:
                fail("ACTION_CATEGORY_MISMATCH", "Native category does not uniquely match the KB label.")
        cached = [x for x in self.library.entries.values()
                  if x["category_id"] == category_id and x["action_id"] == expected["action_id"]]
        cache_source = self.library.source
        cache_matches_window = bool(cache_source and cache_source[0] == hwnd)
        if len(cached) > 1:
            fail("ACTION_NOT_UNIQUE", "The action is ambiguous in the session library cache.")
        if not cached or not cache_matches_window:
            if dry_run:
                return {"dry_run":True,"scan_required":True,
                        "resolved_action_id":expected["action_id"],
                        "requested_category_id":category_id,
                        "note":"The exact Knowledge Base action is not observed in this designer's session cache. No PAD interaction occurred."}
            root,meta,name=self.author._designer(hwnd,True,confirm)
            before_scan=self.author._snapshot(root,meta)
            if not before_scan["complete_single_subflow"] or before_scan["error_count"] != 0:
                fail("FLOW_STATE_UNVERIFIED","Require a completely observed Main subflow with no visible errors.")
            scanned=self.library.scan_category(hwnd,category_id,confirm)
            if not scanned["complete_observed_tree"]:
                fail("CATEGORY_SCAN_INCOMPLETE","The exact category scan was incomplete; no action was inserted.")
            root,after_meta,name=self.author._designer(hwnd,True,confirm)
            after_scan=self.author._snapshot(root,after_meta)
            if ((meta["hwnd"],meta["pid"],meta["process_created"],meta["title"]) !=
                    (after_meta["hwnd"],after_meta["pid"],after_meta["process_created"],after_meta["title"])
                    or after_scan["actions"] != before_scan["actions"]
                    or after_scan["error_count"] != before_scan["error_count"]
                    or not after_scan["complete_single_subflow"]):
                fail("DESIGNER_CHANGED","Designer identity or flow inventory changed during native category scanning.")
            cached=[x for x in self.library.entries.values()
                    if x["category_id"]==category_id and x["action_id"]==expected["action_id"]]
            if len(cached)!=1 or cached[0]["name"]!=expected["name"]:
                fail("ACTION_NOT_OBSERVED","The requested KB action was not a unique observed native leaf.")
        else:
            root,meta,name=self.author._designer(hwnd)
            self.library.bind(hwnd,meta)
        entry={**cached[0], "kb_action_id":expected["kb_action_id"]}
        if entry["name"]!=expected["name"]:
            fail("ACTION_IDENTITY_MISMATCH","Observed native leaf name does not match its Knowledge Base record.")
        state=self.author._snapshot(root,meta)
        if before_end is not None:
            from .inspection import outline
            if (not 2 <= before_end <= len(state["actions"])
                    or state["actions"][before_end-1]["action"] != "End"
                    or outline(state)["incomplete"]):
                fail("INVALID_BOUNDARY", "Require a balanced visible block and exact End row.")
            entry["before_end"] = before_end
        if not state["complete_single_subflow"] or state["error_count"]!=0:
            fail("FLOW_STATE_UNVERIFIED","Require a completely observed Main subflow with no visible errors.")
        if dry_run:
            return {"dry_run":True,"scan_required":False,"entry":entry,"before_count":state["action_count"],
                    "note":"Some native actions insert immediately; a confirmed begin may change the flow."}
        self.author._designer(hwnd,True,confirm)
        if self.author._dialog(root) or hwnd in self.pending:
            fail("DIALOG_OPEN","Finish or cancel the current pending dialog first.")
        self.author._focus(root)
        if state["action_count"]:
            canvas=one(root,"List","ProgramItemsListBoxActions")
            last=[x for x in canvas.children() if x.element_info.control_type=="ListItem"][
                before_end-2 if before_end is not None else -1]
            last.select()
            if not last.is_selected():
                fail("SELECTION_UNVERIFIED","Could not select the final flow action.")
        search=one(root,"Edit","SearchActionsSearchBox")
        search.set_edit_text(entry["name"])
        if search.get_value()!=entry["name"]:
            fail("SEARCH_UNVERIFIED","Native search text did not match.")
        cat=wait_for(lambda:next(iter(candidates(root,"TreeItem",category_id)),None),5)
        if not candidates(root,"TreeItem",action_id,entry["name"]):
            cat.expand()
            for group_name in entry["category_path"][1:]:
                group=wait_for(lambda:next(iter(candidates(cat,"TreeItem",name=group_name)),None),3)
                group.expand()
                cat=group
        item=wait_for(lambda:next(iter(candidates(root,"TreeItem",action_id,entry["name"])),None),5)
        item=one(root,"TreeItem",action_id,entry["name"])
        if int(item.iface_expand_collapse.CurrentExpandCollapseState)!=3:
            fail("NOT_ACTION_LEAF","Observed item is no longer an action leaf.")
        self.author._click(root,item,double=True)
        end=time.monotonic()+5
        while time.monotonic()<end:
            dialog=self.author._dialog(root)
            if dialog:
                if dialog.element_info.name!=entry["name"]:
                    fail("UNEXPECTED_DIALOG","Native dialog title does not match the observed action. Inspect manually.")
                current_root,current_meta,_=self.author._designer(hwnd,True,confirm)
                if (current_meta["pid"],current_meta["process_created"],current_meta["title"]) != (
                        meta["pid"],meta["process_created"],meta["title"]):
                    fail("DESIGNER_CHANGED","Designer identity changed while opening the action dialog.")
                self.pending[hwnd]={"entry":entry,"before":state,"dialog_hwnd":dialog.handle,
                                    "process_created":meta["process_created"],"meta":meta}
                return {"dialog_open":True,"entry":entry,"fields":self._fields(dialog),
                        "note":"Observed controls only; requiredness, types and defaults are not inferred. Commit or cancel in this session."}
            try:
                after=self.author._snapshot(root,meta)
                if after["action_count"]!=state["action_count"]:
                    # The row may precede the modal. Allow the dialog time to appear.
                    if self.author._dialog(root) or time.monotonic() < end - 1:
                        continue
                    return self._result(entry,state,after,meta)
            except PadError:
                pass
            time.sleep(.15)
        if self.author._dialog(root):
            fail("INSERT_STATE_UNKNOWN","A dialog appeared late. Inspect before continuing.")
        fail("INSERT_STATE_UNKNOWN","No action dialog or verified insertion was observed. Inspect PAD before retrying.")

    def _result(self,entry,before,after,meta=None):
        old=before["actions"]
        new=after["actions"]
        appended=inserted_rows(entry,old,new)
        expected=[entry["name"]]
        if PAIRED.get(entry.get("action_id")) == entry["name"]:
            expected.append("End")
        verified=([row["action"] for row in appended] == expected
                  and after["complete_single_subflow"] and after["error_count"]==0)
        if verified and meta is not None:
            live_root,live_meta,_=self.author._designer(meta["hwnd"])
            verified=((live_meta["pid"],live_meta["process_created"],live_meta["title"]) ==
                      (meta["pid"],meta["process_created"],meta["title"])
                      and self.author._snapshot(live_root,live_meta)["actions"]==new)
            if verified:
                self.author.checkpoints.revoke(live_meta["title"][len("Power Automate | "):])
                self.author.created.pop(meta["hwnd"],None)
                self.author.drafts.pop(meta["hwnd"],None)
                self.author.restored.pop(meta["hwnd"],None)
                self.author.remember_native_draft(live_meta,after)
        return {"inserted":bool(appended),"verified_ui_sequence":bool(verified),
                "entry":entry,"after":after,
                "note":"Observed native canvas effect only; generic action behavior and runtime semantics are unverified."}

    def _pending(self,hwnd,confirm):
        record=self.pending.get(hwnd)
        if not record:
            fail("NO_PENDING_DIALOG","Begin the observed action in this MCP session first.")
        root,meta,name=self.author._designer(hwnd,True,confirm)
        expected_meta=record.get("meta",{})
        if (meta["hwnd"],meta["pid"],meta["process_created"],meta["title"]) != (
                expected_meta.get("hwnd",hwnd),expected_meta.get("pid",meta["pid"]),
                record["process_created"],expected_meta.get("title",meta["title"])):
            fail("STALE_DIALOG","Designer process changed.")
        dialog=self.author._dialog(root,record["entry"]["name"])
        if not dialog or dialog.handle!=record["dialog_hwnd"]:
            fail("STALE_DIALOG","The original action dialog is no longer present.")
        state=self.author._snapshot(root,meta)
        prior = record["before"]["actions"]
        rows = state["actions"]
        # PAD can render the pending new row before its dialog is saved.
        provisional = (not record["entry"].get("recovered_from_ui")
                       and [r["action"] for r in inserted_rows(record["entry"],prior,rows)]
                       == [record["entry"]["name"]])
        if ((rows != prior and not provisional) or
                not state["complete_single_subflow"] or state["error_count"]!=0):
            fail("FLOW_CHANGED","Flow inventory changed while the native action dialog was open.")
        self.author._foreground(dialog)
        return root,meta,dialog,record

    def _preflight(self, dialog, bindings):
        """Check all currently addressable fields before the first assignment."""
        visible = self._fields(dialog)
        kinds = {"text": {"Edit"}, "choice": {"ComboBox"}, "toggle": {"Button", "CheckBox"}}
        for binding in bindings:
            matches = [f for f in visible if (f["automation_id"], f["name"]) ==
                       (binding.automation_id, binding.name)]
            # The documented message timeout appears after its enable toggle.
            if not matches and (binding.automation_id, binding.name) == ("EditableTextBox", "Timeout"):
                if dialog.element_info.name == "Display message":
                    continue
            if len(matches) != 1 or matches[0]["control_type"] not in kinds[binding.operation]:
                fail("FIELD_AMBIGUOUS", "Expected one visible, enabled, compatible unprotected field.")

    def commit(self,hwnd,bindings,dry_run,confirm):
        if hwnd not in self.pending:
            fail("NO_PENDING_DIALOG","Begin the observed action first.")
        evidence = self._draft_bindings_check(self.pending[hwnd]["entry"], bindings)
        if dry_run:
            return {"kb_evidence":evidence,"dry_run":True,"binding_count":len(bindings),"entry":self.pending[hwnd]["entry"]}
        root,meta,dialog,record=self._pending(hwnd,confirm)
        self._preflight(dialog, bindings)
        if len({(x.automation_id,x.name) for x in bindings})!=len(bindings):
            fail("DUPLICATE_FIELD","Bind each exact field once.")
        for b in bindings:
            fields=[x for x in dialog.descendants() if x.element_info.automation_id==b.automation_id
                    and x.element_info.name==b.name and x.is_visible() and x.is_enabled()]
            if len(fields)!=1:
                fail("FIELD_AMBIGUOUS","Exact field is not uniquely visible and enabled.")
            control=fields[0]
            if control.element_info.element.CurrentIsPassword:
                fail("PROTECTED","Password fields are not supported.")
            kind=control.element_info.control_type
            if b.operation=="text" and kind=="Edit":
                self.author._edit(dialog,control,b.value)
            elif b.operation=="choice" and kind=="ComboBox":
                self.author._foreground(dialog)
                control.select(b.value)
                if control.selected_text()!=b.value:
                    fail("FIELD_NOT_VERIFIED","Native selected option did not match.")
            elif b.operation=="toggle" and kind in {"Button","CheckBox"}:
                target=int(b.value=="on")
                try:
                    state=int(control.iface_toggle.CurrentToggleState)
                    if state!=target:
                        control.toggle()
                    if int(control.iface_toggle.CurrentToggleState)!=target:
                        fail("FIELD_NOT_VERIFIED","Native toggle did not match.")
                except PadError:
                    raise
                except Exception:
                    fail("UNSUPPORTED_TOGGLE","Native toggle pattern unavailable; configure manually or cancel.")
            else:
                fail("UNSUPPORTED_FIELD","Only observed text, combo and native toggle bindings are supported.")
        self.author._foreground(dialog)
        flow_name=meta["title"][len("Power Automate | "):]
        self.author.checkpoints.revoke(flow_name)
        self.author.created.pop(hwnd,None)
        self.author.drafts.pop(hwnd,None)
        self.author.restored.pop(hwnd,None)
        one(dialog,"Button","ActionDialogButtonSaveButton").invoke()
        wait_for(lambda:not self.author._dialog(root),5)
        self.pending.pop(hwnd,None)
        after=self.author._snapshot(root,meta)
        return {"draft_validation": evidence, **self._result(record["entry"],record["before"],after,meta)}

    def cancel(self,hwnd,dry_run,confirm):
        if hwnd not in self.pending:
            fail("NO_PENDING_DIALOG","No pending action dialog in this session.")
        if dry_run:
            return {"dry_run":True,"entry":self.pending[hwnd]["entry"]}
        root,meta,dialog,record=self._pending(hwnd,confirm)
        one(dialog,"Button","ActionDialogButtonCloseButton").invoke()
        wait_for(lambda:not self.author._dialog(root),5)
        self.pending.pop(hwnd,None)
        after=self.author._snapshot(root,meta)
        return {"cancelled":True,"unchanged_visible_sequence":after["actions"]==record["before"]["actions"],"after":after}
