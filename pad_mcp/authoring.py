"""Adaptive semantic PAD UIA adapters. No private storage or cloud API."""
import re
import time
from typing import Literal
from pydantic import Field, model_validator
from .models import StrictModel, PadError
from .detection import file_version
from .windows import safe
from .checkpoints import Checkpoints, snapshot_digest

from . import TESTED_VERSION

TITLE = "Power Automate | "
# Observed in the running PAD designer. Defaults are native, not guessed.
ADAPTERS = {
    "Set variable": ("Variables", "LanguageConstructs.Assign", {
        "variable": ("EditableText", "Variable"), "value": ("EditableTextBox", "Value:")}),
    "Wait": ("FlowControl", "LanguageConstructs.Wait", {"seconds": ("EditableTextBox", "Duration")}),
    "Get current date and time": ("DateTime", "DateTime.GetCurrentDateTime", {}),
    "Generate random number": ("Variables", "Variables.GenerateRandomNumber", {
        "minimum": ("EditableTextBox", "Minimum value"), "maximum": ("EditableTextBox", "Maximum value")}),
    "Display message": ("Display", "Display.ShowMessageDialog", {
        "title": ("EditableTextBox", "Message box title"), "message": ("EditableTextBox", "Message to display")}),
}

def valid_flow_name(name):
    return 1 <= len(name) <= 80 and name == name.strip() and name.isprintable()

class ActionSpec(StrictModel):
    action: Literal["Set variable", "Wait", "Get current date and time", "Generate random number", "Display message"]
    parameters: dict[str, str] = Field(default_factory=dict)
    @model_validator(mode="after")
    def check_fields(self):
        expected = set(ADAPTERS[self.action][2])
        optional = {"auto_close_seconds"} if self.action == "Display message" else set()
        keys = set(self.parameters)
        if not expected <= keys <= expected | optional:
            raise ValueError(f"Required keys: {sorted(expected)}; optional keys: {sorted(optional)}")
        for value in self.parameters.values():
            # UI typing is restricted to printable text without pywinauto key syntax.
            if not re.fullmatch(r"[A-Za-z0-9 .,_:;!?/=@%&-]{1,250}", value):
                raise ValueError("Use simple printable ASCII text (no key syntax or multiline input).")
        if self.action == "Set variable" and not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", self.parameters["variable"]):
            raise ValueError("Variable must be a simple PAD identifier.")
        if self.action == "Wait" and (not self.parameters["seconds"].isdigit() or not 1 <= int(self.parameters["seconds"]) <= 60):
            raise ValueError("Wait must be 1-60 seconds.")
        if self.action == "Display message" and "auto_close_seconds" in self.parameters:
            n=self.parameters["auto_close_seconds"]
            if not n.isdigit() or not 1 <= int(n) <= 60:
                raise ValueError("Automatic message timeout must be 1-60 seconds.")
        if self.action == "Generate random number":
            a,b = self.parameters["minimum"],self.parameters["maximum"]
            if not a.isdigit() or not b.isdigit() or not 0 <= int(a) < int(b) <= 1000000:
                raise ValueError("Require 0 <= minimum < maximum <= 1000000.")
        return self

class FlowSpec(StrictModel):
    name: str = Field(min_length=1,max_length=80)
    actions: list[ActionSpec] = Field(min_length=1,max_length=20)
    save_draft: bool = True
    @model_validator(mode="after")
    def check_name(self):
        if not valid_flow_name(self.name):
            raise ValueError("Use a printable name of up to 80 characters without surrounding whitespace.")
        return self

def fail(code, message):
    raise PadError(code,message)

def candidates(root, kind=None, aid=None, name=None):
    nodes = root.descendants(control_type=kind) if kind else root.descendants()
    return [x for x in nodes if (aid is None or x.element_info.automation_id == aid)
            and (name is None or x.element_info.name == name)]

def one(root, kind=None, aid=None, name=None):
    items = candidates(root,kind,aid,name)
    if len(items) != 1:
        fail("UI_AMBIGUOUS", f"Expected one live {kind} {aid or name}; found {len(items)}.")
    return items[0]

def wait_for(fn, timeout=7):
    end = time.monotonic()+timeout
    while time.monotonic()<end:
        result = fn()
        if result:
            return result
        time.sleep(.15)
    fail("POSTCONDITION_TIMEOUT","Expected UI state not observed. Inspect PAD before retrying.")

