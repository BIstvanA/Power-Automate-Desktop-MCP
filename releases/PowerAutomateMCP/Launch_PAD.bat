@echo off
setlocal
set "PAD_BATCH=%~f0"
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
"%PS%" -NoProfile -Command "if (([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {exit 42} else {exit 0}"
if "%errorlevel%"=="0" goto launch
if not "%errorlevel%"=="42" goto failed
if /i "%~1"=="standard" goto failed
"%PS%" -NoProfile -Command "$ErrorActionPreference='Stop'; (New-Object -ComObject Shell.Application).ShellExecute($env:PAD_BATCH,'standard','','open',1)"
if errorlevel 1 goto failed
exit /b 0

:launch
for %%D in ("%ProgramFiles(x86)%" "%ProgramW6432%" "%ProgramFiles%") do if exist "%%~D\Power Automate Desktop\PAD.Console.Host.exe" (
    start "" "%%~D\Power Automate Desktop\PAD.Console.Host.exe"
    if errorlevel 1 goto failed
    exit /b 0
)
"%PS%" -NoProfile -Command "$ErrorActionPreference='Stop'; $app=Get-StartApps | Where-Object { $_.AppID -like 'Microsoft.PowerAutomateDesktop_*!*' } | Select-Object -First 1; if (!$app) {throw 'Power Automate Desktop was not found.'}; Start-Process explorer.exe ('shell:AppsFolder\'+$app.AppID)"
if not errorlevel 1 exit /b 0
:failed
echo Could not launch PAD as a standard user. Check the installation and open this file from normal Windows Explorer.
pause
exit /b 1
