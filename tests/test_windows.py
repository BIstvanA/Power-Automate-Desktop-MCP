import sys
import pytest
from pad_mcp.models import Settings
from pad_mcp.windows import Windows
from pad_mcp.detection import installed

pytestmark = [pytest.mark.windows, pytest.mark.skipif(sys.platform != "win32", reason="Windows only")]

def test_detection():
    assert installed()["detected"], "PAD must be installed"

def test_read_only_live_tree():
    w=Windows(Settings())
    items=w.list_windows()
    if not items: pytest.skip("Open PAD first")
    w.connect(items[0]["hwnd"])
    tree=w.tree(depth=4,limit=80)
    assert tree["nodes"]
    assert tree["window"]["pid"] == items[0]["pid"]
    assert w.status()["connected"]
    assert not w.disconnect()["connected"]
