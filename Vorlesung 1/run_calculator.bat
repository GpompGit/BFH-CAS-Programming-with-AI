@echo off
title Water Heater Calculator — Launcher
color 1F
echo.
echo  ============================================================
echo   💧  Water Heater Calculator — Student Edition
echo  ============================================================
echo.

REM ── Check Python is installed ─────────────────────────────────────────────
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo  [ERROR] Python is not installed or not on your PATH.
    echo.
    echo  Please download Python from: https://www.python.org/downloads/
    echo  During install, tick "Add Python to PATH".
    echo.
    pause
    exit /b 1
)

echo  [OK] Python found.
echo.

REM ── Install / upgrade required packages ───────────────────────────────────
echo  Installing required packages (matplotlib, numpy)...
echo  This only runs once — it may take a moment.
echo.
python -m pip install --quiet --upgrade pip
python -m pip install --quiet matplotlib numpy

IF ERRORLEVEL 1 (
    echo.
    echo  [ERROR] Package installation failed.
    echo  Check your internet connection and try again.
    echo.
    pause
    exit /b 1
)

echo  [OK] Packages ready.
echo.

REM ── Launch the application ────────────────────────────────────────────────
echo  Launching Water Heater Calculator...
echo.
python "%~dp0water_heater_calculator.py"

IF ERRORLEVEL 1 (
    echo.
    echo  [ERROR] The application crashed or failed to start.
    echo  Make sure water_heater_calculator.py is in the same folder as this .bat file.
    echo.
    pause
)
