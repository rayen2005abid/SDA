@echo off
REM Medical Appointment System - Docker Startup Script for Windows
REM This script helps you quickly start the application in different modes

setlocal enabledelayedexpansion

REM Check if Docker is installed
where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

where docker-compose >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo [INFO] Docker and Docker Compose are installed

REM Create .env file if it doesn't exist
if not exist .env (
    echo [WARNING] .env file not found. Creating from .env.example...
    copy .env.example .env
    echo [INFO] .env file created. Please review and update if needed.
) else (
    echo [INFO] .env file exists
)

REM Create data directory
if not exist data mkdir data
echo [INFO] Data directory ready

REM Parse command
set COMMAND=%1
if "%COMMAND%"=="" set COMMAND=prod

if "%COMMAND%"=="prod" goto production
if "%COMMAND%"=="production" goto production
if "%COMMAND%"=="dev" goto development
if "%COMMAND%"=="development" goto development
if "%COMMAND%"=="stop" goto stop
if "%COMMAND%"=="logs" goto logs
if "%COMMAND%"=="status" goto status
if "%COMMAND%"=="clean" goto clean
if "%COMMAND%"=="help" goto help
if "%COMMAND%"=="--help" goto help
if "%COMMAND%"=="-h" goto help

echo [ERROR] Unknown command: %COMMAND%
goto help

:production
echo [INFO] Starting in PRODUCTION mode...
docker-compose down
docker-compose build
docker-compose up -d
echo [INFO] Services started!
echo [INFO] Frontend: http://localhost
echo [INFO] Backend API: http://localhost:5000
echo.
echo [INFO] View logs with: docker-compose logs -f
goto end

:development
echo [INFO] Starting in DEVELOPMENT mode...
docker-compose -f docker-compose.dev.yml down
docker-compose -f docker-compose.dev.yml build
docker-compose -f docker-compose.dev.yml up
goto end

:stop
echo [INFO] Stopping all services...
docker-compose down
docker-compose -f docker-compose.dev.yml down
echo [INFO] All services stopped
goto end

:logs
docker-compose logs -f
goto end

:status
echo [INFO] Service Status:
docker-compose ps
echo.
echo [INFO] Health Status:
docker inspect --format="{{.Name}}: {{.State.Health.Status}}" medical-backend 2>nul || echo Backend: not running
docker inspect --format="{{.Name}}: {{.State.Health.Status}}" medical-frontend 2>nul || echo Frontend: not running
goto end

:clean
echo [WARNING] This will remove all containers, volumes, and images.
set /p CONFIRM="Are you sure? (y/N): "
if /i "%CONFIRM%"=="y" (
    echo [INFO] Cleaning up...
    docker-compose down -v
    docker-compose -f docker-compose.dev.yml down -v
    docker system prune -f
    echo [INFO] Cleanup complete
) else (
    echo [INFO] Cleanup cancelled
)
goto end

:help
echo Medical Appointment System - Docker Management Script
echo.
echo Usage: docker-start.bat [command]
echo.
echo Commands:
echo     prod        Start in production mode (default)
echo     dev         Start in development mode with hot-reload
echo     stop        Stop all services
echo     logs        Show logs from all services
echo     status      Show status of all services
echo     clean       Remove all containers, volumes, and images
echo     help        Show this help message
echo.
echo Examples:
echo     docker-start.bat prod      # Start production
echo     docker-start.bat dev       # Start development
echo     docker-start.bat logs      # View logs
echo     docker-start.bat status    # Check status
echo.
goto end

:end
endlocal
