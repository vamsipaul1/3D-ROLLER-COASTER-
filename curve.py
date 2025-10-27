"""
curve.py
Author: AI assistant
Purpose: Catmull-Rom spline implementation for roller coaster track generation
"""

import numpy as np
import math

# Default control points for the roller coaster track
DEFAULT_CONTROL_POINTS = [
    (0.0, 0.0, 0.0),
    (5.0, 2.0, 0.0),
    (10.0, 5.0, 5.0),
    (15.0, 3.0, 0.0),
    (20.0, 8.0, -5.0),
    (25.0, 2.0, 0.0),
    (30.0, 6.0, 8.0),
    (35.0, 1.0, 0.0),
    (40.0, 4.0, -3.0),
    (45.0, 0.0, 0.0),
    (50.0, 3.0, 5.0),
    (55.0, 0.0, 0.0),
    (60.0, 0.0, 0.0)
]

def catmull_rom(p0, p1, p2, p3, t):
    """
    Catmull-Rom spline interpolation between four control points.
    
    Args:
        p0, p1, p2, p3: Control points as tuples/lists
        t: Parameter in [0,1] for interpolation between p1 and p2
        
    Returns:
        Interpolated point as numpy array
    """
    t2 = t * t
    t3 = t2 * t
    
    # Convert to numpy arrays for vector operations
    p0 = np.array(p0, dtype=float)
    p1 = np.array(p1, dtype=float)
    p2 = np.array(p2, dtype=float)
    p3 = np.array(p3, dtype=float)
    
    # Catmull-Rom formula
    result = 0.5 * (
        (2 * p1) +
        (-p0 + p2) * t +
        (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
        (-p0 + 3 * p1 - 3 * p2 + p3) * t3
    )
    
    return result

def get_point(control_points, t):
    """
    Get a point on the Catmull-Rom spline defined by control points.
    
    Args:
        control_points: List of 3D control points
        t: Parameter in [0,1) for position along the curve
        
    Returns:
        3D position as numpy array
    """
    pts = control_points
    n = len(pts)
    
    if n < 4:
        # Not enough points, return first point
        return np.array(pts[0], dtype=float)
    
    # Scale t to number of segments (use n-3 segments)
    seg_count = n - 3
    
    # Clamp and wrap t
    t_total = float(t % 1.0)
    seg = int(t_total * seg_count)
    local_t = (t_total * seg_count) - seg
    
    # Ensure we don't go out of bounds
    seg = min(seg, seg_count - 1)
    
    # Get the four control points for this segment
    i = seg
    p0 = pts[i]
    p1 = pts[i + 1]
    p2 = pts[i + 2]
    p3 = pts[i + 3]
    
    return catmull_rom(p0, p1, p2, p3, local_t)

def get_tangent(control_points, t, dt=1e-3):
    """
    Get the tangent vector (forward direction) at a point on the curve.
    
    Args:
        control_points: List of 3D control points
        t: Parameter in [0,1) for position along the curve
        dt: Small delta for numerical differentiation
        
    Returns:
        Normalized tangent vector as numpy array
    """
    p1 = get_point(control_points, t)
    p2 = get_point(control_points, (t + dt) % 1.0)
    
    tangent = p2 - p1
    norm = np.linalg.norm(tangent)
    
    if norm == 0:
        return np.array([0.0, 0.0, 1.0])
    
    return tangent / norm

def get_normal(control_points, t, dt=1e-3):
    """
    Get the normal vector (up direction) at a point on the curve.
    Uses the cross product of tangent and a reference up vector.
    
    Args:
        control_points: List of 3D control points
        t: Parameter in [0,1) for position along the curve
        dt: Small delta for numerical differentiation
        
    Returns:
        Normalized normal vector as numpy array
    """
    tangent = get_tangent(control_points, t, dt)
    
    # Use world up vector as reference
    world_up = np.array([0.0, 1.0, 0.0])
    
    # If tangent is parallel to world up, use a different reference
    if abs(np.dot(tangent, world_up)) > 0.9:
        world_up = np.array([1.0, 0.0, 0.0])
    
    # Cross product to get normal
    normal = np.cross(tangent, world_up)
    norm = np.linalg.norm(normal)
    
    if norm == 0:
        return world_up
    
    return normal / norm

def get_binormal(control_points, t, dt=1e-3):
    """
    Get the binormal vector (right direction) at a point on the curve.
    
    Args:
        control_points: List of 3D control points
        t: Parameter in [0,1) for position along the curve
        dt: Small delta for numerical differentiation
        
    Returns:
        Normalized binormal vector as numpy array
    """
    tangent = get_tangent(control_points, t, dt)
    normal = get_normal(control_points, t, dt)
    
    binormal = np.cross(normal, tangent)
    norm = np.linalg.norm(binormal)
    
    if norm == 0:
        return np.array([1.0, 0.0, 0.0])
    
    return binormal / norm

# Export the default control points
control_points = DEFAULT_CONTROL_POINTS


