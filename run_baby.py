#!/usr/bin/env python3
"""
Runner script for Evolutio baby with sleep cycle system
"""
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Now import and run the main module
from core.main import main

if __name__ == "__main__":
    main()