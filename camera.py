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
    
    if mode == 0:  # Third-person follow camera
        # Position camera behind and above the cart
        eye = pos - forward * follow_distance + up * height_offset
        center = pos + forward * lookahead
    else:  # First-person camera
        # Position camera at driver's eye level
        eye = pos + up * driver_height
        center = pos + forward * lookahead
    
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


