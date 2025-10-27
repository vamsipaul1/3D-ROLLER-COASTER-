"""
launcher.py
Author: AI assistant
Purpose: Simple launcher script for the roller coaster simulation
"""

import sys
import subprocess

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import numpy
        import OpenGL
        from OpenGL.GL import *
        from OpenGL.GLU import *
        from OpenGL.GLUT import *
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please install required packages:")
        print("  pip install numpy PyOpenGL PyOpenGL_accelerate Pillow")
        return False

def main():
    """Launch the roller coaster simulation."""
    print("="*50)
    print("ROLLER COASTER SIMULATION LAUNCHER")
    print("="*50)
    
    if not check_dependencies():
        return 1
    
    print("Starting roller coaster simulation...")
    print("Press ESC to quit, C to toggle camera, W/S for speed")
    print("="*50)
    
    try:
        # Import and run the main application
        from main import run
        run()
    except KeyboardInterrupt:
        print("\nSimulation stopped by user")
    except Exception as e:
        print(f"\nError running simulation: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())




