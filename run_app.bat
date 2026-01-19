@echo off
REM Active Learning & Human Activity Recognition - Quick Launcher
REM Simple batch script to start both Backend and Frontend

echo.
echo ========================================
echo  Active Learning ^& HAR - Launcher
echo ========================================
echo.

REM Check if we're in the right directory
if not exist "tkinter_facereco_app-main" (
    echo ERROR: Backend directory not found!
    echo Please run this script from the project root directory.
    pause
    exit /b 1
)

if not exist "active_learning_dashboard" (
    echo ERROR: Frontend directory not found!
    echo Please run this script from the project root directory.
    pause
    exit /b 1
)

REM Ask about installing dependencies
echo Do you want to install/update dependencies? (Y/N)
set /p INSTALL_DEPS="Enter your choice (Y/N): "

if /i "%INSTALL_DEPS%"=="Y" (
    echo.
    echo Installing Backend dependencies...
    cd tkinter_facereco_app-main
    pip install -r requirements.txt
    cd ..
    
    echo.
    echo Installing Frontend dependencies...
    cd active_learning_dashboard
    flutter pub get
    cd ..
)

REM Ask for platform
echo.
echo Select platform:
echo 1. Windows Desktop (default)
echo 2. Chrome (Web)
echo 3. Android
echo.
set /p PLATFORM="Enter choice (1-3) [default: 1]: "

if "%PLATFORM%"=="" set PLATFORM=1
if "%PLATFORM%"=="2" set FLUTTER_DEVICE=chrome
if "%PLATFORM%"=="3" set FLUTTER_DEVICE=android
if "%PLATFORM%"=="1" set FLUTTER_DEVICE=windows

echo.
echo ========================================
echo  Starting Application...
echo ========================================
echo.

REM Start Backend in new window
echo Starting Backend Server...
start "Backend Server" cmd /k "cd tkinter_facereco_app-main && python test_api.py"

REM Wait for backend to start
echo Waiting for backend to initialize (5 seconds)...
timeout /t 5 /nobreak >nul

REM Start Frontend in new window
echo Starting Frontend App...
start "Flutter Frontend" cmd /k "cd active_learning_dashboard && flutter run -d %FLUTTER_DEVICE%"

echo.
echo ========================================
echo  Application Started Successfully!
echo ========================================
echo.
echo Backend: http://127.0.0.1:5000
echo Frontend: Running on %FLUTTER_DEVICE%
echo.
echo Two new windows have opened:
echo   1. Backend Server (Flask)
echo   2. Frontend App (Flutter)
echo.
echo To stop the application, close both windows
echo or press Ctrl+C in each window.
echo.
pause
