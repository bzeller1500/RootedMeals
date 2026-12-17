@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Rooted Meals

if not exist "server.py" (
  echo Cannot find server.py next to this file.
  echo If you opened this from inside a ZIP, extract the whole folder first, then try again.
  pause
  exit /b 1
)
if not exist "images" echo Note: there is no "images" folder here, so recipe pictures will be blank.

call :find_python
if defined PY goto :run

echo.
echo Python 3.7 or newer was not found on this computer.
echo Rooted Meals needs it to run. It is free, and nothing else needs to be installed.
echo.
where winget >nul 2>&1
if errorlevel 1 goto :manual
set "ANS="
set /p ANS=Install Python automatically now? [Y/N]:
if /i not "%ANS%"=="Y" goto :manual
winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
call :find_python
if defined PY goto :run
echo.
echo Python was installed, but this window cannot see it yet.
echo Close this window and double-click "Start Rooted Meals.bat" again.
pause
exit /b 1

:manual
echo.
echo Please install Python from https://www.python.org/downloads/
echo On the first screen of the installer, tick "Add python.exe to PATH".
echo Then double-click "Start Rooted Meals.bat" again.
start "" "https://www.python.org/downloads/"
pause
exit /b 1

:run
echo Using Python: %PY%
"%PY%" server.py
echo.
echo Rooted Meals has stopped.
pause
exit /b 0

:find_python
set "PY="
call :try py -3
if defined PY exit /b 0
call :try python
if defined PY exit /b 0
call :try python3
if defined PY exit /b 0
rem A Python that was only just installed may not be on PATH yet, so add the usual install folders.
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do set "PATH=%%~fD;%PATH%"
for /d %%D in ("%ProgramFiles%\Python3*") do set "PATH=%%~fD;%PATH%"
call :try python
exit /b 0

:try
set "CAND="
for /f "usebackq delims=" %%P in (`%* -c "import sys;print(sys.executable if sys.version_info>=(3,7) else '')" 2^>nul`) do set "CAND=%%P"
if defined CAND if not defined PY set "PY=%CAND%"
exit /b 0
