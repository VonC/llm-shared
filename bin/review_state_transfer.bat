@echo off
setlocal EnableExtensions DisableDelayedExpansion
REM Windows-native transfer: the script needs Git and robocopy, not Python.
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0..\tools\review_state_transfer.ps1" %*
exit /b %ERRORLEVEL%
