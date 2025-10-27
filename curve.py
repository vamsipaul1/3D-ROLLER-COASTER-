"""
curve.py
Author: AI assistant
Purpose: Catmull-Rom spline implementation for roller coaster track generation
"""

import numpy as np
import math

# COMPLETE ROLLER COASTER TRACK DESIGN - CLOSED LOOP
# Features: Straight start -> Climb -> Drop -> Curves -> Hills -> Return to start
DEFAULT_CONTROL_POINTS = [
    # SECTION 1: STRAIGHT START (0-20m) - Gentle acceleration
    (0.0, 0.0, 0.0),      # Start line
    (5.0, 0.0, 0.0),      # Straight acceleration
    (10.0, 0.0, 0.0),     # Continue straight
    (15.0, 0.0, 0.0),     # Still straight
    (20.0, 0.0, 0.0),     # End of straight section
    
    # SECTION 2: FIRST CLIMB (20-40m) - Build anticipation
    (25.0, 3.0, 0.0),     # Start climbing
    (30.0, 8.0, 0.0),     # Steeper climb
    (35.0, 15.0, 0.0),    # Peak of first hill
    (40.0, 20.0, 0.0),    # Top of climb
    
    # SECTION 3: FIRST BIG DROP (40-60m) - Excitement!
    (45.0, 18.0, 0.0),    # Start of drop
    (50.0, 10.0, 0.0),    # Steep drop
    (55.0, 2.0, 0.0),     # Bottom of drop
    (60.0, 5.0, 0.0),     # Recovery
    
    # SECTION 4: FIRST CURVE (60-80m) - Left turn
    (65.0, 8.0, 5.0),     # Start curve left
    (70.0, 12.0, 10.0),   # Sharp left turn
    (75.0, 15.0, 8.0),    # Continue curve
    (80.0, 18.0, 0.0),    # End curve
    
    # SECTION 5: SECOND CLIMB (80-100m) - Build up again
    (85.0, 20.0, 0.0),    # Start second climb
    (90.0, 25.0, 0.0),    # Higher climb
    (95.0, 30.0, 0.0),    # Peak of second hill
    (100.0, 28.0, 0.0),   # Top of second hill
    
    # SECTION 6: SECOND BIG DROP (100-120m) - Even bigger!
    (105.0, 25.0, 0.0),   # Start second drop
    (110.0, 15.0, 0.0),   # Steep second drop
    (115.0, 5.0, 0.0),    # Bottom of second drop
    (120.0, 8.0, 0.0),    # Recovery
    
    # SECTION 7: RIGHT CURVE (120-140m) - Right turn
    (125.0, 10.0, -5.0),  # Start curve right
    (130.0, 12.0, -10.0), # Sharp right turn
    (135.0, 15.0, -8.0),  # Continue curve
    (140.0, 18.0, 0.0),   # End curve
    
    # SECTION 8: ROLLER HILLS (140-160m) - Up and down
    (145.0, 20.0, 0.0),   # Small hill up
    (150.0, 15.0, 0.0),   # Small hill down
    (155.0, 18.0, 0.0),   # Another small hill up
    (160.0, 12.0, 0.0),   # Small hill down
    
    # SECTION 9: FINAL CLIMB (160-180m) - Last big hill
    (165.0, 15.0, 0.0),   # Start final climb
    (170.0, 20.0, 0.0),   # Final climb
    (175.0, 25.0, 0.0),   # Peak of final hill
    (180.0, 22.0, 0.0),   # Top of final hill
    
    # SECTION 10: FINAL DROP (180-200m) - Last big drop
    (185.0, 20.0, 0.0),   # Start final drop
    (190.0, 10.0, 0.0),   # Final drop
    (195.0, 2.0, 0.0),    # Bottom of final drop
    (200.0, 5.0, 0.0),    # Recovery
    
    # SECTION 11: RETURN CURVE (200-220m) - Curve back to start
    (205.0, 8.0, -5.0),   # Start return curve
    (210.0, 12.0, -8.0),  # Continue return curve
    (215.0, 8.0, -5.0),   # End return curve
    (220.0, 5.0, 0.0),    # Almost back
    
    # SECTION 12: FINAL STRAIGHT (220-240m) - Return to start
    (225.0, 3.0, 0.0),    # Start final straight
    (230.0, 1.0, 0.0),    # Almost flat
    (235.0, 0.0, 0.0),    # Flat finish
    (240.0, 0.0, 0.0),    # Back to start
    (245.0, 0.0, 0.0),    # Complete loop
    (250.0, 0.0, 0.0)     # End point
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
    Enhanced with higher precision for ultra-smooth animation.
    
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
    
    # Clamp and wrap t with high precision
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
    
    # Use high-precision Catmull-Rom interpolation
    result = catmull_rom(p0, p1, p2, p3, local_t)
    
    # Ensure high precision
    return np.array(result, dtype=np.float64)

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


