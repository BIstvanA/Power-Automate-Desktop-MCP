import asyncio
from types import SimpleNamespace
import pytest
from pad_mcp import authoring as a
from pad_mcp.library import NativeLibrary

@pytest.mark.parametrize("version", [None, "2.30.0.1", a.TESTED_VERSION, "3.1.0.5"])
def test_profile(monkeypatch, version):
    monkeypatch.setattr(a, "file_version", lambda path: version)
    meta = dict(exe="PAD.Designer.exe", process_name="PAD.Designer.exe",
                title=a.TITLE+"Example", process_created=1)
    root = SimpleNamespace(descendants=lambda control_type: [])
    author = a.Authoring(SimpleNamespace(window=lambda hwnd: (root,meta)),
                         SimpleNamespace(can_write=lambda *args: True))
    profile = author.compatibility(1)
    assert profile["pad_version"] == version
    assert (profile["mode"] == "tested") == (version == a.TESTED_VERSION)
    assert not profile["controls"]["inventory"]["unique"]
    with pytest.raises(a.PadError) as err:
        author._designer(1,True,False)
    assert err.value.code == "CONFIRM_REQUIRED"
    with pytest.raises(a.PadError):
        a.one(root,"Button","Save")
    lib = NativeLibrary(author)
    lib.bind(1,dict(meta,pad_version=version))
    lib.entries["id"] = {}
    lib.bind(1,dict(meta,pad_version="4.0.0.0"))
    assert not lib.entries

def test_actual_version(monkeypatch):
    import server
    async def call(*args):
        return {"ok":True,"data":{"process_candidates":[
            {"process_name":"PAD.Designer.exe","file_version":"3.0.0.1"}]}}
    monkeypatch.setattr(server.worker,"call",call)
    assert asyncio.run(server.pad_list_authoring_actions())["pad_version"]=="3.0.0.1"
