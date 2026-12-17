@echo off
setlocal
cd /d "%~dp0"
title Rooted Meals - install auto start

net session >nul 2>&1
if errorlevel 1 (
  echo This needs Administrator rights.
  echo Close this window, right-click "Install Auto Start.bat" and choose "Run as administrator".
  pause
  exit /b 1
)

set "PYEXE="
for /f "delims=" %%P in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do set "PYEXE=%%P"
if not defined PYEXE for /f "delims=" %%P in ('python -c "import sys;print(sys.executable)" 2^>nul') do set "PYEXE=%%P"
if not defined PYEXE (
  echo Could not find Python. Install it from python.org and tick "Add Python to PATH", then run this again.
  pause
  exit /b 1
)
echo Using Python: %PYEXE%

> run_rooted_meals.bat echo @echo off
>> run_rooted_meals.bat echo cd /d "%~dp0"
>> run_rooted_meals.bat echo "%PYEXE%" server.py ^>^> server.log 2^>^&1

netsh advfirewall firewall delete rule name="Rooted Meals" >nul 2>&1
netsh advfirewall firewall add rule name="Rooted Meals" dir=in action=allow protocol=TCP localport=8080 profile=private,domain >nul
if errorlevel 1 echo WARNING: could not add the firewall rule.

schtasks /Delete /TN "Rooted Meals" /F >nul 2>&1
schtasks /Create /TN "Rooted Meals" /TR "\"%~dp0run_rooted_meals.bat\"" /SC ONSTART /RU SYSTEM /RL HIGHEST /F
if errorlevel 1 (
  echo Could not create the startup task.
  pause
  exit /b 1
)

echo.
echo Starting Rooted Meals now...
schtasks /Run /TN "Rooted Meals" >nul
echo.
echo Done. Rooted Meals will now start by itself whenever this computer starts,
echo with no window and no need to log in. Messages are saved in server.log.
echo Open http://localhost:8080 on this computer to check it is running.
pause
