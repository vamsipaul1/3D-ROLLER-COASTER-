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
    
    # NOTE: mode==0 -> third-person follow; mode==1 -> first-person driver
    if mode == 0:
        # Third-person follow camera: behind and above the cart
        desired_eye = pos - forward * follow_distance + up * height_offset
        desired_center = pos + forward * lookahead + up * 0.1
        # subtle cinematic motion
        import math, time
        bob = math.sin(time.time() * 1.5) * 0.003
        sway = math.sin(time.time() * 1.0) * 0.002
        desired_eye = desired_eye + up * bob + np.cross(forward, up) * sway
    else:
        # First-person driver camera
        desired_eye = pos + up * driver_height + forward * 0.15
        desired_center = pos + forward * (lookahead * 2.0) + up * 0.12
        import math, time
        bob = math.sin(time.time() * 4.0) * 0.004
        sway = math.sin(time.time() * 2.0) * 0.003
        desired_eye = desired_eye + up * bob + np.cross(forward, up) * sway

    # Smooth camera over time using module-level state so camera movement is animated
    import time, math
    now = time.time()
    if not hasattr(apply_camera, "_last_time"):
        apply_camera._last_time = now
    if not hasattr(apply_camera, "_smooth_eye"):
        apply_camera._smooth_eye = np.array(desired_eye, dtype=float)
    if not hasattr(apply_camera, "_smooth_center"):
        apply_camera._smooth_center = np.array(desired_center, dtype=float)

    dt = now - apply_camera._last_time if apply_camera._last_time is not None else 1/60.0
    dt = max(1e-6, min(dt, 0.1))
    apply_camera._last_time = now

    cam_smooth_speed = getattr(apply_camera, "_cam_smooth_speed", 6.0)
    alpha = 1.0 - math.exp(-cam_smooth_speed * dt)

    apply_camera._smooth_eye = apply_camera._smooth_eye + (np.array(desired_eye, dtype=float) - apply_camera._smooth_eye) * alpha
    apply_camera._smooth_center = apply_camera._smooth_center + (np.array(desired_center, dtype=float) - apply_camera._smooth_center) * alpha

    eye = apply_camera._smooth_eye
    center = apply_camera._smooth_center
    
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



