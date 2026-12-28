@echo off
setlocal DisableDelayedExpansion
set "ERRORLEVEL="
set "_release_cp="
set "_release_build="
set "_release_out_dir="
set "_release_project="
REM The words after build go to the project's build.bat, so they are checked as text before any line repeats them.
if "%~1"=="build" goto build_words
:launch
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
if defined _release_build goto build_engine
"%_release_root%\%_release_environment%\Scripts\python.exe" -I -X utf8 "%_release_root%\tools\release_workflow\bootstrap.py" --entry-kind alias-batch -- %*
:engine_status
set "_release_status=%ERRORLEVEL%"
if "%_release_status%"=="0" goto cleanup
if "%_release_status%"=="1" goto cleanup
if "%_release_status%"=="2" goto cleanup
if "%_release_status%"=="3" goto cleanup
>&2 echo Release operation exited with native status %_release_status%; returning 1.
set "_release_status=1"
goto cleanup

REM ---- The words of a build: one complete line without & | < > ^ % or !, and quotes in pairs
:build_words
setlocal EnableExtensions DisableDelayedExpansion
set "_release_new="
for %%N in (1 2 3 4 5) do if not defined _release_new call :new_directory release-args
set "_release_args_dir=%_release_new%"
if not defined _release_args_dir goto build_words_refused
set "_release_args_file=%_release_args_dir%\args.txt"
set "prompt=#"
(
  for %%a in (1) do (
    echo on
    for %%b in (1) do rem [%*]#
  )
) > "%_release_args_file%" 2>nul
@echo off
"%SystemRoot%\System32\findstr.exe" /r /c:"^#rem \[build[^&|<>^%%!]*\]# *$" "%_release_args_file%" >nul 2>&1 && goto build_text_checked
goto build_words_refused
:build_text_checked
set "_release_rest=%*"
setlocal EnableDelayedExpansion
set "_release_after=!_release_rest:\"=!"
if not "!_release_after!"=="!_release_rest!" goto build_quotes_refused
set "_release_odd="
:build_next_quote
set "_release_after=!_release_rest:*"=!"
if "!_release_after!"=="!_release_rest!" goto build_quotes_counted
if defined _release_odd (set "_release_odd=") else set "_release_odd=1"
set "_release_rest=!_release_after!"
if defined _release_rest goto build_next_quote
:build_quotes_counted
if defined _release_odd goto build_quotes_refused
endlocal
rd /s /q "%_release_args_dir%" >nul 2>&1
endlocal
set "_release_rest=%*"
set "_release_rest=%_release_rest:~5%"
set "_release_build=1"
goto launch
:build_quotes_refused
endlocal
:build_words_refused
if defined _release_args_dir rd /s /q "%_release_args_dir%" >nul 2>&1
endlocal
>&2 echo The build arguments cannot be passed on unchanged: use pairs of quotes, and none of the characters ^& ^| ^< ^> ^^ %% and the exclamation mark.
set "_release_status=2"
goto cleanup

REM ---- A fresh directory: md fails on an existing name, which is then dropped
:new_directory
if not defined TEMP exit /b 1
set "_release_new=%TEMP%\%~1-%RANDOM%%RANDOM%%RANDOM%"
md "%_release_new%" >nul 2>&1 || set "_release_new="
exit /b 0

REM ---- The project of the build: the engine prints one root, read from a private file as the handoff path is
:build_engine
set "_release_error=no private directory can be made under TEMP"
set "_release_new="
for %%N in (1 2 3 4 5) do if not defined _release_new call :new_directory release-root
set "_release_out_dir=%_release_new%"
if not defined _release_out_dir goto runtime_error
set "_release_out=%_release_out_dir%\root.txt"
"%_release_root%\%_release_environment%\Scripts\python.exe" -I -X utf8 "%_release_root%\tools\release_workflow\bootstrap.py" --entry-kind alias-batch -- build > "%_release_out%" && goto build_root
goto engine_status
:build_root
set "_release_line="
set "_release_extra="
"%SystemRoot%\System32\findstr.exe" /n "^" "%_release_out%" > "%_release_out%.lines" 2>nul || goto build_root_refused
"%SystemRoot%\System32\findstr.exe" /r /c:"^1:[A-Za-z]:\\.*" /c:"^1:\\\\.*" "%_release_out%.lines" >nul 2>&1 || goto build_root_refused
for /f "usebackq delims=" %%L in ("%_release_out%.lines") do if defined _release_line (set "_release_extra=1") else set "_release_line=%%L"
if not defined _release_line goto build_root_refused
if defined _release_extra goto build_root_refused
set "_release_project=%_release_line:~2%"
if not exist "%_release_project%\build.bat" goto build_root_refused
if not exist "%_release_project%\build.bat\" goto cleanup
:build_root_refused
>&2 echo The project of this build cannot be read from the engine's output, so no build runs.
set "_release_project="
set "_release_status=1"
goto cleanup
:build_start
for /f "delims==" %%V in ('set _release_') do if /i not "%%V"=="_release_project" if /i not "%%V"=="_release_rest" set "%%V="
REM Without call, which would double a caret of the path and read its percent signs again: the build ends this launcher with its own status.
set "_release_project=" & set "_release_rest=" & "%_release_project%\build.bat"%_release_rest%
:invalid_version
:invalid_environment
endlocal
:runtime_error
>&2 echo Release readiness failed: %_release_error%. Run this checkout's setup.
:cleanup
if defined _release_cp "%SystemRoot%\System32\chcp.com" %_release_cp% >nul 2>&1
if defined _release_out_dir rd /s /q "%_release_out_dir%" >nul 2>&1
if defined _release_project goto build_start
endlocal & exit /b %_release_status%
