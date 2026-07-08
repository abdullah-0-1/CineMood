@echo off
title CINEMOOD - Project Launcher
color 0A

echo ================================================
echo   CINEMOOD - AI Mood Movie Engine
echo   Starting all services...
echo ================================================
echo.

:: ── 1. Start PostgreSQL ──────────────────────────────────────
echo [1/3] Starting PostgreSQL...
net start "postgresql-x64-18" >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo   [OK] PostgreSQL started.
) else (
    echo   [--] PostgreSQL already running or starting.
)
echo.

:: ── Note: Start Neo4j manually in Neo4j Desktop before running this ───────
echo   [!!] Remember: Start Neo4j (moodmovie) manually in Neo4j Desktop first.
echo.

:: ── 2. Start FastAPI Backend ─────────────────────────────────
echo [2/3] Starting FastAPI Backend (port 8000)...
start "CINEMOOD Backend" cmd /k "cd /d d:\Antigravity_Coding\SE_4th_sem\Project\mood-movie-engine\backend && echo Starting FastAPI... && python -m uvicorn app.main:app --reload --port 8000"
echo   [OK] Backend window opened.
echo.

:: ── 3. Start React Frontend ──────────────────────────────────
echo [3/3] Starting React Frontend (port 5173)...
start "CINEMOOD Frontend" cmd /k "cd /d d:\Antigravity_Coding\SE_4th_sem\Project\mood-movie-engine\frontend && echo Starting Vite... && npm run dev"
echo   [OK] Frontend window opened.
echo.

:: ── Done ─────────────────────────────────────────────────────
echo ================================================
echo   All services launched!
echo.
echo   Backend API:  http://localhost:8000
echo   API Docs:     http://localhost:8000/docs
echo   Frontend App: http://localhost:5173
echo ================================================
echo.
echo   This window can be closed. Each service runs
echo   in its own terminal window.
echo.
pause
