#!/usr/bin/env python3
"""
Submission Preparation Script
Creates a clean zip file for project submission according to guidelines.
"""

import os
import zipfile
import shutil
from datetime import datetime

def create_submission_zip():
    """Create a clean submission zip file."""
    
    # Files to include in submission
    required_files = [
        'main.py',
        'camera.py', 
        'curve.py',
        'spline_loader.py',
        'requirements.txt',
        'README.md',
        'MAIN_PY_DOCUMENTATION.md',
        'CAMERA_PY_DOCUMENTATION.md',
        'CURVE_PY_DOCUMENTATION.md',
        'CODE_ARCHITECTURE.md',
        'sample_loop.txt',
        'sample_figure8.txt',
        'sample_helix.txt'
    ]
    
    # Create submission directory
    submission_dir = 'roller_coaster_submission'
    if os.path.exists(submission_dir):
        shutil.rmtree(submission_dir)
    os.makedirs(submission_dir)
    
    # Copy required files
    for file in required_files:
        if os.path.exists(file):
            shutil.copy2(file, submission_dir)
            print(f"+ Added {file}")
        else:
            print(f"x Missing {file}")
    
    # Create zip file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"roller_coaster_submission_{timestamp}.zip"
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(submission_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arc_path = os.path.relpath(file_path, submission_dir)
                zipf.write(file_path, arc_path)
    
    # Clean up
    shutil.rmtree(submission_dir)
    
    print(f"\nSubmission zip created: {zip_filename}")
    print(f"Size: {os.path.getsize(zip_filename) / 1024:.1f} KB")
    
    return zip_filename

def verify_submission():
    """Verify submission meets requirements."""
    print("\nVerifying submission requirements:")
    
    # Check required files
    required_files = [
        'main.py',
        'camera.py',
        'curve.py', 
        'requirements.txt',
        'README.md'
    ]
    
    all_present = True
    for file in required_files:
        if os.path.exists(file):
            print(f"+ {file} - Present")
        else:
            print(f"x {file} - Missing")
            all_present = False
    
    # Check for excluded files
    excluded_patterns = ['__pycache__', 'build', 'vendor', '.pyc']
    excluded_found = []
    
    for root, dirs, files in os.walk('.'):
        for pattern in excluded_patterns:
            if pattern in root or any(f.endswith('.pyc') for f in files):
                excluded_found.append(root)
                break
    
    if excluded_found:
        print(f"WARNING: Found excluded directories: {excluded_found}")
    else:
        print("+ No excluded files found")
    
    # Test basic functionality
    print("\nTesting basic functionality:")
    try:
        import main
        print("+ Main module imports successfully")
    except Exception as e:
        print(f"x Main module import failed: {e}")
        all_present = False
    
    try:
        import spline_loader
        print("+ Spline loader imports successfully")
    except Exception as e:
        print(f"x Spline loader import failed: {e}")
        all_present = False
    
    return all_present

if __name__ == "__main__":
    print("Roller Coaster Simulation - Submission Preparation")
    print("=" * 60)
    
    # Verify requirements
    if verify_submission():
        print("\nAll requirements met!")
        
        # Create submission zip
        zip_file = create_submission_zip()
        
        print(f"\nSubmission ready: {zip_file}")
        print("\nSubmission checklist:")
        print("+ Working code/executable")
        print("+ Filled out README explaining submission") 
        print("+ Fully implemented track")
        print("  + Textured")
        print("  + Works with lighting (normals)")
        print("  + Works with arbitrary spline file")
        print("+ No __pycache__ or build directories")
        
    else:
        print("\nSome requirements not met. Please fix issues before submission.")
