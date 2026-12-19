"""Native installed action inventory discovered from the live PAD action tree.

Discovery is distinct from verified semantic authoring and execution.
"""
import time
from .authoring import candidates, one, wait_for, fail, ADAPTERS
from .models import PadError

class NativeLibrary:
    def __init__(self, author):
        self.author=author
        self.entries={}
        self.scanned=set()
        self.source=None
        self.version=None

    def bind(self,hwnd,meta):
        source=(hwnd,meta["process_created"],meta["exe"],meta["pad_version"])
        if source != self.source:
            self.entries.clear()
            self.scanned.clear()
            self.source=source
            self.version=meta["pad_version"]

    def _tree(self, hwnd, confirm, *, navigate=False):
        root,meta,name=self.author._designer(hwnd)
        if navigate and not confirm:
            fail("CONFIRM_REQUIRED","Explicit confirmation is required to navigate native library controls.")
        if self.author._dialog(root):
            fail("DIALOG_OPEN","Close the active action dialog before inspecting the library.")
        self.bind(hwnd,meta)
        one(root,"Tree","ActionsTreeView")
        if not navigate:
            return root,one(root,"Tree","ActionsTreeView")
        self.author._focus(root)
        search=one(root,"Edit","SearchActionsSearchBox")
        if search.get_value():
            search.set_edit_text("")
            if search.get_value():
                fail("SEARCH_UNVERIFIED","Could not clear action library search.")
            time.sleep(.5)
        tree=one(root,"Tree","ActionsTreeView")
        return root,tree

    def _categories(self,tree):
        groups=[x for x in tree.children() if x.element_info.control_type=="Group" and x.element_info.name=="Actions"]
        cats=[x for g in groups for x in g.children() if x.element_info.control_type=="TreeItem"]
        if not cats:
            fail("EMPTY_LIBRARY","No native categories observed. Open the All actions tab.")
        return cats

    def list_categories(self,hwnd,confirm):
        root,tree=self._tree(hwnd,confirm,navigate=confirm)
        return [{"category_id":x.element_info.automation_id,"name":x.element_info.name} for x in self._categories(tree)]

    def scan_category(self,hwnd,category_id,confirm):
        root,tree=self._tree(hwnd,confirm,navigate=True)
        return self._scan_category(tree,category_id)

    def scan_batch(self,hwnd,category_ids,confirm):
        root,tree=self._tree(hwnd,confirm,navigate=True)
        result=[]
        for category_id in category_ids:
            item=self._scan_category(tree,category_id)
            result.append({k:v for k,v in item.items() if k!="entries"})
        return {"categories":result,"observed_total":len(self.entries),
                "scanned_category_count":len(self.scanned)}

    def _scan_category(self,tree,category_id):
        cats=[x for x in self._categories(tree) if x.element_info.automation_id==category_id]
        if len(cats)!=1:
            fail("CATEGORY_AMBIGUOUS","Exact category ID is not uniquely visible in the native library.")
        found=[]
        issues=[]
        visited=0
        def walk(node,path,depth=0):
            nonlocal visited
            visited+=1
            if depth>12 or visited>1000:
                issues.append({"path":path,"reason":"Traversal limit"})
                return
            e=node.element_info
            name,aid=e.name,e.automation_id
            try:
                state=int(node.iface_expand_collapse.CurrentExpandCollapseState)
            except Exception:
                issues.append({"path":path,"reason":"ExpandCollapse unavailable"})
                return
            if state==3:
                if not aid or not name:
                    issues.append({"path":path,"reason":"Missing leaf identity"})
                    return
                verified=any(aid==x[1] for x in ADAPTERS.values())
                found.append({"name":name,"action_id":aid,"category_id":category_id,
                    "category_path":path[:-1],"semantic_adapter":verified,
                    "status":"observed_native_leaf","pad_version":self.version})
                return
            if state not in (0,1,2):
                issues.append({"path":path,"reason":"Unknown expansion state"})
                return
            expanded=state in (1,2)
            try:
                if not expanded:
                    node.expand()
                try:
                    children=wait_for(lambda:[x for x in node.children() if x.element_info.control_type=="TreeItem"],2)
                except PadError:
                    issues.append({"path":path,"reason":"No child TreeItems observed"})
                    return
                for child in children:
                    walk(child,path+[child.element_info.name],depth+1)
            finally:
                if not expanded:
                    node.collapse()
        walk(cats[0],[cats[0].element_info.name])
        # Replace category atomically in the process-local cache.
        self.entries={k:v for k,v in self.entries.items() if v["category_id"]!=category_id}
        for item in found:
            self.entries[(category_id,tuple(item["category_path"]),item["action_id"])]=item
        if not issues:
            self.scanned.add(category_id)
        else:
            self.scanned.discard(category_id)
        return {"category_id":category_id,"observed_actions":len(found),"issues":issues,
                "complete_observed_tree":not issues,"entries":found}

    def search(self,query="",offset=0,limit=100):
        q=query.casefold()
        items=sorted((x for x in self.entries.values() if q in
            (x["name"]+" "+x["action_id"]+" "+" ".join(x["category_path"])).casefold()),
            key=lambda x:(x["category_path"],x["name"],x["action_id"]))
        return {"total":len(items),"offset":offset,"entries":items[offset:offset+limit],
                "next_offset":offset+limit if offset+limit<len(items) else None,
                "scanned_category_count":len(self.scanned),
                "note":"Session cache; native UI leaves only. Cloud connectors, licensing, hidden or virtualized entries and semantic field coverage are not inferred."}
