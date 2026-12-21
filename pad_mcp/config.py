import json
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import sys
from .models import Settings

# In a PyInstaller build, keep editable settings beside the portable executable.
ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
# Private machine-local storage, not the OneDrive project directory.
DATA = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "PowerAutomateMCP"

def load_settings() -> Settings:
    p = ROOT / "config" / "local.json"
    return Settings.model_validate(json.loads(p.read_text(encoding="utf-8-sig"))) if p.is_file() else Settings()

def configure_logging():
    logger = logging.getLogger("pad.audit")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        try:
            path = DATA / "logs"
            path.mkdir(parents=True, exist_ok=True)
            handler = RotatingFileHandler(path / "audit.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
        except OSError:
            handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
    return logger
