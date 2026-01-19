#!/usr/bin/env python3
"""
Active Learning & Human Activity Recognition - Launcher
Starts both Backend (Flask) and Frontend (Flutter) with a single command
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

# Color codes for better terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """Print colored header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")

def print_success(text):
    """Print success message"""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_error(text):
    """Print error message"""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")

def print_info(text):
    """Print info message"""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")

def print_warning(text):
    """Print warning message"""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")

# Get project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()
BACKEND_DIR = PROJECT_ROOT / "tkinter_facereco_app-main"
FRONTEND_DIR = PROJECT_ROOT / "active_learning_dashboard"

# Store process references
processes = []

def cleanup(signum=None, frame=None):
    """Cleanup function to terminate all processes"""
    print_warning("\n\nShutting down application...")
    
    for process in processes:
        try:
            if process.poll() is None:  # Process is still running
                print_info(f"Terminating process {process.pid}...")
                process.terminate()
                process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            print_warning(f"Force killing process {process.pid}...")
            process.kill()
        except Exception as e:
            print_error(f"Error terminating process: {e}")
    
    print_success("Application stopped successfully!")
    sys.exit(0)

# Register signal handlers
signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

def check_prerequisites():
    """Check if all prerequisites are installed"""
    print_header("Checking Prerequisites")
    
    all_good = True
    
    # Check Python
    try:
        python_version = sys.version.split()[0]
        print_success(f"Python {python_version} found")
    except:
        print_error("Python not found!")
        all_good = False
    
    # Check Flutter
    try:
        result = subprocess.run(['flutter', '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=10)
        if result.returncode == 0:
            flutter_version = result.stdout.split('\n')[0]
            print_success(f"Flutter found: {flutter_version}")
        else:
            raise Exception()
    except:
        print_error("Flutter not found or not in PATH!")
        all_good = False
    
    # Check directories
    if BACKEND_DIR.exists():
        print_success(f"Backend directory found: {BACKEND_DIR}")
    else:
        print_error(f"Backend directory not found: {BACKEND_DIR}")
        all_good = False
    
    if FRONTEND_DIR.exists():
        print_success(f"Frontend directory found: {FRONTEND_DIR}")
    else:
        print_error(f"Frontend directory not found: {FRONTEND_DIR}")
        all_good = False
    
    return all_good

def install_backend_dependencies():
    """Install Python dependencies for backend"""
    print_header("Installing Backend Dependencies")
    
    requirements_file = BACKEND_DIR / "requirement.txt"
    
    if not requirements_file.exists():
        print_error(f"Requirements file not found: {requirements_file}")
        return False
    
    try:
        print_info("Installing Python packages...")
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
            cwd=str(BACKEND_DIR),
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print_success("Backend dependencies installed successfully!")
            return True
        else:
            print_error(f"Failed to install dependencies:\n{result.stderr}")
            return False
    except Exception as e:
        print_error(f"Error installing dependencies: {e}")
        return False

def install_frontend_dependencies():
    """Install Flutter dependencies"""
    print_header("Installing Frontend Dependencies")
    
    try:
        print_info("Running flutter pub get...")
        result = subprocess.run(
            ['flutter', 'pub', 'get'],
            cwd=str(FRONTEND_DIR),
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print_success("Frontend dependencies installed successfully!")
            return True
        else:
            print_error(f"Failed to install Flutter dependencies:\n{result.stderr}")
            return False
    except Exception as e:
        print_error(f"Error installing Flutter dependencies: {e}")
        return False

def start_backend():
    """Start the Flask backend server"""
    print_header("Starting Backend Server")
    
    api_file = BACKEND_DIR / "api.py"
    
    if not api_file.exists():
        print_error(f"Backend API file not found: {api_file}")
        return None
    
    try:
        print_info("Starting Flask server on http://127.0.0.1:5000...")
        
        # Start backend process
        process = subprocess.Popen(
            [sys.executable, 'api.py'],
            cwd=str(BACKEND_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Wait a bit for server to start
        time.sleep(2)
        
        # Check if process is still running
        if process.poll() is None:
            print_success("Backend server started successfully!")
            print_info("Backend running on: http://127.0.0.1:5000")
            return process
        else:
            print_error("Backend server failed to start!")
            return None
            
    except Exception as e:
        print_error(f"Error starting backend: {e}")
        return None

def start_frontend(platform='windows'):
    """Start the Flutter frontend"""
    print_header(f"Starting Frontend ({platform.title()})")
    
    try:
        print_info(f"Launching Flutter app on {platform}...")
        print_warning("This may take a minute on first run...")
        
        # Start frontend process
        process = subprocess.Popen(
            ['flutter', 'run', '-d', platform],
            cwd=str(FRONTEND_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        print_success(f"Frontend started on {platform}!")
        return process
            
    except Exception as e:
        print_error(f"Error starting frontend: {e}")
        return None

def main():
    """Main launcher function"""
    print_header("🚀 Active Learning & HAR - Application Launcher")
    
    # Check prerequisites
    if not check_prerequisites():
        print_error("\nPrerequisites check failed! Please install required software.")
        sys.exit(1)
    
    # Ask about installing dependencies
    print_info("\nDo you want to install/update dependencies? (recommended on first run)")
    install_deps = input("Install dependencies? (y/n): ").strip().lower()
    
    if install_deps == 'y':
        if not install_backend_dependencies():
            print_error("Failed to install backend dependencies!")
            sys.exit(1)
        
        if not install_frontend_dependencies():
            print_error("Failed to install frontend dependencies!")
            sys.exit(1)
    
    # Ask for platform
    print_info("\nSelect platform for Flutter app:")
    print("  1. Windows Desktop (default)")
    print("  2. Chrome (Web)")
    print("  3. Android")
    
    choice = input("\nEnter choice (1-3) [default: 1]: ").strip()
    
    platform_map = {
        '1': 'windows',
        '2': 'chrome',
        '3': 'android',
        '': 'windows'  # default
    }
    
    platform = platform_map.get(choice, 'windows')
    
    # Start backend
    backend_process = start_backend()
    if backend_process is None:
        print_error("Failed to start backend! Exiting...")
        sys.exit(1)
    
    processes.append(backend_process)
    
    # Wait a bit for backend to fully initialize
    print_info("Waiting for backend to initialize...")
    time.sleep(3)
    
    # Start frontend
    frontend_process = start_frontend(platform)
    if frontend_process is None:
        print_error("Failed to start frontend! Stopping backend...")
        cleanup()
        sys.exit(1)
    
    processes.append(frontend_process)
    
    # Success message
    print_header("✅ Application Started Successfully!")
    print_success("Backend: http://127.0.0.1:5000")
    print_success(f"Frontend: Running on {platform}")
    print_warning("\nPress Ctrl+C to stop the application")
    print_info("\nApplication logs will appear below:\n")
    print("="*60)
    
    # Monitor processes
    try:
        while True:
            # Check if any process died
            for i, process in enumerate(processes):
                if process.poll() is not None:
                    print_error(f"\nProcess {i+1} exited unexpectedly!")
                    cleanup()
                    sys.exit(1)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        cleanup()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print_error(f"\nUnexpected error: {e}")
        cleanup()
        sys.exit(1)
