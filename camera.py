"""
camera.py
Author: AI assistant
Purpose: Camera utilities for roller coaster project (third-person & first-person)
"""

import numpy as np
from OpenGL.GLU import gluLookAt

def normalize(v):
    """Normalize a vector to unit length."""
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    return v / n if n != 0 else v

def apply_camera(mode, pos, forward, up=None, follow_distance=2.0, height_offset=1.0, lookahead=0.5, driver_height=0.2):
    """
    Apply camera transformation based on mode and cart position.
    
    Args:
        mode: 0 -> third-person follow, 1 -> first-person
        pos: current cart position (3D vector)
        forward: forward vector (3D vector)
        up: up vector (3D vector, defaults to world up)
        follow_distance: distance behind cart for third-person view
        height_offset: height above track for third-person view
        lookahead: distance to look ahead
        driver_height: height of driver's eyes above cart
    """
    pos = np.array(pos, dtype=float)
    forward = normalize(forward)
    
    if up is None:
        up = np.array([0.0, 1.0, 0.0])
    up = normalize(up)
    
    if mode == 0:  # Forward-facing camera - REALISTIC ROLLER COASTER VIEW
        # Position camera at driver's eye level looking forward
        eye = pos + up * driver_height + forward * 0.2  # Slightly forward for realistic view
        
        # Look forward along the track with cinematic anticipation
        center = pos + forward * (lookahead * 3.0) + up * 0.1  # Look far ahead for cinematic feel
        
        # Add ultra-subtle camera smoothing for realistic movement
        import math
        import time
        # Very subtle head movement for realism
        head_bob = math.sin(time.time() * 4.0) * 0.005  # Subtle head movement
        eye = eye + up * head_bob
        
        # Add subtle camera sway for realistic vehicle movement
        sway = math.sin(time.time() * 2.0) * 0.002  # Very subtle sway
        eye = eye + np.cross(forward, up) * sway
    else:  # First-person camera - ULTRA-ELEGANT DRIVER VIEW
        # Position camera at realistic driver's eye level with slight forward offset
        eye = pos + up * driver_height + forward * 0.15  # Slightly more forward offset
        
        # Look ahead with realistic anticipation (further ahead for better experience)
        center = pos + forward * (lookahead * 2.5) + up * 0.15  # Look further ahead and slightly up
        
        # Add ultra-subtle head movement simulation for elegance
        import math
        import time
        # Very gentle head bob based on speed (ultra-subtle for elegance)
        head_bob = math.sin(time.time() * 6.0) * 0.01  # Even more subtle head movement
        eye = eye + up * head_bob
        
        # Add subtle camera sway for realism (very gentle)
        sway = math.sin(time.time() * 4.0) * 0.005  # Very subtle sway
        eye = eye + np.cross(forward, up) * sway
    
    # Apply the camera transformation
    gluLookAt(
        float(eye[0]), float(eye[1]), float(eye[2]),
        float(center[0]), float(center[1]), float(center[2]),
        float(up[0]), float(up[1]), float(up[2])
    )

def get_camera_position(mode, pos, forward, up=None, follow_distance=2.0, height_offset=1.0, driver_height=0.2):
    """
    Get the camera position without applying the transformation.
    Useful for debugging or additional calculations.
    
    Args:
        mode: 0 -> third-person follow, 1 -> first-person
        pos: current cart position (3D vector)
        forward: forward vector (3D vector)
        up: up vector (3D vector, defaults to world up)
        follow_distance: distance behind cart for third-person view
        height_offset: height above track for third-person view
        driver_height: height of driver's eyes above cart
        
    Returns:
        Camera position as numpy array
    """
    pos = np.array(pos, dtype=float)
    forward = normalize(forward)
    
    if up is None:
        up = np.array([0.0, 1.0, 0.0])
    up = normalize(up)
    
    if mode == 0:  # Third-person follow camera
        return pos - forward * follow_distance + up * height_offset
    else:  # First-person camera
        return pos + up * driver_height



