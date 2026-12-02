@echo off
title Friday AI HUD Dashboard
cd /d "%~dp0"
echo ==============================================
echo        Starting Friday AI HUD Dashboard
echo ==============================================

set "PYTHON_EXE="

if exist "C:\ProgramData\anaconda3\python.exe" (
    set "PYTHON_EXE=C:\ProgramData\anaconda3\python.exe"
) else if exist "%USERPROFILE%\anaconda3\python.exe" (
    set "PYTHON_EXE=%USERPROFILE%\anaconda3\python.exe"
) else if exist "%USERPROFILE%\miniconda3\python.exe" (
    set "PYTHON_EXE=%USERPROFILE%\miniconda3\python.exe"
) else (
    set "PYTHON_EXE=python"
)

echo Using Python: %PYTHON_EXE%
echo Launching GUI...
echo.

"%PYTHON_EXE%" gui.py

if errorlevel 1 (
    echo.
    echo [ERROR] Friday GUI closed with an error.
)
echo.
echo Friday has finished running. Press any key to exit.
pause >nul
