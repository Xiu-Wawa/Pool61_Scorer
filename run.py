#!/usr/bin/env python3
"""
Pool 61 Scorekeeper Launcher
Simple launcher script for the standalone desktop application.
"""

import sys
import os
import subprocess
import tkinter as tk
from tkinter import messagebox

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        messagebox.showerror(
            "Python Version Error",
            "Pool 61 Scorekeeper requires Python 3.8 or higher.\n"
            f"Current version: {sys.version}"
        )
        return False
    return True

def check_tkinter():
    """Check if Tkinter is available."""
    try:
        import tkinter
        return True
    except ImportError:
        messagebox.showerror(
            "Tkinter Error",
            "Tkinter is not available.\n\n"
            "Installation instructions:\n"
            "• Ubuntu/Debian: sudo apt-get install python3-tk\n"
            "• macOS: brew install python-tk\n"
            "• Windows: Tkinter is included with Python"
        )
        return False

def main():
    """Main launcher function."""
    print("🎱 Pool 61 Scorekeeper - Launcher")
    print("=" * 40)
    
    # Check requirements
    if not check_python_version():
        sys.exit(1)
    
    if not check_tkinter():
        sys.exit(1)
    
    # Try to import and run the app
    try:
        print("✅ Requirements check passed")
        print("🚀 Starting Pool 61 Scorekeeper...")
        
        # Import and run the main application
        from pool61_app import main as app_main
        app_main()
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        messagebox.showerror(
            "Import Error",
            f"Could not import the application:\n{e}\n\n"
            "Make sure pool61_app.py is in the same directory."
        )
        sys.exit(1)
    except Exception as e:
        print(f"❌ Runtime error: {e}")
        messagebox.showerror(
            "Runtime Error",
            f"An error occurred while running the application:\n{e}"
        )
        sys.exit(1)

if __name__ == "__main__":
    main()
