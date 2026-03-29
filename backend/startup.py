#!/usr/bin/env python3
"""
AI Personal Finance Agent - Startup Script
This script helps you start the backend server easily.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    try:
        import fastapi
        import uvicorn
        print("✓ All dependencies are installed")
        return True
    except ImportError:
        print("✗ Dependencies not found. Installing...")
        return False

def install_dependencies():
    """Install required dependencies"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n" + "="*50)
    print("Starting AI Personal Finance Agent Server")
    print("="*50)
    print("\nAPI will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("Frontend: Open frontend/index.html in your browser")
    print("\nPress Ctrl+C to stop the server\n")

    try:
        subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"])
    except KeyboardInterrupt:
        print("\n\nServer stopped.")

def main():
    # Change to the script's directory
    os.chdir(Path(__file__).parent)

    # Check and install dependencies
    if not check_dependencies():
        if not install_dependencies():
            print("\nPlease install dependencies manually:")
            print("  pip install -r requirements.txt")
            sys.exit(1)

    # Start the server
    start_server()

if __name__ == "__main__":
    main()