Power Automate MCP portable package

Requirements on this PC:
- Windows 10/11, same interactive user session as Power Automate Desktop
- Power Automate Desktop installed
- Codex installed
- No separate Python installation

Setup:
1. Run setup-portable.ps1 in PowerShell in this folder (Python is not required).
2. Open this folder in Codex and trust it if prompted.
3. Keep the whole PowerAutomateMCP folder together; it contains the bundled runtime.

The bundled app uses config\local.json. Its defaults keep writes and execution disabled.
Logs and optional local catalog data are stored under %LOCALAPPDATA%\PowerAutomateMCP.
