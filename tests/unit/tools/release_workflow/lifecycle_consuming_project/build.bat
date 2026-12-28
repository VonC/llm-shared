@echo off
REM The representative consuming build of v0.14.0 build-release-lifecycle (Step 10).
REM It runs in a command processor of its own, checks its arguments as text before any line
REM repeats them, then calls pre, the project's gate and post in the order of the contract.
if defined _release_owner_root if "%_release_owner_root%"=="%~dp0" goto release_owner
setlocal DisableDelayedExpansion
set "ERRORLEVEL="

REM ---- The arguments, checked as text: one complete line without & | < > ^ % or !
setlocal EnableExtensions DisableDelayedExpansion
set "_release_args_dir="
for %%N in (1 2 3 4 5) do if not defined _release_args_dir call :new_directory
if not defined _release_args_dir goto release_arguments_refused
set "_release_args_file=%_release_args_dir%\args.txt"
set "prompt=#"
(
  for %%a in (1) do (
    echo on
    for %%b in (1) do rem [%*]#
  )
) > "%_release_args_file%" 2>nul
@echo off
"%SystemRoot%\System32\findstr.exe" /r /c:"^#rem \[[^&|<>^%%!]*\]# *$" "%_release_args_file%" >nul 2>&1 && goto release_text_checked
goto release_arguments_refused

:new_directory
if not defined TEMP exit /b 1
set "_release_args_dir=%TEMP%\release-args-%RANDOM%%RANDOM%%RANDOM%"
md "%_release_args_dir%" >nul 2>&1 || set "_release_args_dir="
exit /b 0

:release_text_checked
set "_release_rest=%*"
if not defined _release_rest goto release_arguments_checked
setlocal EnableDelayedExpansion
REM Pairs of quotes group words; a quote left alone, or one after a backslash, would not.
set "_release_after=!_release_rest:\"=!"
if not "!_release_after!"=="!_release_rest!" goto release_quotes_refused
set "_release_odd="
:release_next_quote
set "_release_after=!_release_rest:*"=!"
if "!_release_after!"=="!_release_rest!" goto release_quotes_counted
if defined _release_odd (set "_release_odd=") else set "_release_odd=1"
set "_release_rest=!_release_after!"
if defined _release_rest goto release_next_quote
:release_quotes_counted
if defined _release_odd goto release_quotes_refused
endlocal
:release_arguments_checked
rd /s /q "%_release_args_dir%" >nul 2>&1
endlocal

REM ---- The owner: one command processor for this build, which ends with it
set "_release_owner_root=%~dp0"
set _release_owner_self="%~f0"
set "_release_owner_args=%*"
if not defined _release_owner_args set "_release_owner_args= "
"%SystemRoot%\System32\cmd.exe" /d /v:on /s /c "!_release_owner_self! !_release_owner_args!"
exit /b %ERRORLEVEL%

:release_quotes_refused
endlocal
:release_arguments_refused
if defined _release_args_dir rd /s /q "%_release_args_dir%" >nul 2>&1
>&2 echo The build arguments cannot be passed on unchanged: use pairs of quotes, and none of the characters ^& ^| ^< ^> ^^ %% and the exclamation mark.
exit /b 2

:release_owner
setlocal DisableDelayedExpansion
set "_release_owner_root="
set "_release_owner_self="
set "_release_owner_args="
set "release_build_root=%~dp0"
set "project_root=%release_build_root:~0,-1%"
if exist "%project_root%\senv.bat" call <nul "%%project_root%%\senv.bat"

REM ---- The tooling: the sibling checkout, then the one LLM_SHARED_DIR names
set "release_tooling="
if exist "%project_root%\..\llm-shared\bin\release_workflow.bat" set "release_tooling=%project_root%\..\llm-shared"
if not defined release_tooling if exist "%LLM_SHARED_DIR%\bin\release_workflow.bat" set "release_tooling=%LLM_SHARED_DIR%"
if not defined release_tooling goto tooling_missing

REM The root travels in a variable: a batch argument cannot hold every character of a path.
pushd "%release_tooling%\bin"
call .\release_workflow.bat pre --project-root-env release_build_root %*
set "pre_status=%ERRORLEVEL%"
popd
if not "%pre_status%"=="0" exit /b %pre_status%
if "%release_snapshot_done%"=="1" exit /b 0
call :gate
pushd "%release_tooling%\bin"
call .\release_workflow.bat post --project-root-env release_build_root %build_status%
set "post_status=%ERRORLEVEL%"
popd
exit /b %post_status%

REM ---- The project's gate: one forced failure seeds the last-failed cache, then the failed test alone runs again
:gate
echo Build of version %project_version%
pushd "%project_root%"
set "PYTEST_DUMMY_FAIL=1"
"%gate_python%" -m pytest --no-header --no-cov --color=no -q tests\test_dummy.py >nul
set "PYTEST_DUMMY_FAIL="
"%gate_python%" -m pytest --no-header --last-failed --lfnf=none --no-cov --color=no -q %build_params%
set "build_status=%ERRORLEVEL%"
popd
REM 5 means that no test failed last, so there was nothing to run again.
if "%build_status%"=="5" set "build_status=0"
if defined build_must_fail if "%build_status%"=="0" set "build_status=1"
exit /b 0

REM ---- Without the tooling: an ordinary build only, with its own status
:tooling_missing
>&2 echo warning: no llm-shared tooling beside %project_root% or in LLM_SHARED_DIR: this build prepares no release.
set "project_version="
set "build_params="
set "build_must_fail="
:tooling_missing_word
if [%1]==[] goto tooling_missing_build
set "build_word=%~1"
if "%build_word%"=="rel" goto tooling_missing_refused
if "%build_word%"=="snap" goto tooling_missing_refused
if "%build_word:~0,9%"=="rel_title" goto tooling_missing_refused
if "%build_word%"=="prj_error" (set "build_must_fail=fail") else set "build_params=%build_params% "%~1""
shift
goto tooling_missing_word
:tooling_missing_build
for /f "usebackq" %%V in ("%project_root%\version.txt") do if not defined project_version set "project_version=%%V"
call :gate
exit /b %build_status%
:tooling_missing_refused
>&2 echo %build_word% needs the llm-shared tooling; nothing was changed.
exit /b 2
