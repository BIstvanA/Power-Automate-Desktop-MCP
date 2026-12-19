"""Version-independent, scoped UI Automation, never private PAD file editing."""
import time
from .detection import require_windows, process_identity, is_pad, file_version
from .models import ControlRef, Selector, UIChange, PadError
from .native_text import assign_value, normalize_line_endings

# Defense in depth, NOT a sandbox. Only use writable designer windows.
SENSITIVE = ("password", "credential", "secret", "token", "api key", "api-key",
             "account", "connection")
BLOCKED = ("delete", "remove", "run", "execute", "stop", "publish", "share", "overwrite",
           "sign out", "sign in", "export", "import", "save", "close", "environment", "purchase")

def matches(node, selector: Selector):
    return all(node.get(k) == v for k, v in selector.model_dump(exclude_none=True).items())

def safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default

def clip(s, n=1024):
    return str(s or "")[:n]

class Windows:
    def __init__(self, settings):
        self.settings = settings
        self.connected = None

    def list_windows(self):
        require_windows()
        import win32gui, win32process
        result = []
        def visit(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                identity = process_identity(pid)
                if is_pad(identity):
                    result.append({**identity, "hwnd": hwnd, "title": win32gui.GetWindowText(hwnd),
                                   "minimized": bool(win32gui.IsIconic(hwnd))})
            return True
        win32gui.EnumWindows(visit, None)
        return sorted(result, key=lambda x: x["hwnd"])

    def window(self, hwnd=None):
        require_windows()
        import win32gui, win32process
        from pywinauto import Desktop
        if hwnd is None:
            if not self.connected:
                raise PadError("NOT_CONNECTED", "Call pad_list_windows then pad_connect with the selected PAD handle.")
            hwnd = self.connected["hwnd"]
        if not win32gui.IsWindow(hwnd) or not win32gui.IsWindowVisible(hwnd):
            raise PadError("WINDOW_GONE", "PAD window no longer exists or is hidden. Reconnect.")
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        identity = process_identity(pid)
        if not is_pad(identity):
            raise PadError("NOT_PAD", "Window process is not a recognized PAD candidate.")
        meta = {**identity, "hwnd": hwnd, "title": win32gui.GetWindowText(hwnd),
                "minimized": bool(win32gui.IsIconic(hwnd))}
        if self.connected and hwnd == self.connected["hwnd"]:
            if any(meta[k] != self.connected[k] for k in ("pid", "process_created")):
                raise PadError("STALE_WINDOW", "Window identity changed. Disconnect then reconnect.")
        return Desktop(backend="uia").window(handle=hwnd).wrapper_object(), meta

    def connect(self, hwnd):
        _, self.connected = self.window(hwnd)
        return self.connected.copy()

    def disconnect(self):
        self.connected = None
        return {"connected": False}

    def status(self):
        if self.connected is None:
            return {"connected": False}
        _, meta = self.window()
        return {"connected": True, "window": meta}

    def active(self):
        require_windows()
        import win32gui
        hwnd = win32gui.GetForegroundWindow()
        result = next((w for w in self.list_windows() if w["hwnd"] == hwnd), None)
        return {"pad_is_foreground": result is not None, "window": result}

    def record(self, w, path, meta):
        e = w.element_info
        protected = safe(lambda: bool(e.element.CurrentIsPassword), True)
        name = "[protected]" if protected else clip(safe(lambda: e.name, ""))
        aid = "" if protected else clip(safe(lambda: e.automation_id, ""))
        kind = clip(safe(lambda: e.control_type, ""), 128)
        runtime = safe(lambda: [int(x) for x in e.element.GetRuntimeId()], [])
        rect = safe(w.rectangle)
        pid = safe(lambda: int(e.process_id))
        node = {"name": name, "automation_id": aid, "control_type": kind, "path": path,
                "enabled": safe(w.is_enabled), "visible": safe(w.is_visible),
                "protected": protected, "element_pid": pid,
                "rectangle": [rect.left, rect.top, rect.right, rect.bottom] if rect else None,
                "ref": None}
        if runtime and not protected and pid == meta["pid"]:
            node["ref"] = ControlRef(hwnd=meta["hwnd"], pid=meta["pid"], process_created=meta["process_created"],
                path=path, runtime_id=runtime, name=name, automation_id=aid, control_type=kind).model_dump()
        return node

    def walk(self, root, meta, base=None, depth=None, limit=None):
        base = [] if base is None else base
        depth = self.settings.max_tree_depth if depth is None else min(depth, self.settings.max_tree_depth)
        limit = self.settings.max_tree_nodes if limit is None else min(limit, self.settings.max_tree_nodes)
        # Iterative bounded traversal. A virtualized or collapsed pane may hide additional controls.
        stack, nodes, reasons = [(root, base, 0)], [], set()
        while stack and len(nodes) < limit:
            w, path, level = stack.pop()
            nodes.append(self.record(w, path, meta))
            kids = safe(w.children)
            if kids is None:
                reasons.add("children_unavailable")
                continue
            if level >= depth or len(path) >= 32:
                if kids:
                    reasons.add("depth_limit" if level >= depth else "path_limit")
                continue
            remaining = max(0, limit - len(nodes) - len(stack))
            if len(kids) > remaining:
                reasons.add("node_limit")
            stack.extend((child, path + [idx], level + 1) for idx, child in reversed(list(enumerate(kids[:remaining]))))
        if stack:
            reasons.add("node_limit")
        return {"window": meta, "nodes": nodes, "incomplete": bool(reasons),
                "reasons": sorted(reasons), "limits": {"nodes": limit, "depth": depth},
                "note": "Bounded live UIA view only; hidden or virtualized nodes may be absent. No control values read."}

    def tree(self, hwnd=None, depth=None, limit=None):
        root, meta = self.window(hwnd)
        return self.walk(root, meta, depth=depth, limit=limit)

    def resolve(self, ref: ControlRef):
        root, meta = self.window(ref.hwnd)
        if (meta["pid"], meta["process_created"]) != (ref.pid, ref.process_created):
            raise PadError("STALE_REF", "Process identity changed; get a fresh UIA tree.")
        w = root
        try:
            for i in ref.path:
                w = w.children()[i]
        except (IndexError, TypeError):
            raise PadError("STALE_REF", "Control path changed; get a fresh UIA tree.") from None
        node = self.record(w, ref.path, meta)
        if node["ref"] != ref.model_dump():
            raise PadError("STALE_REF", "Control identity changed; get a fresh UIA tree.")
        return w, meta, node

    def inspect(self, ref):
        return self.resolve(ref)[2]

    def subtree(self, ref, depth=None, limit=None):
        w, meta, _ = self.resolve(ref)
        return self.walk(w, meta, base=ref.path, depth=depth, limit=limit)

    def find(self, selector, hwnd=None):
        tree = self.tree(hwnd)
        return {"matches": [n for n in tree["nodes"] if matches(n, selector)],
                "incomplete": tree["incomplete"], "note": "Zero results are not proof of absence."}

    def flow_metadata(self, hwnd=None):
        _, meta = self.window(hwnd)
        return {"window": meta, "file_version": file_version(meta["exe"]), "flow_id": None,
                "dirty_state": None, "note": "Window-level metadata only, not a PAD flow ID or unsaved-state check."}

    def observe_items(self, ref, kinds, depth=None, limit=None):
        tree = self.subtree(ref, depth, limit)
        entries = [n for n in tree["nodes"][1:] if n["control_type"] in kinds and n["name"] and not n["protected"]]
        return {"window": tree["window"], "items": entries, "truncated": tree["incomplete"],
                "complete": False, "note": "Caller identifies the relevant pane; these are visible UIA candidate items, not a complete native inventory."}

    def effect_state(self, hwnd, effect):
        result = self.find(effect.selector, hwnd)
        if result["matches"]:
            return True
        return None if result["incomplete"] else False

    def authorize(self, meta, node, change):
        if not self.settings.can_write(meta["title"], meta["process_name"]):
            raise PadError("WRITE_DISABLED", "Enable local writes for the exact designer title prefix only.")
        if not change.confirm:
            raise PadError("CONFIRM_REQUIRED", "Review the dry run and explicitly confirm before changing PAD.")
        if not (node["name"] or node["automation_id"]):
            raise PadError("UNKNOWN_CONTROL", "Cannot activate an unidentified control.")
        labels=(node["name"] + " " + node["automation_id"]).casefold()
        if change.operation == "set_text":
            if node["control_type"] != "Edit":
                raise PadError("NOT_EDIT", "Only native Edit controls are supported for set_text.")
            if any(s in labels for s in SENSITIVE):
                raise PadError("MANUAL_ONLY", "Credential, secret, token, account, and connection fields are manual only.")
        elif any(s in labels for s in (*BLOCKED,*SENSITIVE)):
            raise PadError("MANUAL_ONLY", "Potentially destructive, save, execution, or account operation is manual only.")
        if not node["enabled"] or not node["visible"] or node["protected"]:
            raise PadError("UNSAFE_CONTROL", "Control is unavailable or protected.")
        if not self.connected or self.connected["hwnd"] != meta["hwnd"]:
            raise PadError("NOT_CONNECTED", "Connect to the intended designer window before writing.")

    def foreground(self, hwnd):
        import win32gui
        if win32gui.GetForegroundWindow() != hwnd or win32gui.IsIconic(hwnd):
            raise PadError("NOT_FOREGROUND", "Manually bring the exact connected PAD window to the foreground.")

    @staticmethod
    def _not_obscured(control, hwnd):
        import win32gui, win32con
        rect=control.rectangle()
        center=((rect.left+rect.right)//2,(rect.top+rect.bottom)//2)
        hit=win32gui.WindowFromPoint(center)
        if not hit or win32gui.GetAncestor(hit,win32con.GA_ROOT)!=hwnd:
            raise PadError("OBSCURED","Target is not inside the foreground PAD window.")

    def apply(self, change: UIChange, before_write=None):
        w, meta, node = self.resolve(change.target)
        if change.dry_run:
            return {"dry_run": True, "performed": False, "operation": change.operation, "target": node,
                    "local_write_policy_allows_window": self.settings.can_write(meta["title"], meta["process_name"])}
        self.authorize(meta, node, change)
        self.foreground(meta["hwnd"])
        if change.expected and change.operation != "set_text":
            before = self.effect_state(meta["hwnd"], change.expected)
            wanted = change.expected.state == "present"
            if before is None or before == wanted:
                raise PadError("UNPROVABLE_EFFECT", "Postcondition already holds or bounded tree cannot establish its starting state. No write performed.")
        # Refresh the exact native control immediately before acting.
        w, meta, node = self.resolve(change.target)
        self.authorize(meta, node, change)
        self.foreground(meta["hwnd"])
        op = change.operation
        if op == "set_text":
            if not w.is_visible() or not w.is_enabled():
                raise PadError("UNSAFE_CONTROL", "Control is unavailable or protected.")
            try:
                pattern=w.iface_value
                current=pattern.CurrentValue
                if bool(pattern.CurrentIsReadOnly):
                    raise PadError("FIELD_READ_ONLY","Native ValuePattern is read-only.")
            except PadError:
                raise
            except Exception as exc:
                raise PadError("VALUE_PATTERN_UNAVAILABLE","Native ValuePattern is unavailable.") from exc
            if isinstance(current,str) and normalize_line_endings(current)==normalize_line_endings(change.text):
                return {"performed":False,"verified_ui_effect":True,"operation":op,
                        "note":"Requested text was already present; no mutation or evidence invalidation occurred."}
            if change.expected:
                before=self.effect_state(meta["hwnd"],change.expected)
                wanted=change.expected.state=="present"
                if before is None or before==wanted:
                    raise PadError("UNPROVABLE_EFFECT","Postcondition already holds or bounded tree cannot establish its starting state. No write performed.")
            self._not_obscured(w,meta["hwnd"])
            if before_write:
                before_write()
            assign_value(w,change.text)
            verified = True
        elif op == "invoke":
            if before_write:
                before_write()
            w.invoke()
            verified = False
        elif op == "expand":
            try:
                _=w.iface_expand_collapse.CurrentExpandCollapseState
            except Exception as exc:
                raise PadError("PATTERN_UNAVAILABLE","ExpandCollapse pattern is unavailable.") from exc
            if before_write:
                before_write()
            w.expand()
            verified = safe(lambda: int(w.iface_expand_collapse.CurrentExpandCollapseState)) == 1
        elif op == "collapse":
            try:
                _=w.iface_expand_collapse.CurrentExpandCollapseState
            except Exception as exc:
                raise PadError("PATTERN_UNAVAILABLE","ExpandCollapse pattern is unavailable.") from exc
            if before_write:
                before_write()
            w.collapse()
            verified = safe(lambda: int(w.iface_expand_collapse.CurrentExpandCollapseState)) == 0
        elif op == "select":
            try:
                _=w.iface_selection_item.CurrentIsSelected
            except Exception as exc:
                raise PadError("PATTERN_UNAVAILABLE","SelectionItem pattern is unavailable.") from exc
            if before_write:
                before_write()
            w.select()
            verified = safe(lambda: bool(w.iface_selection_item.CurrentIsSelected)) is True
        else:
            # Fallback only to the live UIA control, never arbitrary coordinates.
            self._not_obscured(w,meta["hwnd"])
            if before_write:
                before_write()
            {"double_click": w.double_click_input, "right_click": w.right_click_input,
             "click": w.click_input}[op]()
            verified = False
        if change.expected:
            wanted = change.expected.state == "present"
            for _ in range(5):
                if self.effect_state(meta["hwnd"], change.expected) is wanted:
                    if op in {"invoke", "click", "double_click", "right_click"}:
                        verified = True
                    break
                time.sleep(0.2)
            else:
                verified = False
        return {"performed": True, "verified_ui_effect": verified, "operation": op,
                "note": "A verified UI effect is not semantic PAD validation. If unverified, inspect before retrying."}

    def screenshot(self, hwnd=None):
        if not self.settings.screenshots_enabled:
            raise PadError("SCREENSHOTS_DISABLED", "Screenshots are disabled in local settings.")
        _, meta = self.window(hwnd)
        self.foreground(meta["hwnd"])
        import win32gui
        from PIL import Image, ImageGrab
        from io import BytesIO
        left, top, right, bottom = win32gui.GetWindowRect(meta["hwnd"])
        width, height = right-left, bottom-top
        if width <= 0 or height <= 0 or width * height > 25_000_000:
            raise PadError("INVALID_RECT", "Window bounds unavailable or too large.")
        try:
            import mss
        except ImportError:
            image = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True)
        else:
            with mss.mss() as sct:
                shot = sct.grab({"left": left, "top": top, "width": width, "height": height})
                image = Image.frombytes("RGB", shot.size, shot.rgb)
        self.foreground(meta["hwnd"])
        image.thumbnail((1800, 1200))
        out = BytesIO()
        image.save(out, format="PNG")
        return out.getvalue()
