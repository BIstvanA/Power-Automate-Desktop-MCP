"""Power Automate MCP build identity and compatibility evidence."""
from hashlib import sha256
import json
from pathlib import Path
import sys

_package = Path(__file__).resolve().parent
TESTED_VERSION = json.loads((_package / "compatibility.json").read_text())["tested_pad_version"]


def _source_version():
    root = _package.parent
    digest = sha256()
    for path in [root / "server.py", _package / "compatibility.json",
                 *sorted(_package.glob("*.py"), key=lambda p: p.name)]:
        digest.update(path.name.encode() + b"\\0" + path.read_text(encoding="utf-8").encode())
    return "0+src." + digest.hexdigest()[:12]


__version__ = ((_package / "build-id.txt").read_text().strip()
               if getattr(sys, "frozen", False) else _source_version())
