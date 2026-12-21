"""Regression cases for virtualized native PAD flow canvases."""
from types import SimpleNamespace
from pad_mcp.authoring import Authoring
from pad_mcp.models import Settings


class FakeRow:
    def __init__(self, number):
        self.number = number
        self.element_info = SimpleNamespace(control_type="ListItem", name=f"row {number}", runtime_id=(number,))
        self.selected = False

    def descendants(self, control_type=None):
        return [SimpleNamespace(element_info=SimpleNamespace(
            automation_id="ProgramItemTemplateActionTitle", name=f"Action {self.number}"))]

    def select(self):
        self.selected = True

    def is_selected(self):
        return self.selected


class FakeScroll:
    def __init__(self, canvas):
        self.canvas = canvas
        self.position = 0

    @property
    def CurrentVerticalScrollPercent(self):
        return self.position * 100 / max(1, len(self.canvas.all_rows) - self.canvas.page_size)

    def SetScrollPercent(self, horizontal, vertical):
        if vertical >= 0:
            limit = len(self.canvas.all_rows) - self.canvas.page_size
            self.position = round(vertical * limit / 100)

    def Scroll(self, horizontal, vertical):
        if (horizontal, vertical) != (2, 4):
            raise ValueError("This canvas only supports small vertical scrolling.")
        limit = len(self.canvas.all_rows) - self.canvas.page_size
        self.position = min(limit, self.position + 1)


class FakeCanvas:
    def __init__(self, size=20, page=5):
        self.all_rows = [FakeRow(n) for n in range(1, size + 1)]
        self.page_size = page
        self.iface_scroll = FakeScroll(self)

    def children(self):
        i = self.iface_scroll.position
        return self.all_rows[i:i + self.page_size]


def test_virtualized_inventory_collects_all_rows_and_restores_scroll():
    author = Authoring(None, Settings())
    canvas = FakeCanvas(20, 5)
    canvas.iface_scroll.position = 7
    items = author._canvas_inventory(canvas, 20)
    assert [r["action"] for r in items] == [f"Action {i}" for i in range(1, 21)]
    assert canvas.iface_scroll.position == 7


def test_select_virtualized_row_uses_global_index_not_viewport_offset():
    author = Authoring(None, Settings())
    canvas = FakeCanvas(20, 5)
    items = author._canvas_inventory(canvas, 20)
    state = {"actions": items, "complete_single_subflow": True}
    author.select_canvas_action(canvas, state, 17)
    assert canvas.all_rows[16].selected
    assert sum(x.selected for x in canvas.all_rows) == 1
