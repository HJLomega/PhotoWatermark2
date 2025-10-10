"""
Startup script for PhotoWatermark application.
"""
import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'src'))

# Change to src directory
os.chdir(os.path.join(project_root, 'src'))

from main import main

if __name__ == "__main__":
    main()