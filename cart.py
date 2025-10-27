"""
cart.py
Author: AI assistant
Purpose: Draw and orient a simple cart (cube) on the track.
"""

import numpy as np
from OpenGL.GL import *
from OpenGL.GLUT import *

def normalize(v):
    """Normalize a vector to unit length."""
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    return v / n if n != 0 else v

def draw_cart_at(pos, forward, up=None, size=0.2):
    """
    Draws a cube oriented so its front faces the 'forward' vector.
    
    Args:
        pos: 3D position tuple/list
        forward: 3D forward vector
        up: 3D up vector (defaults to world up)
        size: cube size
    """
    pos = np.array(pos, dtype=float)
    forward = normalize(forward)
    
    if up is None:
        up = np.array([0.0, 1.0, 0.0])
    up = normalize(up)
    
    # Compute right vector using cross product
    right = np.cross(forward, up)
    right = normalize(right)
    
    # Recompute up vector to ensure orthogonality
    up = np.cross(right, forward)
    up = normalize(up)
    
    # Build rotation matrix (column-major for OpenGL)
    # Columns: right, up, forward
    rotation_matrix = np.array([
        [right[0], up[0], forward[0], 0],
        [right[1], up[1], forward[1], 0],
        [right[2], up[2], forward[2], 0],
        [0, 0, 0, 1]
    ], dtype=float)
    
    # Apply transformation
    glPushMatrix()
    
    # Translate to position
    glTranslatef(float(pos[0]), float(pos[1]), float(pos[2]))
    
    # Apply rotation matrix (OpenGL expects column-major)
    glMultMatrixf(rotation_matrix.T.flatten().tolist())
    
    # Draw the cart as a solid cube
    glutSolidCube(size)
    
    glPopMatrix()

def draw_cart_with_details(pos, forward, up=None, size=0.2):
    """
    Draws a more detailed cart with wheels and basic structure.
    
    Args:
        pos: 3D position tuple/list
        forward: 3D forward vector
        up: 3D up vector (defaults to world up)
        size: base cube size
    """
    pos = np.array(pos, dtype=float)
    forward = normalize(forward)
    
    if up is None:
        up = np.array([0.0, 1.0, 0.0])
    up = normalize(up)
    
    # Compute right vector
    right = np.cross(forward, up)
    right = normalize(right)
    
    # Recompute up vector to ensure orthogonality
    up = np.cross(right, forward)
    up = normalize(up)
    
    # Build rotation matrix
    rotation_matrix = np.array([
        [right[0], up[0], forward[0], 0],
        [right[1], up[1], forward[1], 0],
        [right[2], up[2], forward[2], 0],
        [0, 0, 0, 1]
    ], dtype=float)
    
    glPushMatrix()
    glTranslatef(float(pos[0]), float(pos[1]), float(pos[2]))
    glMultMatrixf(rotation_matrix.T.flatten().tolist())
    
    # Main cart body
    glColor3f(0.8, 0.2, 0.2)  # Red
    glutSolidCube(size)
    
    # Wheels
    wheel_size = size * 0.3
    wheel_offset = size * 0.6
    
    glColor3f(0.2, 0.2, 0.2)  # Dark gray
    
    # Front wheels
    glPushMatrix()
    glTranslatef(wheel_offset, -wheel_offset, wheel_offset)
    glutSolidSphere(wheel_size, 8, 8)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(wheel_offset, -wheel_offset, -wheel_offset)
    glutSolidSphere(wheel_size, 8, 8)
    glPopMatrix()
    
    # Rear wheels
    glPushMatrix()
    glTranslatef(-wheel_offset, -wheel_offset, wheel_offset)
    glutSolidSphere(wheel_size, 8, 8)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(-wheel_offset, -wheel_offset, -wheel_offset)
    glutSolidSphere(wheel_size, 8, 8)
    glPopMatrix()
    
    glPopMatrix()




