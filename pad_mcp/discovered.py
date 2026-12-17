"""Supervised authoring for observed native leaves beyond the semantic allowlist.

The real PAD dialog is the authority for fields. No inferred parameter schemas,
selector capture, credential entry, or execution of dynamically authored flows.
"""
import re
import time
from typing import Literal
from pydantic import Field, model_validator
from .models import StrictModel, PadError
from .authoring import candidates, one, wait_for, fail

class FieldBinding(StrictModel):
    automation_id: str = Field(min_length=1,max_length=512)
    name: str = Field(max_length=512)
    operation: Literal["text","choice","toggle"]
    value: str = Field(max_length=250)

    @model_validator(mode="after")
    def validate_value(self):
        if self.operation=="text" and not re.fullmatch(r"[A-Za-z0-9 .,_:;!?/=@-]{0,250}",self.value):
            raise ValueError("Text bindings support simple printable ASCII without keyboard syntax.")
        if self.operation=="toggle" and self.value not in {"on","off"}:
            raise ValueError("Toggle value must be on or off.")
        if self.operation=="choice" and not self.value:
            raise ValueError("Choose an exact nonempty native option label.")
        if re.search(r"password|credential|secret|token|api.?key",self.name+" "+self.automation_id,re.I):
            raise ValueError("Credential and secret fields are not supported.")
        return self

class DiscoveredAuthoring:
    def __init__(self,author,library):
        self.author=author
        self.library=library
        self.pending={}

    def _entry(self,category_id,action_id):
        matches=[x for x in self.library.entries.values() if x["category_id"]==category_id and x["action_id"]==action_id]
        if len(matches)!=1:
            fail("ACTION_NOT_OBSERVED","Scan the exact category in this MCP session first; action ID must be unique.")
        return matches[0]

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
            if re.search(r"password|credential|secret|token|api.?key",i.name+" "+i.automation_id,re.I):
                continue
            if i.control_type=="Button" and "Toggle" not in i.automation_id:
                continue
            entries.append({"control_type":i.control_type,"automation_id":i.automation_id,"name":i.name})
        return entries

    def inspect_dialog(self,hwnd):
        root,meta,name=self.author._designer(hwnd)
        self.author._policy(name)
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

    def begin(self,hwnd,category_id,action_id,dry_run,confirm):
        root,meta,name=self.author._designer(hwnd)
        self.library.bind(hwnd,meta)
        entry=self._entry(category_id,action_id)
        self.author._policy(name)
        state=self.author._snapshot(root,meta)
        if not state["complete_single_subflow"] or state["error_count"]!=0:
            fail("FLOW_STATE_UNVERIFIED","Require a completely observed Main subflow with no visible errors.")
        if dry_run:
            return {"dry_run":True,"entry":entry,"before_count":state["action_count"],
                    "note":"Some native actions insert immediately; a confirmed begin may change the flow."}
        self.author._designer(hwnd,True,confirm)
        if self.author._dialog(root) or hwnd in self.pending:
            fail("DIALOG_OPEN","Finish or cancel the current pending dialog first.")
        self.author._focus(root)
        if state["action_count"]:
            canvas=one(root,"List","ProgramItemsListBoxActions")
            last=[x for x in canvas.children() if x.element_info.control_type=="ListItem"][-1]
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
        # Generic additions are not eligible for automatic execution.
        self.author.created.pop(hwnd,None)
        self.author.drafts.pop(hwnd,None)
        self.author.restored.pop(hwnd,None)
        self.author.checkpoints.revoke(name)
        self.author._click(root,item,double=True)
        end=time.monotonic()+5
        while time.monotonic()<end:
            dialog=self.author._dialog(root)
            if dialog:
                if dialog.element_info.name!=entry["name"]:
                    fail("UNEXPECTED_DIALOG","Native dialog title does not match the observed action. Inspect manually.")
                self.pending[hwnd]={"entry":entry,"before":state,"dialog_hwnd":dialog.handle,
                                    "process_created":meta["process_created"]}
                return {"dialog_open":True,"entry":entry,"fields":self._fields(dialog),
                        "note":"Observed controls only; requiredness, types and defaults are not inferred. Commit or cancel in this session."}
            try:
                after=self.author._snapshot(root,meta)
                if after["action_count"]!=state["action_count"]:
                    return self._result(entry,state,after)
            except PadError:
                pass
            time.sleep(.15)
        fail("INSERT_STATE_UNKNOWN","No action dialog or verified insertion was observed. Inspect PAD before retrying.")

    def _result(self,entry,before,after):
        old=before["actions"]
        new=after["actions"]
        appended=new[len(old):] if new[:len(old)]==old else []
        verified=(after["complete_single_subflow"] and after["error_count"]==0 and
                  any(x["action"]==entry["name"] or x["native_label"]==entry["name"] for x in appended))
        return {"inserted":bool(appended),"verified_ui_sequence":bool(verified),
                "entry":entry,"after":after,
                "note":"Observed native canvas effect only; generic action behavior and runtime semantics are unverified."}

    def _pending(self,hwnd,confirm):
        record=self.pending.get(hwnd)
        if not record:
            fail("NO_PENDING_DIALOG","Begin the observed action in this MCP session first.")
        root,meta,name=self.author._designer(hwnd,True,confirm)
        if meta["process_created"]!=record["process_created"]:
            fail("STALE_DIALOG","Designer process changed.")
        dialog=self.author._dialog(root,record["entry"]["name"])
        if not dialog or dialog.handle!=record["dialog_hwnd"]:
            fail("STALE_DIALOG","The original action dialog is no longer present.")
        self.author._foreground(dialog)
        return root,meta,dialog,record

    def commit(self,hwnd,bindings,dry_run,confirm):
        if hwnd not in self.pending:
            fail("NO_PENDING_DIALOG","Begin the observed action first.")
        from .semantic import bindings_check
        evidence = bindings_check(self.author.guard.kb, self.pending[hwnd]["entry"], bindings)
        if dry_run:
            return {"kb_evidence":evidence,"dry_run":True,"binding_count":len(bindings),"entry":self.pending[hwnd]["entry"]}
        root,meta,dialog,record=self._pending(hwnd,confirm)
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
        one(dialog,"Button","ActionDialogButtonSaveButton").invoke()
        wait_for(lambda:not self.author._dialog(root),5)
        self.pending.pop(hwnd,None)
        after=self.author._snapshot(root,meta)
        return {"kb_evidence": evidence, **self._result(record["entry"],record["before"],after)}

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