class Authoring:
    def __init__(self, windows, settings):
        self.windows,self.settings = windows,settings
        from .kb_guard import KBGuard
        from .knowledge import KnowledgeBase
        self.guard = KBGuard(KnowledgeBase())
        self.drafts = {}
        self.created = {}  # process lifetime only; no guessed native flow IDs
        self.restored = {}  # explicitly reauthorized after restart; still exact-window scoped
        self.checkpoints = Checkpoints()

    def compatibility(self, hwnd):
        root,meta,_ = self._designer(hwnd)
        version = meta["pad_version"]
        groups = {
            "inventory": [("List","ProgramItemsListBoxActions"), ("Text","ProgramDetailsStatusBarItem"),
                          ("TabItem","BottomPanelErrorsTab"), ("StatusBar","StatusBar")],
            "library": [("Edit","SearchActionsSearchBox"), ("Tree","ActionsTreeView")],
            "save": [("Custom","SaveDraftFlowButton")],
            "run": [("SplitButton","StartFlowButton")],
            "stop": [("Custom","StopFlowButton")],
        }
        checks = {}
        for feature, controls in groups.items():
            counts = {aid: len(candidates(root,kind,aid)) for kind,aid in controls}
            checks[feature] = {"unique": all(n == 1 for n in counts.values()), "matches": counts}
        return {"pad_version": version, "tested_version": TESTED_VERSION,
                "mode": "tested" if version == TESTED_VERSION else "adaptive",
                "controls": checks, "note": "Visible controls only. Operations recheck scope, state and exact targets."}

    def _policy(self,name):
        if not valid_flow_name(name) or not self.settings.can_write(TITLE+name,"PAD.Designer.exe"):
            fail("WRITE_DISABLED","Local write configuration must allow this designer title.")

    def _designer(self, hwnd, write=False, confirm=False):
        root,meta=self.windows.window(hwnd)
        meta = dict(meta, pad_version=file_version(meta["exe"]))
        title=meta["title"]
        if meta["process_name"].casefold()!="pad.designer.exe" or not title.startswith(TITLE):
            fail("NOT_DESIGNER","Select a PAD designer window.")
        name=title[len(TITLE):]
        if write:
            self._policy(name)
            if not confirm:
                fail("CONFIRM_REQUIRED","Explicit confirmation is required for native changes.")
        return root,meta,name

    def _focus(self, root):
        import win32gui
        root.set_focus()
        if win32gui.GetForegroundWindow()!=root.handle:
            fail("NOT_FOREGROUND","Could not bring the exact PAD window to the foreground.")

    def _foreground(self, root):
        import win32gui
        if win32gui.GetForegroundWindow()!=root.handle:
            fail("NOT_FOREGROUND","PAD lost foreground; no further input sent.")

    def _click(self, root, control, double=False):
        import win32gui, win32con
        self._foreground(root)
        if not control.is_visible() or not control.is_enabled():
            fail("CONTROL_UNAVAILABLE","Native control is not visible and enabled.")
        r=control.rectangle()
        hit=win32gui.WindowFromPoint(((r.left+r.right)//2,(r.top+r.bottom)//2))
        if not hit or win32gui.GetAncestor(hit,win32con.GA_ROOT)!=root.handle:
            fail("OBSCURED","Target is not inside the foreground PAD window.")
        (control.double_click_input if double else control.click_input)()

    def _edit(self, dialog, control, value):
        self._foreground(dialog)
        if bool(control.element_info.element.CurrentIsPassword):
            fail("PROTECTED","Password controls are not supported.")
        self._click(dialog,control)
        self._foreground(dialog)
        control.type_keys("^a"+value, with_spaces=True, pause=.005)
        if control.get_value()!=value:
            fail("FIELD_NOT_VERIFIED","Native field value did not match requested input.")

    def _dialog(self, root, name=None):
        items=candidates(root,"Window","DialogWindow")
        if name is not None:
            items=[x for x in items if x.element_info.name==name]
        if len(items)>1:
            fail("UI_AMBIGUOUS","Multiple PAD action dialogs detected.")
        return items[0] if items else None

    def _snapshot(self, root,meta):
        canvas=one(root,"List","ProgramItemsListBoxActions")
        rows=[x for x in canvas.children() if x.element_info.control_type=="ListItem"]
        details=one(root,"Text","ProgramDetailsStatusBarItem")
        labels=[x.element_info.name for x in details.children()]
        counts=[int(m.group(1)) for t in labels if (m:=re.fullmatch(r"(\d+) Actions?",t))]
        subs=[int(m.group(1)) for t in labels if (m:=re.fullmatch(r"(\d+) Subflows?",t))]
        err=one(root,"TabItem","BottomPanelErrorsTab").element_info.name
        m=re.fullmatch(r"Errors list \((\d+)\)",err)
        status=one(root,"StatusBar","StatusBar")
        states=[x.element_info.name for x in status.descendants(control_type="Text")
                if x.element_info.automation_id.startswith("Flow_status_")]
        items=[]
        for i,row in enumerate(rows):
            texts=row.descendants(control_type="Text")
            titles=[x.element_info.name for x in texts if x.element_info.automation_id in
                    ("ProgramItemTemplateFriendlyNameTextBlock","ProgramItemTemplateActionTitle")]
            items.append({"index":i+1,"action":titles[0] if len(titles)==1 else row.element_info.name,
                          "native_label":row.element_info.name,
                          "visible_details":[x.element_info.name for x in texts]})
        count=counts[0] if len(counts)==1 else None
        complete=count==len(items) and subs==[1]
        return {"hwnd":meta["hwnd"],"title":meta["title"],"actions":items,
                "action_count":count,"subflow_count":subs[0] if len(subs)==1 else None,
                "complete_single_subflow":complete,"error_count":int(m.group(1)) if m else None,
                "designer_status":states[0] if len(states)==1 else None}

    def inventory(self,hwnd):
        root,meta,_=self._designer(hwnd)
        return self._snapshot(root,meta)

    def semantic_check(self, hwnd, meta, name, state, extra=None):
        from .semantic import existing
        return existing(self, hwnd, meta, name, state, extra)

    def audit(self, hwnd):
        root, meta, name = self._designer(hwnd)
        state = self.validate(hwnd)
        try:
            state["semantic"] = self.semantic_check(hwnd, meta, name, state)
        except PadError as exc:
            state["semantic"] = {"ok": False, "error": {"code": exc.code, "message": exc.message}}
        state["passes_semantic_checks"] = state["passes_visible_checks"] and state["semantic"]["ok"]
        return state

    def validate(self,hwnd):
        state=self.inventory(hwnd)
        state["passes_visible_checks"]=state["complete_single_subflow"] and state["error_count"]==0
        state["note"]="Visible single-subflow inventory and PAD Errors list only; not runtime validation."
        return state

    def _console(self):
        consoles=[x for x in self.windows.list_windows()
                  if x["title"]=="Power Automate"
                  and x["process_name"].casefold()=="pad.console.host.exe"]
        if len(consoles)!=1:
            fail("CONSOLE_AMBIGUOUS","Require exactly one visible PAD console.")
        root,meta=self.windows.window(consoles[0]["hwnd"])
        if meta["title"]!="Power Automate" or meta["process_name"].casefold()!="pad.console.host.exe":
            fail("CONSOLE_CHANGED","PAD console identity changed.")
        return root,meta

    def _console_rows(self,root):
        grids=candidates(root,"DataGrid","MyFlowsListGrid")
        if len(grids)!=1:
            fail("FLOWS_GRID_UNAVAILABLE","Open PAD console Flows > My flows, then inspect again.")
        grid=grids[0]
        rows=[x for x in grid.children() if x.element_info.control_type=="DataItem"]
        result=[]
        for row in rows:
            names=candidates(row,"Text","FlowNameTextBox")
            if len(names)==1 and names[0].element_info.name:
                result.append((names[0].element_info.name,row,names[0]))
        return result

    def list_console_flows(self,query=""):
        root,meta=self._console()
        rows=self._console_rows(root)
        names=[name for name,_,_ in rows if query.casefold() in name.casefold()]
        return {"console_hwnd":meta["hwnd"],"visible_names":names,
                "visible_count":len(names),"complete_inventory":False,
                "note":"Only currently rendered My flows rows. Search, filters, pagination and virtualization may hide other flows. No edits."}

    def show_my_flows(self,confirm=False):
        if not confirm:
            fail("CONFIRM_REQUIRED","Explicit confirmation is required to select the PAD console Flows tab.")

        root,meta=self._console()
        hwnd=meta.get("hwnd")
        pid=meta.get("pid")
        process_created=meta.get("process_created")
        if not isinstance(hwnd,int) or hwnd<=0 or not isinstance(pid,int) or pid<=0:
            fail("CONSOLE_IDENTITY_INVALID","The PAD console HWND and PID could not be validated.")
        if not isinstance(process_created,(int,float)) or process_created<=0:
            fail("CONSOLE_IDENTITY_INVALID","The PAD console process creation time could not be validated.")

        def grid_visible(console_root):
            grids=candidates(console_root,"DataGrid","MyFlowsListGrid")
            visible=[grid for grid in grids
                     if not hasattr(grid,"is_visible") or grid.is_visible()]
            return visible

        if grid_visible(root):
            return {"console_hwnd":hwnd,"grid_visible":True}

        tabs=candidates(root,"TabItem","FlowsTab")
        if len(tabs)!=1:
            fail("UI_AMBIGUOUS","Expected exactly one visible FlowsTab control.")
        tab=tabs[0]
        if not tab.is_visible():
            fail("CONTROL_UNAVAILABLE","The FlowsTab control is not visible.")
        if not tab.is_enabled():
            fail("CONTROL_UNAVAILABLE","The FlowsTab control is not enabled.")
        tab_pid=safe(lambda:int(tab.element_info.process_id),0)
        if tab_pid!=pid:
            fail("CONTROL_PROCESS_MISMATCH","The FlowsTab control is not owned by the validated PAD console process.")

        def identity_unchanged():
            console_root,console_meta=self._console()
            if (console_meta.get("hwnd")!=hwnd
                    or console_meta.get("pid")!=pid
                    or console_meta.get("process_created")!=process_created):
                fail("CONSOLE_CHANGED","The PAD console process or window changed during navigation.")
            if console_meta.get("title")!="Power Automate":
                fail("CONSOLE_CHANGED","The PAD console title changed during navigation.")
            return console_root

        tab.iface_selection_item.Select()

        def grid_observed():
            console_root=identity_unchanged()
            grids=grid_visible(console_root)
            return grids[0] if grids else None

        wait_for(grid_observed,7)
        final_root,final_meta=self._console()
        if (final_meta.get("hwnd")!=hwnd
                or final_meta.get("pid")!=pid
                or final_meta.get("process_created")!=process_created):
            fail("CONSOLE_CHANGED","The PAD console process or window changed during navigation.")
        if not grid_visible(final_root):
            fail("POSTCONDITION_TIMEOUT","MyFlowsListGrid did not become visible.")
        return {"console_hwnd":hwnd,"grid_visible":True}

    def reopen(self,name,dry_run,confirm):
        if not valid_flow_name(name):
            fail("INVALID_FLOW_NAME","Provide a valid flow name.")
        root,meta=self._console()
        matching=[x for x in self.windows.list_windows() if x["title"]==TITLE+name
                  and x["process_name"].casefold()=="pad.designer.exe"]
        if len(matching)>1:
            fail("DESIGNER_AMBIGUOUS","More than one exact matching designer is open.")
        if matching:
            state=self.inventory(matching[0]["hwnd"])
            return {"already_open":True,"reopened":False,"verified":True,**state}
        matches=[(row,label) for label_name,row,label in self._console_rows(root) if label_name==name]
        if len(matches)!=1:
            fail("FLOW_NOT_UNIQUELY_VISIBLE","Find the exact flow in PAD console My flows (clear search/filters or scroll). No flow was created.")
        if dry_run:
            return {"dry_run":True,"name":name,"console_hwnd":meta["hwnd"],
                    "matched_visible_rows":1,"note":"Opening an existing designer only; no action editing."}
        if not confirm:
            fail("CONFIRM_REQUIRED","Explicit confirmation required to reopen an existing designer.")
        if candidates(root,"Window",name="Create a flow"):
            fail("DIALOG_OPEN","Close the console dialog before reopening.")
        self._focus(root)
        # Reacquire the row after focusing; never click a stale grid coordinate.
        matches=[(row,label) for label_name,row,label in self._console_rows(root) if label_name==name]
        if len(matches)!=1:
            fail("FLOW_NOT_UNIQUELY_VISIBLE","The exact row changed before opening.")
        row,label=matches[0]
        if not row.is_visible() or not row.is_enabled():
            fail("ROW_UNAVAILABLE","The exact flow is not visible/enabled.")
        self._click(root,label,double=True)
        def opened():
            windows=[x for x in self.windows.list_windows()
                     if x["title"]==TITLE+name and x["process_name"].casefold()=="pad.designer.exe"]
            return windows[0] if len(windows)==1 else None
        designer=wait_for(opened,15)
        self.windows.connect(designer["hwnd"])
        def ready():
            try:
                state=self.inventory(designer["hwnd"])
                return state if state["title"]==TITLE+name else None
            except Exception:
                return None
        state=wait_for(ready,15)
        # A reopened flow is not session-created. Never inherit execution provenance.
        self.created.pop(designer["hwnd"],None)
        self.drafts.pop(designer["hwnd"],None)
        self.restored.pop(designer["hwnd"],None)
        return {"already_open":False,"reopened":True,"verified":True,
                "execution_provenance_restored":False,
                "note":"Native designer title and visible Main inventory observed. Other subflows or hidden actions are not certified.",**state}

    def create(self,name,dry_run,confirm):
        if not valid_flow_name(name):
            fail("INVALID_FLOW_NAME","Use a printable name of up to 80 characters without surrounding whitespace.")
        self._policy(name)
        if dry_run:
            return {"dry_run":True,"name":name}
        if not confirm:
            fail("CONFIRM_REQUIRED","Explicit confirmation required to create a flow.")
        existing=[x for x in self.windows.list_windows() if x["title"]==TITLE+name]
        if existing:
            fail("FLOW_ALREADY_OPEN","A designer with this exact name is already open.")
        consoles=[x for x in self.windows.list_windows() if x["title"]=="Power Automate"
                  and x["process_name"].casefold()=="pad.console.host.exe"]
        if len(consoles)!=1:
            fail("CONSOLE_AMBIGUOUS","Expected exactly one Power Automate console.")
        root,meta=self.windows.window(consoles[0]["hwnd"])
        if meta["process_name"].casefold() != "pad.console.host.exe" or meta["title"] != "Power Automate":
            fail("CONSOLE_CHANGED","Reinspect the PAD console.")
        if not candidates(root,"Button",name="New flow"):
            one(root,"TabItem","HomeTab","Home")
        else:
            one(root,"Button",name="New flow")
        self._focus(root)
        if candidates(root,"Window",name="Create a flow"):
            fail("DIALOG_OPEN","Close the existing create dialog before retrying.")
        buttons=candidates(root,"Button",name="New flow")
        if not buttons:
            home=one(root,"TabItem","HomeTab","Home")
            home.select()
            wait_for(lambda:candidates(root,"Button",name="New flow"),4)
        one(root,"Button",name="New flow").invoke()
        dialog=wait_for(lambda: next(iter(candidates(root,"Window",name="Create a flow")),None),4)
        self._foreground(dialog)
        dialog=one(root,"Window",name="Create a flow")
        edit=one(dialog,"Edit",name="Flow name")
        edit.set_edit_text(name)
        if edit.get_value()!=name:
            fail("FIELD_NOT_VERIFIED","Flow name could not be verified.")
        one(dialog,"Button",name="Create").invoke()
        meta=wait_for(lambda: next((x for x in self.windows.list_windows() if x["title"]==TITLE+name),None),15)
        self.windows.connect(meta["hwnd"])
        def ready():
            r,_=self.windows.window(meta["hwnd"])
            return (candidates(r,"List","ProgramItemsListBoxActions") and
                    candidates(r,"Text","ProgramDetailsStatusBarItem") and
                    candidates(r,"TabItem","BottomPanelErrorsTab"))
        wait_for(ready,12)
        state=self.inventory(meta["hwnd"])
        if not state["complete_single_subflow"] or state["action_count"]!=0:
            fail("CREATE_UNVERIFIED","New designer opened but empty Main flow not verified.")
        self.checkpoints.revoke(name)
        self.created[meta["hwnd"]] = (meta["process_created"], [], [])
        return {"created":True,**state}

    def add(self,hwnd,spec,dry_run,confirm,expected_count=None):
        root,meta,name=self._designer(hwnd)
        self._policy(name)
        before=self._snapshot(root,meta)
        if not before["complete_single_subflow"] or before["error_count"]!=0:
            fail("FLOW_STATE_UNVERIFIED","Require a fully observed single-subflow with zero visible errors.")
        before["semantic"] = self.semantic_check(hwnd, meta, name, before, spec)
        if expected_count is not None and before["action_count"]!=expected_count:
            fail("FLOW_CHANGED","Action count changed from the expected checkpoint.")
        if dry_run:
            return {"dry_run":True,"action":spec.action,"before":before}
        self._designer(hwnd,True,confirm)
        if self._dialog(root):
            fail("DIALOG_OPEN","Close existing action dialog before inserting.")
        self._focus(root)
        self.restored.pop(hwnd,None)
        self.checkpoints.revoke(name)
        # Double-click in action library inserts after selected row. Select last row first.
        if before["action_count"]:
            canvas=one(root,"List","ProgramItemsListBoxActions")
            last=[x for x in canvas.children() if x.element_info.control_type=="ListItem"][-1]
            last.select()
            if not last.is_selected():
                fail("SELECTION_UNVERIFIED","Could not select the final flow action.")
        cat,aid,fields=ADAPTERS[spec.action]
        search=one(root,"Edit","SearchActionsSearchBox")
        search.set_edit_text(spec.action)
        if search.get_value()!=spec.action:
            fail("SEARCH_UNVERIFIED","Action search text did not match.")
        category=wait_for(lambda: next(iter(candidates(root,"TreeItem",cat)),None),4)
        if not candidates(root,"TreeItem",aid,spec.action):
            category.expand()
        item=wait_for(lambda: next(iter(candidates(root,"TreeItem",aid,spec.action)),None),4)
        item=one(root,"TreeItem",aid,spec.action)
        self._click(root,item,double=True)
        dialog=wait_for(lambda:self._dialog(root,spec.action),5)
        for key,(field_id,field_name) in fields.items():
            self._edit(dialog,one(dialog,"Edit",field_id,field_name),spec.parameters[key])
        if spec.action=="Display message" and "auto_close_seconds" in spec.parameters:
            toggle=one(dialog,"Button","BooleanArgumentTemplateToggleButton","Close message box automatically:")
            if not candidates(dialog,"Edit","EditableTextBox","Timeout"):
                self._click(dialog,toggle)
            timeout=wait_for(lambda:next(iter(candidates(dialog,"Edit","EditableTextBox","Timeout")),None),3)
            self._edit(dialog,timeout,spec.parameters["auto_close_seconds"])
        self._foreground(dialog)
        one(dialog,"Button","ActionDialogButtonSaveButton").invoke()
        wait_for(lambda:not self._dialog(root),5)
        expected=[x["action"] for x in before["actions"]]+[spec.action]
        def updated():
            state=self._snapshot(root,meta)
            return state if state["action_count"]==len(expected) else None
        after=wait_for(updated,4)
        if not after["complete_single_subflow"] or after["actions"][:-1] != before["actions"] or [x["action"] for x in after["actions"]]!=expected:
            fail("INSERT_UNVERIFIED","Native action dialog closed but expected appended action sequence was not verified.")
        if after["error_count"]!=0:
            fail("PAD_VALIDATION_ERRORS","PAD reports errors after insertion; inspect before continuing.")
        # A previously empty designer may be authored without granting run eligibility.
        previous=self.created.get(hwnd)
        if previous and previous[:2] == (meta["process_created"],before["actions"]):
            self.created[hwnd]=(meta["process_created"],after["actions"],previous[2]+[spec.model_dump()])
        else:
            self.created.pop(hwnd,None)
            prefix = self.drafts[hwnd][2] if before["actions"] else []
            self.drafts[hwnd] = (meta["process_created"], after["actions"], prefix + [spec.model_dump()])
        return {"semantic":before["semantic"],"inserted":True,"verified_ui_sequence":True,**after}

    def save(self,hwnd,dry_run,confirm):
        root,meta,name=self._designer(hwnd)
        self._policy(name)
        state=self.validate(hwnd)
        if not state["passes_visible_checks"]:
            fail("PAD_VALIDATION_ERRORS","Save requires zero visible errors and a complete single-subflow inventory.")
        state["semantic"] = self.semantic_check(hwnd, meta, name, state)
        if dry_run:
            return {"dry_run":True,**state}
        self._designer(hwnd,True,confirm)
        if self._dialog(root):
            fail("DIALOG_OPEN","Close the current action dialog first.")
        self._focus(root)
        button=one(one(root,"Custom","SaveDraftFlowButton"),"Button",name="Save draft")
        if not button.is_enabled():
            fail("SAVE_UNAVAILABLE","Native Save draft is disabled.")
        latest = self._snapshot(root, meta)
        if latest["actions"] != state["actions"] or not latest["complete_single_subflow"] or latest["error_count"] != 0:
            fail("FLOW_CHANGED", "Live inventory changed before Save.")
        button.invoke()
        def saved():
            try:
                current=self.inventory(hwnd)
            except PadError:
                return None
            return current if current["designer_status"]=="Status: Saved draft" else None
        after=wait_for(saved,15)
        if after["actions"]!=state["actions"] or after["error_count"]!=0:
            fail("SAVE_STATE_CHANGED","Draft saved but the visible sequence changed.")
        checkpoint={"stored":False,"reason":"No intact session-created semantic authoring provenance."}
        provenance=self.created.get(hwnd)
        if hwnd not in self.restored and provenance and provenance[:2]==(meta["process_created"],after["actions"]) and provenance[2]:
            try:
                checkpoint=self.checkpoints.record(name,meta["pad_version"],after["actions"],provenance[2],state["semantic"])
            except Exception:
                checkpoint={"stored":False,"reason":"Local protected checkpoint unavailable; save draft still verified."}
        return {"semantic":state["semantic"],"save_requested":True,"draft_status_verified":True,"persistence_verified":False,
                "execution_checkpoint":checkpoint,
                "note":"PAD reported Saved draft; a local protected semantic checkpoint is not proof of durable PAD persistence or authorization to execute. Never publishes.",**after}

    def revoke_for_window(self,hwnd):
        root,meta,name=self._designer(hwnd)
        self._policy(name)
        self.checkpoints.revoke(name)
        self.restored.pop(hwnd,None)
        self.created.pop(hwnd,None)
        self.drafts.pop(hwnd,None)
        return {"invalidated":True,"hwnd":hwnd,
                "note":"Previous execution evidence revoked before generic UI modification."}

    def restore_execution(self,hwnd,dry_run,confirm):
        root,meta,name=self._designer(hwnd)
        if not valid_flow_name(name):
            fail("INVALID_FLOW_NAME","Recovery requires a valid flow name.")
        if not dry_run:
            self._policy(name)
        if self._dialog(root):
            fail("DIALOG_OPEN","Finish or cancel the open action dialog before reauthorization.")
        state=self._snapshot(root,meta)
        if not state["complete_single_subflow"] or state["error_count"] != 0 or not state["actions"]:
            fail("FLOW_STATE_UNVERIFIED","Require nonempty, fully observed single-subflow and zero PAD errors.")
        if state["designer_status"] not in ("Status: Ready","Status: Saved draft"):
            fail("FLOW_NOT_READY","Designer must be ready or show saved draft before reauthorization.")
        check=self.checkpoints.inspect(name,meta["pad_version"],state["actions"])
        if not check["matches"]:
            if self.restored.pop(hwnd,None):
                self.created.pop(hwnd,None)
            return {"eligible":False,"restored":False,"dry_run":dry_run,
                    "check":check,"note":"Checkpoint conflicts with the live flow. No authorization granted."}
        if not check.get("semantic_proof"):
            fail("KB_VERIFICATION_REQUIRED", "Checkpoint predates semantic validation.")
        if dry_run:
            return {"eligible":True,"restored":False,"dry_run":True,"check":check,
                    "execution_config_enabled":self.settings.semantic_execution_enabled,
                    "note":"Explicitly confirm to reauthorize this exact verified designer in this session; execution is still separately gated."}
        if not confirm:
            fail("CONFIRM_REQUIRED","Reauthorizing a saved flow requires explicit confirmation.")
        self._designer(hwnd,True,True)
        if not self.settings.semantic_execution_enabled:
            fail("EXECUTION_DISABLED","Enable local semantic_execution_enabled only when explicitly authorized.")
        self._focus(root)
        # Refresh after foreground transition: no authorization from a stale UI snapshot.
        live=self._snapshot(root,meta)
        if (live["actions"]!=state["actions"] or live["error_count"]!=0
                or live["designer_status"] not in ("Status: Ready","Status: Saved draft")
                or not live["complete_single_subflow"]):
            fail("FLOW_CHANGED","Designer changed during reauthorization.")
        recheck=self.checkpoints.inspect(name,meta["pad_version"],live["actions"])
        if not recheck["matches"]:
            fail("CHECKPOINT_MISMATCH","Persistent checkpoint no longer matches the visible flow.")
        if any(action["action"] not in ADAPTERS for action in live["actions"]):
            fail("UNSUPPORTED_ACTION","Only the five verified semantic action adapters can regain automatic execution eligibility.")
        # Revalidate proof before exposing compatibility metadata to older clients.
        self.created.pop(hwnd, None)
        self.drafts.pop(hwnd, None)
        self.semantic_check(hwnd, meta, name, live)
        # These markers are never used as parameter evidence or as session provenance.
        self.created[hwnd] = (meta["process_created"], live["actions"], [
            {"action": row["action"], "parameters": {"auto_close_seconds":"checkpoint_verified"}
             if row["action"] == "Display message" else {}} for row in live["actions"]])
        self.restored[hwnd]={"process_created":meta["process_created"],
                             "title":meta["title"],"version":meta["pad_version"],
                             "digest":snapshot_digest(live["actions"])}
        return {"eligible":True,"restored":True,"executed":False,"check":recheck,
                "hwnd":hwnd,
                "note":"Explicit session reauthorization only. pad_run_flow still needs confirm=true and current window verification."}

    def execution_status(self,hwnd):
        root,meta,name=self._designer(hwnd)
        states=[x.element_info.name for x in root.descendants(control_type="Text")
                if x.element_info.automation_id.startswith("Flow_status_")]
        errors=candidates(root,"TabItem","BottomPanelErrorsTab")
        err=re.fullmatch(r"Errors list \((\d+)\)",errors[0].element_info.name) if len(errors)==1 else None
        return {"hwnd":hwnd,"title":meta["title"],"designer_status":states[0] if len(states)==1 else None,
                "error_count":int(err.group(1)) if err else None,
                "status_available":len(states)==1,
                "note":"Live designer status only; no durable run identity or history."}

    def read_test_outputs(self,hwnd,confirm):
        root,meta,name=self._designer(hwnd,True,confirm)
        if self._dialog(root):
            fail("DIALOG_OPEN","Close the active action dialog first.")
        self._focus(root)
        panels=candidates(root,"List","VariablesPanelFlowVariablesList")
        if not panels:
            self._click(root,one(root,"Group","VariablesSidePanelItem"))
            panels=wait_for(lambda:candidates(root,"List","VariablesPanelFlowVariablesList"),4)
        panel=one(root,"List","VariablesPanelFlowVariablesList")
        outputs={}
        for row in panel.children():
            if row.element_info.control_type!="ListItem":
                continue
            names=candidates(row,"Text","VariableTextBlock")
            if len(names)!=1 or names[0].element_info.name not in {"TestValue","CurrentDateTime","RandomNumber","ButtonPressed"}:
                continue
            values=candidates(row,"Text","VariablePreviewTextBlock")
            if len(values)==1:
                outputs[names[0].element_info.name]=values[0].element_info.name
        return {"hwnd":hwnd,"outputs":outputs,"note":"Only known disposable test variable previews are read; not a durable execution log."}

    def execution(self,hwnd,operation,dry_run,confirm):
        root,meta,name=self._designer(hwnd)
        self._policy(name)
        state=self.validate(hwnd)
        if operation == "run":
            state["semantic"] = self.semantic_check(hwnd, meta, name, state)
        if dry_run:
            return {"dry_run":True,"operation":operation,"execution_enabled":self.settings.semantic_execution_enabled,**state}
        self._designer(hwnd,True,confirm)
        if not self.settings.semantic_execution_enabled:
            fail("EXECUTION_DISABLED","Execution requires explicit local opt-in and separate authorization.")
        if self._dialog(root):
            fail("DIALOG_OPEN","Close the current action dialog first.")
        if operation=="run":
            if not state["passes_visible_checks"] or not state["action_count"] or state["designer_status"] not in ("Status: Ready","Status: Saved draft"):
                fail("RUN_NOT_READY","Require a ready, validated, nonempty designer.")
            provenance=self.created.get(hwnd)
            current_session=bool(hwnd not in self.restored and provenance and provenance[:2]==(meta["process_created"],state["actions"]))
            restored=self.restored.get(hwnd)
            recovered=bool(restored and restored["process_created"]==meta["process_created"]
                           and restored["title"]==meta["title"] and restored["version"]==meta["pad_version"]
                           and restored["digest"]==snapshot_digest(state["actions"]))
            if not (current_session or recovered):
                fail("EXECUTION_PROVENANCE","Require unchanged session-created semantic actions or a separately confirmed protected checkpoint restoration.")
            if recovered:
                check=self.checkpoints.inspect(name,meta["pad_version"],state["actions"])
                if not check["matches"]:
                    self.restored.pop(hwnd,None)
                    self.created.pop(hwnd,None)
                    fail("CHECKPOINT_MISMATCH","Current flow differs from its protected semantic checkpoint.")
            if current_session and any(x["action"]=="Display message" and "auto_close_seconds" not in x["parameters"] for x in provenance[2]):
                fail("BLOCKING_ACTION","Execution requires an explicit automatic timeout for Display message.")
            self._focus(root)
            latest=self._snapshot(root,meta)
            if (latest["actions"]!=state["actions"] or latest["error_count"]!=0
                    or latest["designer_status"] not in ("Status: Ready","Status: Saved draft")
                    or not latest["complete_single_subflow"]):
                fail("FLOW_CHANGED","Live flow changed before Run; inspect before retrying.")
            start=one(root,"SplitButton","StartFlowButton")
            if not start.is_enabled():
                fail("RUN_UNAVAILABLE","Native Run control is disabled.")
            start.invoke()
            # Acknowledgement is not proof of run identity, completion or success.
            def started():
                try:
                    current=self.execution_status(hwnd)
                except PadError:
                    return None
                status=current["designer_status"]
                return current if status and status not in ("Status: Ready","Status: Saved draft") else None
            try:
                after=wait_for(started,4)
            except PadError:
                return {"semantic":state["semantic"],"run_requested":True,"execution_verified":False,
                        "note":"Run requested but no execution state observed; inspect before retrying."}
            return {"semantic":state["semantic"],"run_requested":True,"execution_verified":True,
                    "note":"Designer execution state observed. Poll status for completion; no durable run ID.",**after}
        self._focus(root)
        if state["designer_status"] in (None,"Status: Ready"):
            fail("STOP_NOT_RUNNING","No active execution is evidenced by the designer.")
        stop=one(one(root,"Custom","StopFlowButton"),"Button",name="Stop")
        if not stop.is_enabled():
            fail("STOP_UNAVAILABLE","Native Stop is disabled.")
        stop.invoke()
        return {"stop_requested":True,"completion_verified":False,**self.inventory(hwnd)}
