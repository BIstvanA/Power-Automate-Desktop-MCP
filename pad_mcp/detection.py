"""Discover PAD installations and running process identity without assuming an install path."""
import json
from pathlib import Path
import subprocess
import sys
from .models import PadError

PAD_EXES = {
    "pad.console.host.exe", "pad.designer.exe", "pad.console.exe",
    "microsoft.flow.rpa.desktop.console.exe", "microsoft.flow.rpa.desktop.designer.exe"
}

def require_windows():
    if sys.platform != "win32":
        raise PadError("WINDOWS_REQUIRED", "Use Windows Python in the interactive PAD user's session, not WSL.")

def process_identity(pid: int):
    require_windows()
    import psutil
    try:
        p = psutil.Process(pid)
        exe = p.exe()
        return {"pid": pid, "exe": exe, "process_name": Path(exe).name, "process_created": p.create_time()}
    except (psutil.Error, OSError):
        return None

def is_pad(meta):
    return bool(meta and meta["process_name"].casefold() in PAD_EXES)

def file_version(path):
    try:
        import win32api
        info = win32api.GetFileVersionInfo(path, "\\")
        return ".".join(str(x) for x in (info["FileVersionMS"] >> 16, info["FileVersionMS"] & 65535,
                                         info["FileVersionLS"] >> 16, info["FileVersionLS"] & 65535))
    except Exception:
        return None

def installed():
    require_windows()
    import winreg
    import psutil
    items, errors = [], []
    locations = [(winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY),
                 (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY),
                 (winreg.HKEY_CURRENT_USER, 0)]
    key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    for hive, flags in locations:
        try:
            with winreg.OpenKey(hive, key, 0, winreg.KEY_READ | flags) as parent:
                for i in range(winreg.QueryInfoKey(parent)[0]):
                    try:
                        with winreg.OpenKey(parent, winreg.EnumKey(parent, i)) as sub:
                            name = winreg.QueryValueEx(sub, "DisplayName")[0]
                            if name.casefold() not in ("power automate for desktop", "power automate desktop"):
                                continue
                            def query(n):
                                try: return winreg.QueryValueEx(sub, n)[0]
                                except OSError: return None
                            items.append({"source": "registry", "name": name, "version": query("DisplayVersion"),
                                          "location": query("InstallLocation")})
                    except OSError:
                        continue
        except OSError:
            errors.append("One uninstall registry view unavailable")
    try:
        command = "ConvertTo-Json -Compress -InputObject @(Get-AppxPackage Microsoft.PowerAutomateDesktop | Select-Object Name,@{n='Version';e={$_.Version.ToString()}},InstallLocation)"
        result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                                capture_output=True, timeout=8, check=True)
        for obj in json.loads(result.stdout.decode("utf-8-sig")):
            items.append({"source": "appx", "name": obj["Name"], "version": obj["Version"],
                          "location": obj["InstallLocation"]})
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError):
        errors.append("MSIX package query unavailable")
    processes = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            if (p.info.get("name") or "").casefold() in PAD_EXES:
                identity = process_identity(p.pid)
                if is_pad(identity):
                    processes.append({**identity, "file_version": file_version(identity["exe"])})
        except (psutil.Error, OSError):
            continue
    return {"detected": bool(items or processes), "install_candidates": items, "process_candidates": processes,
            "warnings": errors, "note": "Candidate executable names are not cryptographic code-signing verification."}
