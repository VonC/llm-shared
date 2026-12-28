@echo off
setlocal DisableDelayedExpansion
set "_release_pre="
set "_release_gate="
if "%~1"=="post" goto gate_status
if not "%~1"=="pre" goto launch
REM Only pre calls a file in the caller's scope, so only it looks at the caller's expansion mode.
endlocal
set "release_handoff_mode=0"
if "!!"=="" set "release_handoff_mode=1"
setlocal DisableDelayedExpansion
set "_release_pre=1"
goto launch
:gate_status
REM The post of an ordinary build ends with the status of its gate, the last argument, even when no engine can run.
REM The post of a release, named by the option or by its handoff, always ends with the engine's status.
if defined release_transaction goto launch
set "_release_gate=1"
:gate_word
if "%~1"=="" goto launch
set "_release_word=%~1"
if "%_release_word:~0,13%"=="--transaction" goto gate_of_release
set "_release_gate=1"
for %%S in (0 2 3) do if "%_release_word%"=="%%S" set "_release_gate=%%S"
shift /1
goto gate_word
:gate_of_release
set "_release_gate="
:launch
REM An inherited variable of this name would hide every status below.
set "ERRORLEVEL="
set "_release_out_dir="
REM Self-locate without inherited tooling variables or a directory change.
for %%R in ("%~dp0..") do set "_release_root=%%~fR"
set "_release_status=2"
set "_release_error=missing or unreadable runtime record"
set "_release_cp="
for /f "delims=" %%C in ('"%SystemRoot%\System32\chcp.com" ^<nul 2^>nul') do set "_release_cp=%%C"
:codepage_tail
set "_release_tail="
for /f "tokens=1,* delims=:" %%A in ("%_release_cp%") do set "_release_tail=%%B"
if not defined _release_tail goto codepage_digits
set "_release_cp=%_release_tail%"
goto codepage_tail
:codepage_digits
for /f "tokens=*" %%C in ("%_release_cp%") do set "_release_cp=%%C"
REM Retain leading digits even when localized output ends with punctuation.
set "_release_digits="
:codepage_next
if not defined _release_cp goto codepage_done
for %%D in (0 1 2 3 4 5 6 7 8 9) do if "%_release_cp:~0,1%"=="%%D" goto codepage_digit
:codepage_done
set "_release_cp=%_release_digits%"
goto codepage_ready
:codepage_digit
set "_release_digits=%_release_digits%%_release_cp:~0,1%"
set "_release_cp=%_release_cp:~1%"
goto codepage_next
:codepage_ready
REM An existing UTF-8 console needs no redundant codepage child process.
if not "%_release_cp%"=="65001" "%SystemRoot%\System32\chcp.com" 65001 <nul >nul 2>&1
REM Read the setup record as data with delayed expansion disabled.
set "_release_version="
set "_release_environment="
set "_release_extra="
if not exist "%_release_root%\venvs\release-runtime.v1.txt" goto runtime_error
for /f "usebackq delims=" %%L in ("%_release_root%\venvs\release-runtime.v1.txt") do (
    if not defined _release_version (
        set "_release_version=%%L"
    ) else if not defined _release_environment (
        set "_release_environment=%%L"
    ) else (
        set "_release_extra=%%L"
    )
)
set "_release_error=invalid runtime record version or length"
if defined _release_extra goto runtime_error
REM Expand record data after cmd parses operators; never reparse it in a pipe.
setlocal EnableDelayedExpansion
if not "!_release_version!"=="1" goto invalid_version
endlocal
set "_release_error=invalid runtime environment path"
setlocal EnableDelayedExpansion
if not "!_release_environment:~0,6!"=="venvs/" goto invalid_environment
set "_release_safe=!_release_environment:"=!"
set "_release_safe=!_release_safe:\=!"
set "_release_safe=!_release_safe::=!"
set "_release_safe=!_release_safe:..=!"
if not "!_release_safe!"=="!_release_environment!" goto invalid_environment
endlocal
set "_release_error=missing designated runtime interpreter"
if not exist "%_release_root%\%_release_environment%\Scripts\python.exe" goto runtime_error
if defined _release_pre goto handoff_engine
"%_release_root%\%_release_environment%\Scripts\python.exe" -I -X utf8 "%_release_root%\tools\release_workflow\bootstrap.py" --entry-kind explicit-batch -- %*
:engine_status
set "_release_status=%ERRORLEVEL%"
if "%_release_status%"=="0" goto cleanup
if "%_release_status%"=="1" goto cleanup
if "%_release_status%"=="2" goto cleanup
if "%_release_status%"=="3" goto cleanup
>&2 echo Release operation exited with native status %_release_status%; returning 1.
set "_release_status=1"
goto cleanup
:handoff_engine
REM The engine's one stdout line goes to a private file; stderr and stdin stay on the console.
set "_release_error=no private directory can be made under TEMP"
for %%N in (1 2 3 4 5) do if not defined _release_out_dir call :new_directory
if not defined _release_out_dir goto runtime_error
set "_release_out=%_release_out_dir%\handoff.txt"
"%_release_root%\%_release_environment%\Scripts\python.exe" -I -X utf8 "%_release_root%\tools\release_workflow\bootstrap.py" --entry-kind explicit-batch -- %* > "%_release_out%" && goto handoff_read
goto engine_status
:new_directory
if not defined TEMP exit /b 1
set "_release_out_dir=%TEMP%\release-pre-%RANDOM%%RANDOM%%RANDOM%"
md "%_release_out_dir%" >nul 2>&1 || set "_release_out_dir="
exit /b 0
:handoff_read
REM Number the lines first: a plain read would skip a blank line and one that starts with a semicolon.
set "_release_handoff="
set "_release_id="
set "_release_line="
set "_release_extra="
"%SystemRoot%\System32\findstr.exe" /n "^" "%_release_out%" > "%_release_out%.lines" 2>nul || goto handoff_refused
"%SystemRoot%\System32\findstr.exe" /r /c:"^1:.*\\a\.release-handoff\.[0123456789abcdefT-][0123456789abcdefT-]*\.bat$" "%_release_out%.lines" >nul 2>&1 || goto handoff_refused
for /f "usebackq delims=" %%L in ("%_release_out%.lines") do if defined _release_line (set "_release_extra=1") else set "_release_line=%%L"
if not defined _release_line goto handoff_refused
if defined _release_extra goto handoff_refused
set "_release_handoff=%_release_line:~2%"
if not exist "%_release_handoff%" goto handoff_refused
if exist "%_release_handoff%\" goto handoff_refused
REM The id has 32 characters: a date, T, a time, a hyphen and 16 hexadecimal digits, or hexadecimal digits only.
for %%F in ("%_release_handoff%") do set "_release_name=%%~nxF"
set "_release_id=%_release_name:~18,-4%"
if "%_release_id:~31,1%"=="" goto handoff_refused
if not "%_release_id:~32%"=="" goto handoff_refused
set "_release_stamp=0"
set "_release_hex=%_release_id%"
if not "%_release_id:~8,1%%_release_id:~15,1%"=="T-" goto handoff_id_parts
set "_release_stamp=%_release_id:~0,8%%_release_id:~9,6%"
set "_release_hex=%_release_id:~16%"
:handoff_id_parts
for /f "delims=0123456789" %%I in ("%_release_stamp%") do goto handoff_refused
for /f "delims=0123456789abcdef" %%I in ("%_release_hex%") do goto handoff_refused
rd /s /q "%_release_out_dir%" >nul 2>&1
REM A caller with delayed expansion reads a caret and an exclamation mark once more.
if "%release_handoff_mode%"=="0" goto handoff_ready
if "%_release_handoff:!=%"=="%_release_handoff%" goto handoff_ready
set "_release_handoff=%_release_handoff:^=^^%"
set "_release_handoff=%_release_handoff:!=^!%"
:handoff_ready
endlocal & set "release_handoff_path=%_release_handoff%" & set "release_handoff_expected=%_release_id%" & set "release_handoff_codepage=%_release_cp%"
set "release_handoff_id="
call "%%release_handoff_path%%"
setlocal DisableDelayedExpansion
set "_release_pre=1"
set "_release_out_dir="
set "_release_cp=%release_handoff_codepage%"
set "_release_status=0"
if "%release_handoff_id%"=="%release_handoff_expected%" goto cleanup
:handoff_refused
>&2 echo The handoff of this build is missing, incomplete or not the expected one, so the build stops before its gate.
>&2 echo If a release is named above, it is still pending: once this build has ended, recover it with crel.
set "_release_status=1"
goto cleanup
:handoff_exit
if defined _release_out_dir rd /s /q "%_release_out_dir%" >nul 2>&1
endlocal & set "release_handoff_mode=" & set "release_handoff_path=" & set "release_handoff_expected=" & set "release_handoff_codepage=" & exit /b %_release_status%
:invalid_version
:invalid_environment
endlocal
:runtime_error
>&2 echo Release readiness failed: %_release_error%. Run this checkout's setup.
:cleanup
if defined _release_cp "%SystemRoot%\System32\chcp.com" %_release_cp% >nul 2>&1
if defined _release_pre goto handoff_exit
if not defined _release_gate goto finish
if "%_release_gate%"=="0" if not "%_release_status%"=="0" set "_release_gate=1"
if not "%_release_gate%"=="%_release_status%" >&2 echo The post of this build ended with status %_release_status%; with its gate, the build ends with status %_release_gate%.
set "_release_status=%_release_gate%"
:finish
endlocal & exit /b %_release_status%
