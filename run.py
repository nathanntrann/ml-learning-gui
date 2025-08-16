#!/usr/bin/env python3
"""
ML Workflow Manager Launcher
============================

Simple launcher script for the ML Workflow Manager application.
This script handles dependency checking and application startup.

Author: ML Workflow Team
Date: 2024
"""

import sys
import subprocess
import importlib.util
from pathlib import Path


def check_dependencies():
    """Check if all required dependencies are available."""
    required_packages = [
        'pandas',
        'numpy', 
        'matplotlib',
        'seaborn',
        'scikit-learn',
        'plotly',
        'PIL'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        if package == 'PIL':
            # PIL is imported as PIL but package name is Pillow
            spec = importlib.util.find_spec('PIL')
        else:
            spec = importlib.util.find_spec(package)
            
        if spec is None:
            missing_packages.append(package)
    
    return missing_packages


def install_dependencies():
    """Install missing dependencies."""
    print("Installing missing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Failed to install dependencies: {e}")
        return False


def main():
    """Main launcher function."""
    print("ML Workflow Manager - Launcher")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("main.py").exists():
        print("Error: main.py not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Check dependencies
    print("Checking dependencies...")
    missing = check_dependencies()
    
    if missing:
        print(f"Missing packages: {', '.join(missing)}")
        print("Attempting to install dependencies...")
        
        if not install_dependencies():
            print("Failed to install dependencies. Please install them manually:")
            print("pip install -r requirements.txt")
            sys.exit(1)
    else:
        print("All dependencies are available.")
    
    # Launch the application
    print("Launching ML Workflow Manager...")
    try:
        from main import main as app_main
        app_main()
    except ImportError as e:
        print(f"Import error: {e}")
        print("Please ensure all source files are in the correct locations.")
        sys.exit(1)
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
