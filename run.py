# run.py
#!/usr/bin/env python3
"""
PyTerm - Python Command Terminal
Simple runner script to start the terminal.
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from pyterm.cli_terminal import main
    main()
except ImportError as e:
    print(f"Error: {e}")
    print("Make sure you have installed the required dependencies:")
    print("pip install -r requirements.txt")
    sys.exit(1)