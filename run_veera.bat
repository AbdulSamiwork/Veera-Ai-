@echo off
title Friday Voice Assistant
cd /d "%~dp0"
echo ==============================================
echo        Starting Friday Voice Assistant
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
echo.

"%PYTHON_EXE%" main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Friday exited with an error.
    pause
)
