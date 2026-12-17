@echo off
title Rooted Meals - remove auto start
net session >nul 2>&1
if errorlevel 1 (
  echo This needs Administrator rights. Right-click this file and choose "Run as administrator".
  pause
  exit /b 1
)
schtasks /End /TN "Rooted Meals" >nul 2>&1
schtasks /Delete /TN "Rooted Meals" /F
netsh advfirewall firewall delete rule name="Rooted Meals" >nul 2>&1
echo.
echo Auto start removed. If Rooted Meals is still running, restart the computer or end "python.exe" in Task Manager.
pause
