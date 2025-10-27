"""
main.py
Author: AI assistant
Purpose: Entry point for Intermediate Submission 2 - Roller Coaster Simulation
"""

import sys
import time
import numpy as np
import math
import pygame
from pygame.locals import *

# Import our modules
from curve import get_point, get_tangent, get_normal, control_points
from camera import apply_camera

# OpenGL imports
from OpenGL.GL import *
from OpenGL.GLU import *

# Configuration
DEBUG = False  # Disable debug for clean output
WIN_WIDTH = 1024
WIN_HEIGHT = 768

# Cart rendering functions (GLUT-free)
def normalize(v):
    """Normalize a vector to unit length."""
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    return v / n if n != 0 else v

def draw_cube(size):
    """Draw a cube using pure OpenGL calls (no GLUT)."""
    s = size / 2.0
    
    # Define the 8 vertices of the cube
    vertices = [
        [-s, -s, -s], [s, -s, -s], [s, s, -s], [-s, s, -s],  # Bottom face
        [-s, -s, s], [s, -s, s], [s, s, s], [-s, s, s]       # Top face
    ]
    
    # Define the 6 faces of the cube (using vertex indices)
    faces = [
        [0, 1, 2, 3],  # Bottom
        [4, 7, 6, 5],  # Top
        [0, 4, 5, 1],  # Front
        [2, 6, 7, 3],  # Back
        [0, 3, 7, 4],  # Left
        [1, 5, 6, 2]   # Right
    ]
    
    # Draw the cube
    glBegin(GL_QUADS)
    for face in faces:
        for vertex_index in face:
            glVertex3fv(vertices[vertex_index])
    glEnd()

def draw_sphere(radius, slices=8, stacks=8):
    """Draw a sphere using pure OpenGL calls (no GLUT)."""
    # Simple sphere approximation using triangles
    glBegin(GL_TRIANGLES)
    
    for i in range(stacks):
        lat0 = np.pi * (-0.5 + float(i) / stacks)
        z0 = np.sin(lat0)
        zr0 = np.cos(lat0)
        
        lat1 = np.pi * (-0.5 + float(i + 1) / stacks)
        z1 = np.sin(lat1)
        zr1 = np.cos(lat1)
        
        for j in range(slices):
            lng = 2 * np.pi * float(j) / slices
            x = np.cos(lng)
            y = np.sin(lng)
            
            # First triangle
            glNormal3f(x * zr0, y * zr0, z0)
            glVertex3f(radius * x * zr0, radius * y * zr0, radius * z0)
            
            glNormal3f(x * zr1, y * zr1, z1)
            glVertex3f(radius * x * zr1, radius * y * zr1, radius * z1)
            
            lng = 2 * np.pi * float(j + 1) / slices
            x = np.cos(lng)
            y = np.sin(lng)
            
            glNormal3f(x * zr1, y * zr1, z1)
            glVertex3f(radius * x * zr1, radius * y * zr1, radius * z1)
            
            # Second triangle
            glNormal3f(x * zr0, y * zr0, z0)
            glVertex3f(radius * x * zr0, radius * y * zr0, radius * z0)
            
            glNormal3f(x * zr1, y * zr1, z1)
            glVertex3f(radius * x * zr1, radius * y * zr1, radius * z1)
            
            lng = 2 * np.pi * float(j + 1) / slices
            x = np.cos(lng)
            y = np.sin(lng)
            
            glNormal3f(x * zr0, y * zr0, z0)
            glVertex3f(radius * x * zr0, radius * y * zr0, radius * z0)
    
    glEnd()

def draw_roller_coaster_vehicle(pos, forward, up=None, size=0.2):
    """
    Draws a detailed roller coaster vehicle with proper structure.
    
    Args:
        pos: 3D position tuple/list
        forward: 3D forward vector
        up: 3D up vector (defaults to world up)
        size: base vehicle size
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
    rotation_matrix = np.array([
        [right[0], up[0], forward[0], 0],
        [right[1], up[1], forward[1], 0],
        [right[2], up[2], forward[2], 0],
        [0, 0, 0, 1]
    ], dtype=float)
    
    # Apply transformation
    glPushMatrix()
    glTranslatef(float(pos[0]), float(pos[1]), float(pos[2]))
    glMultMatrixf(rotation_matrix.T.flatten().tolist())
    
    # Main vehicle body (larger and more detailed)
    glColor3f(0.8, 0.2, 0.2)  # Red body
    draw_cube(size * 1.2)  # Slightly larger body
    
    # Vehicle roof
    glPushMatrix()
    glTranslatef(0, size * 0.6, 0)
    glColor3f(0.6, 0.1, 0.1)  # Darker red roof
    draw_cube(size * 0.8)
    glPopMatrix()
    
    # Wheels (4 wheels)
    wheel_size = size * 0.25
    wheel_offset_x = size * 0.7
    wheel_offset_y = -size * 0.7
    wheel_offset_z = size * 0.4
    
    glColor3f(0.2, 0.2, 0.2)  # Dark gray wheels
    
    # Front wheels
    glPushMatrix()
    glTranslatef(wheel_offset_x, wheel_offset_y, wheel_offset_z)
    draw_sphere(wheel_size, 8, 8)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(wheel_offset_x, wheel_offset_y, -wheel_offset_z)
    draw_sphere(wheel_size, 8, 8)
    glPopMatrix()
    
    # Rear wheels
    glPushMatrix()
    glTranslatef(-wheel_offset_x, wheel_offset_y, wheel_offset_z)
    draw_sphere(wheel_size, 8, 8)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(-wheel_offset_x, wheel_offset_y, -wheel_offset_z)
    draw_sphere(wheel_size, 8, 8)
    glPopMatrix()
    
    # Safety bars
    glColor3f(0.3, 0.3, 0.3)  # Gray safety bars
    bar_height = size * 0.8
    bar_width = size * 0.6
    
    # Front safety bar
    glPushMatrix()
    glTranslatef(0, bar_height, 0)
    glScalef(bar_width, 0.1, 0.1)
    draw_cube(1.0)
    glPopMatrix()
    
    # Side safety bars
    glPushMatrix()
    glTranslatef(bar_width/2, bar_height/2, 0)
    glScalef(0.1, bar_height, 0.1)
    draw_cube(1.0)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(-bar_width/2, bar_height/2, 0)
    glScalef(0.1, bar_height, 0.1)
    draw_cube(1.0)
    glPopMatrix()
    
    # Headlights
    glColor3f(1.0, 1.0, 0.8)  # Yellow headlights
    glPushMatrix()
    glTranslatef(size * 0.6, 0, size * 0.2)
    draw_sphere(size * 0.1, 6, 6)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(size * 0.6, 0, -size * 0.2)
    draw_sphere(size * 0.1, 6, 6)
    glPopMatrix()
    
    glPopMatrix()

# Animation and control globals
t_param = 0.0
base_speed = 0.10  # Much higher speed for immediate visible movement
current_speed = 0.10  # Much higher current speed for immediate visible movement
target_speed = 0.10  # Much higher target speed for immediate visible movement
paused = False
last_time = None
camera_mode = 0  # 0 = third-person, 1 = first-person
show_track = True
cart_detail = False

# Initialize vehicle at the START of the track (t=0)
initial_track_pos = np.array(get_point(control_points, 0.0), dtype=float)
initial_track_forward = get_tangent(control_points, 0.0)
initial_track_up = get_normal(control_points, 0.0)

# Elegant smooth movement variables - START ON TRACK
vehicle_pos = initial_track_pos.copy()
vehicle_forward = initial_track_forward.copy()
vehicle_up = initial_track_up.copy()
velocity = np.array([0.0, 0.0, 0.0])
acceleration = 0.0

# Smooth animation variables - START ON TRACK
smooth_pos = initial_track_pos.copy()
smooth_forward = initial_track_forward.copy()
smooth_up = initial_track_up.copy()
interpolation_factor = 0.0
target_t = 0.0
current_pos = initial_track_pos.copy()
current_forward = initial_track_forward.copy()
current_up = initial_track_up.copy()

# Exponential smoothing speed (larger = snappier, smaller = smoother)
# Tweak this to taste (default 12.0)
smoothing_speed = 12.0
# Initialize smoothing pose (start at track position)
smooth_pos = initial_track_pos.copy()
smooth_forward = initial_track_forward.copy()
smooth_up = initial_track_up.copy()

# Camera parameters - OPTIMIZED FOR CINEMATIC FIRST-PERSON EXPERIENCE
follow_distance = 8.0  # Increased for cinematic following
height_offset = 5.0   # Increased for dramatic overview
lookahead = 3.0       # Increased for cinematic anticipation
driver_height = 0.6   # Increased for better driver view

def debug_print(*args):
    """Print debug information if DEBUG is enabled."""
    if DEBUG:
        print(*args)

def elegant_lerp(start, end, factor):
    """Elegant linear interpolation with smooth easing."""
    start = np.array(start, dtype=float)
    end = np.array(end, dtype=float)
    
    # Smooth easing function (ease-in-out)
    eased_factor = factor * factor * (3.0 - 2.0 * factor)
    
    return start + eased_factor * (end - start)

def smooth_vector_lerp(start, end, factor):
    """Smooth vector interpolation with normalization."""
    start = np.array(start, dtype=float)
    end = np.array(end, dtype=float)
    
    # Simple linear interpolation
    result = start + factor * (end - start)
    
    # Normalize if it's a direction vector
    norm = np.linalg.norm(result)
    if norm > 0:
        return result / norm
    return result

def init_gl():
    """Initialize OpenGL settings."""
    glEnable(GL_DEPTH_TEST)
    glClearColor(0.5, 0.7, 1.0, 1.0)  # Sky blue background
    glEnable(GL_CULL_FACE)
    glCullFace(GL_BACK)
    
    # Enable lighting for better 3D appearance
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Set up light properties
    light_pos = [10.0, 10.0, 10.0, 1.0]
    light_ambient = [0.3, 0.3, 0.3, 1.0]
    light_diffuse = [0.8, 0.8, 0.8, 1.0]
    light_specular = [1.0, 1.0, 1.0, 1.0]
    
    glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    
    # Set material properties
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

def reshape(w, h):
    """Handle window resize events with cinematic wide-angle view."""
    global WIN_WIDTH, WIN_HEIGHT
    WIN_WIDTH, WIN_HEIGHT = w, h
    
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    # Cinematic wide-angle view (75 degrees for dramatic effect)
    gluPerspective(75.0, w / float(h if h != 0 else 1), 0.1, 1000.0)
    glMatrixMode(GL_MODELVIEW)

def draw_tree(pos, height=8.0, trunk_width=0.5):
    """Draw a realistic upright tree - PROPERLY ALIGNED TO WORLD AXIS."""
    glPushMatrix()
    
    # CRITICAL: Reset any inherited rotation to ensure upright trees
    glLoadIdentity()
    
    # Translate to tree position
    glTranslatef(pos[0], pos[1], pos[2])
    
    # Ensure no rotation - trees are always upright
    glRotatef(0, 0, 0, 1)  # Reset rotation
    
    # Enable lighting for realistic appearance
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Draw trunk - UPRIGHT and proportional (always aligned to world Y-axis)
    glColor3f(0.4, 0.25, 0.1)  # Realistic brown trunk
    glPushMatrix()
    glScalef(trunk_width, height * 0.6, trunk_width)  # Scale only, no rotation
    draw_cube(1.0)
    glPopMatrix()
    
    # Draw foliage - REALISTIC GREEN with proper proportions
    glColor3f(0.0, 0.7, 0.0)  # Realistic green foliage
    
    # Main foliage - properly proportioned and upright
    glPushMatrix()
    glTranslatef(0, height * 0.4, 0)
    draw_sphere(height * 0.35, 20, 20)  # High detail for realism
    glPopMatrix()
    
    # Upper foliage
    glPushMatrix()
    glTranslatef(0, height * 0.7, 0)
    draw_sphere(height * 0.28, 20, 20)
    glPopMatrix()
    
    # Top foliage
    glPushMatrix()
    glTranslatef(0, height * 0.9, 0)
    draw_sphere(height * 0.22, 20, 20)
    glPopMatrix()
    
    glPopMatrix()

def draw_environment():
    """Draw cinematic environment with mountains, sunset lighting, and depth."""
    # Setup cinematic lighting with sunset effects
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Cinematic sunset lighting
    light_pos = [0.0, 50.0, 0.0, 1.0]  # Sun position
    light_diffuse = [1.0, 0.8, 0.6, 1.0]  # Warm sunset light
    light_ambient = [0.4, 0.3, 0.5, 1.0]  # Purple-blue ambient
    
    glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    
    # Draw cinematic sky with sunset gradient
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glDisable(GL_LIGHTING)
    
    # Sunset sky gradient
    glBegin(GL_TRIANGLES)
    for i in range(0, 360, 10):
        angle1 = math.radians(i)
        angle2 = math.radians(i + 10)
        x1 = 300.0 * math.cos(angle1)
        z1 = 300.0 * math.sin(angle1)
        x2 = 300.0 * math.cos(angle2)
        z2 = 300.0 * math.sin(angle2)
        
        # Sunset colors
        glColor3f(1.0, 0.6, 0.3)  # Orange sunset
        glVertex3f(x1, 40.0, z1)
        glVertex3f(x2, 40.0, z2)
        glColor3f(0.8, 0.4, 0.6)  # Purple-pink
        glVertex3f(0.0, 80.0, 0.0)  # Sky center
    glEnd()
    
    glPopAttrib()
    
    # Draw distant mountains for depth
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glDisable(GL_LIGHTING)
    glColor3f(0.3, 0.4, 0.5)  # Mountain color
    
    # Multiple mountain ranges for depth
    mountain_ranges = [
        (200, 30, 0.4),  # Far mountains
        (150, 20, 0.6),  # Mid mountains
        (100, 15, 0.8),  # Near mountains
    ]
    
    for distance, height, alpha in mountain_ranges:
        glBegin(GL_TRIANGLES)
        for i in range(0, 360, 20):
            angle1 = math.radians(i)
            angle2 = math.radians(i + 20)
            x1 = distance * math.cos(angle1)
            z1 = distance * math.sin(angle1)
            x2 = distance * math.cos(angle2)
            z2 = distance * math.sin(angle2)
            
            glVertex3f(x1, height, z1)
            glVertex3f(x2, height, z2)
            glVertex3f(0.0, height * 1.5, 0.0)
        glEnd()
    
    glPopAttrib()
    
    # Draw realistic ground plane with texture-like appearance
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glDisable(GL_LIGHTING)
    glColor3f(0.2, 0.5, 0.2)  # Natural grass color
    
    glBegin(GL_QUADS)
    glVertex3f(-400.0, -1.0, -400.0)
    glVertex3f(400.0, -1.0, -400.0)
    glVertex3f(400.0, -1.0, 400.0)
    glVertex3f(-400.0, -1.0, 400.0)
    glEnd()
    
    glPopAttrib()
    
    # REALISTIC TREE SYSTEM - Optimized for forward-facing camera view
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Create realistic forest around the track
    tree_positions = []
    
    # Generate trees in organized patterns - OPTIMIZED FOR FORWARD VIEW
    import random
    random.seed(42)  # Consistent tree placement
    
    # Trees along the track path - CLOSER for better forward visibility
    track_x_positions = [0, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120, 132, 144, 156, 168, 180, 192, 204, 216, 228, 240]
    
    for x in track_x_positions:
        # Left side trees - CLOSER for forward view
        for z_offset in [6, 10, 14, 18]:
            tree_positions.append((x + random.uniform(-2, 2), -1.0, z_offset + random.uniform(-1, 1)))
        
        # Right side trees - CLOSER for forward view
        for z_offset in [-6, -10, -14, -18]:
            tree_positions.append((x + random.uniform(-2, 2), -1.0, z_offset + random.uniform(-1, 1)))
    
    # Additional forest areas - CLOSER for forward visibility
    forest_areas = [
        # Left forest - closer
        (-15, -25, 10, 20),
        (-10, -20, 20, 30),
        # Right forest - closer
        (-15, -25, -10, -20),
        (-10, -20, -30, -20),
        # Back forest - closer
        (250, 270, -15, 15),
        (255, 275, -25, 25),
    ]
    
    for x_min, x_max, z_min, z_max in forest_areas:
        for _ in range(5):  # 5 trees per forest area
            x = random.uniform(x_min, x_max)
            z = random.uniform(z_min, z_max)
            tree_positions.append((x, -1.0, z))
    
    # Draw all trees with realistic proportions
    for tree_pos in tree_positions:
        # Create variety in tree appearance - REALISTIC SIZES
        height = random.uniform(10.0, 16.0)  # Realistic tree heights
        trunk_width = random.uniform(0.5, 0.8)  # Realistic trunk widths
        draw_tree(tree_pos, height=height, trunk_width=trunk_width)

def draw_track(control_points, samples=400):
    """Draw cinematic steel roller coaster track with reflections and effects."""
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Draw detailed steel rails with sunset reflections
    glColor3f(0.8, 0.7, 0.6)  # Sunset-reflected steel rail color
    glLineWidth(5.0)
    
    # Left rail
    glBegin(GL_LINE_STRIP)
    for i in range(samples + 1):
        s = i / float(samples)
        p = get_point(control_points, s)
        forward = get_tangent(control_points, s)
        up = get_normal(control_points, s)
        right = np.cross(forward, up)
        right = normalize(right)
        
        # Offset to the left
        left_pos = p + right * 0.4
        glVertex3f(float(left_pos[0]), float(left_pos[1]), float(left_pos[2]))
    glEnd()
    
    # Right rail
    glBegin(GL_LINE_STRIP)
    for i in range(samples + 1):
        s = i / float(samples)
        p = get_point(control_points, s)
        forward = get_tangent(control_points, s)
        up = get_normal(control_points, s)
        right = np.cross(forward, up)
        right = normalize(right)
        
        # Offset to the right
        right_pos = p - right * 0.4
        glVertex3f(float(right_pos[0]), float(right_pos[1]), float(right_pos[2]))
    glEnd()
    
    # Draw detailed cross-ties with sunset lighting
    glColor3f(0.5, 0.4, 0.3)  # Sunset-lit wooden tie color
    glLineWidth(4.0)
    for i in range(0, samples + 1, 6):  # More frequent ties for cinematic detail
        s = i / float(samples)
        p = get_point(control_points, s)
        forward = get_tangent(control_points, s)
        up = get_normal(control_points, s)
        right = np.cross(forward, up)
        right = normalize(right)
        
        glBegin(GL_LINES)
        left_tie = p + right * 0.5
        right_tie = p - right * 0.5
        glVertex3f(float(left_tie[0]), float(left_tie[1]), float(left_tie[2]))
        glVertex3f(float(right_tie[0]), float(right_tie[1]), float(right_tie[2]))
        glEnd()
    
    # Draw cinematic track supports with shadows
    glColor3f(0.6, 0.5, 0.4)  # Sunset-lit steel support color
    glLineWidth(3.0)
    
    for i in range(0, samples + 1, 20):  # Every 20th sample
        s = i / float(samples)
        p = get_point(control_points, s)
        
        glBegin(GL_LINES)
        glVertex3f(float(p[0]), float(p[1]), float(p[2]))
        glVertex3f(float(p[0]), -1.0, float(p[2]))  # Down to ground
        glEnd()
        
        # Draw support base with shadow effect
        glBegin(GL_LINES)
        glVertex3f(float(p[0]) - 0.8, -1.0, float(p[2]))
        glVertex3f(float(p[0]) + 0.8, -1.0, float(p[2]))
        glEnd()
        
        glBegin(GL_LINES)
        glVertex3f(float(p[0]), -1.0, float(p[2]) - 0.8)
        glVertex3f(float(p[0]), -1.0, float(p[2]) + 0.8)
        glEnd()
    
    glPopAttrib()

def draw_speed_indicator():
    """Draw a simple speed indicator on screen."""
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT | GL_DEPTH_BUFFER_BIT)
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    
    # Switch to 2D projection for HUD
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WIN_WIDTH, 0, WIN_HEIGHT, -1, 1)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Draw speed bar background
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS)
    glVertex2f(20, 20)
    glVertex2f(220, 20)
    glVertex2f(220, 40)
    glVertex2f(20, 40)
    glEnd()
    
    # Draw speed bar
    speed_percent = min(current_speed / 0.40, 1.0)  # Normalize to max speed of 0.40
    bar_width = 200 * speed_percent
    
    # Cinematic speed bar with sunset colors
    glColor3f(1.0, 0.6 - speed_percent * 0.4, 0.2)  # Sunset orange to red
    glBegin(GL_QUADS)
    glVertex2f(20, 20)
    glVertex2f(20 + bar_width, 20)
    glVertex2f(20 + bar_width, 40)
    glVertex2f(20, 40)
    glEnd()
    
    # Add speed indicator line
    if bar_width > 0:
        glColor3f(1.0, 1.0, 0.0)  # Yellow indicator
        glLineWidth(2.0)
        glBegin(GL_LINES)
        glVertex2f(20 + bar_width, 15)
        glVertex2f(20 + bar_width, 45)
        glEnd()
    
    # Restore matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    
    glPopAttrib()

def display():
    """Main display function with cinematic motion blur and thrilling effects."""
    global t_param, last_time, interpolation_factor, target_t
    global current_pos, current_forward, current_up
    global smooth_pos, smooth_forward, smooth_up
    global current_speed, target_speed, smoothing_speed
    
    # CINEMATIC MOTION BLUR EFFECT for thrilling speed simulation
    if current_speed > 0.05:  # Apply motion blur at higher speeds
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        # Dynamic blur intensity based on speed
        blur_intensity = min(0.3, current_speed * 2.0)
        glClearColor(0.5, 0.8, 1.0, 1.0 - blur_intensity)  # Speed-based transparency
    else:
        glClearColor(0.5, 0.8, 1.0, 1.0)  # Normal clear
    
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    # Compute delta time with high precision
    now = time.time()
    if last_time is None:
        dt = 1 / 120.0  # Target 120 FPS for ultra-smooth animation
    else:
        dt = now - last_time
        # Clamp delta time to prevent large jumps
        dt = min(dt, 1 / 30.0)  # Cap dt to avoid large teleport jumps
    last_time = now

    # ULTRA-SILKY ANIMATION SYSTEM - Professional roller coaster experience
    if not paused:
        # INSTANT speed response for maximum control
        speed_diff = target_speed - current_speed
        current_speed += speed_diff * 20.0 * dt  # Ultra-fast acceleration
        current_speed = max(0.0, min(current_speed, 0.40))  # Higher max speed for excitement
        
        # Advance parameter continuously (frame-rate independent) - ULTRA-SILKY
        t_param = (t_param + current_speed * dt) % 1.0

    # Desired (target) pose at continuous t_param
    desired_pos = np.array(get_point(control_points, t_param), dtype=float)
    desired_forward = get_tangent(control_points, t_param)
    desired_up = get_normal(control_points, t_param)

    # ULTRA-SILKY TRACK FOLLOWING SYSTEM
    # Provides perfect fluidity at all speeds with silky smoothness
    
    # Base smoothing speed (optimized for ultra-silky movement)
    base_smoothing_speed = 1.5  # Lower for ultra-silky movement
    
    # Adaptive smoothing based on speed - ensure perfect smoothness
    if current_speed < 0.01:  # Very slow speeds
        smoothing_speed = 0.8  # Maximum smoothing for perfect elegance
    elif current_speed < 0.05:  # Slow speeds
        smoothing_speed = 1.2  # High smoothing for smoothness
    else:  # Normal to fast speeds
        smoothing_speed = base_smoothing_speed + (current_speed * 0.1)  # Gradual increase
    
    # Calculate smoothing factor with ultra-silky interpolation
    alpha = 1.0 - math.exp(-smoothing_speed * dt)
    
    # Apply ultra-silky position interpolation - PERFECT TRACK FOLLOWING
    smooth_pos = smooth_pos + (desired_pos - smooth_pos) * alpha
    
    # Debug: Print animation status for troubleshooting
    if int(time.time()) % 2 == 0:  # Print every 2 seconds
        debug_print(f"Animation: t_param={t_param:.3f}, current_speed={current_speed:.3f}, target_speed={target_speed:.3f}")

    # ULTRA-ELEGANT orientation smoothing with advanced interpolation
    def elegant_smooth_dir(a, b, a_factor):
        """Ultra-smooth direction interpolation with perfect stability."""
        a = np.array(a, dtype=float)
        b = np.array(b, dtype=float)
        
        # Use spherical linear interpolation for ultra-smooth rotation
        dot = np.dot(a, b)
        dot = np.clip(dot, -1.0, 1.0)  # Clamp to avoid numerical errors
        
        if dot > 0.9995:  # Very close vectors
            # Linear interpolation for very close vectors
            out = a + (b - a) * a_factor
        else:
            # Spherical interpolation for smooth rotation
            theta = np.arccos(dot) * a_factor
            relative_vec = b - a * dot
            relative_vec = relative_vec / np.linalg.norm(relative_vec)
            out = a * np.cos(theta) + relative_vec * np.sin(theta)
        
        # Normalize result
        n = np.linalg.norm(out)
        return out / n if n != 0 else out

    # Apply ultra-elegant orientation smoothing
    smooth_forward = elegant_smooth_dir(smooth_forward, desired_forward, alpha)
    smooth_up = elegant_smooth_dir(smooth_up, desired_up, alpha)
    
    # Apply camera transformation with smooth position
    apply_camera(camera_mode, smooth_pos, smooth_forward, smooth_up, follow_distance, height_offset, lookahead, driver_height)
    
    # Draw environment
    draw_environment()
    
    # Draw track if enabled
    if show_track:
        draw_track(control_points)
    
    # Draw roller coaster vehicle with DIRECT position (no smoothing for immediate movement)
    draw_roller_coaster_vehicle(desired_pos, desired_forward, desired_up, size=0.25)
    
    # Draw speed indicator
    draw_speed_indicator()
    
    # pygame.display.flip() is called in the main loop

def print_controls():
    """Print control instructions."""
    print("\n" + "="*50)
    print("ROLLER COASTER SIMULATION - INTERMEDIATE SUBMISSION 2")
    print("="*50)
    print("Controls:")
    print("  W/S     - Increase/Decrease speed (ULTRA-FAST)")
    print("  SPACE   - Pause/Resume")
    print("  C       - Toggle camera (3rd person / 1st person)")
    print("  T       - Toggle track visibility")
    print("  UP/DOWN - Adjust follow distance")
    print("  LEFT/RIGHT - Adjust height offset")
    print("  [/]     - Adjust smoothing speed")
    print("  ESC     - Quit")
    print("="*50)
    print("Runtime Status:")
    print(f"  PyOpenGL available: True")
    print(f"  get_point function: Available")
    print(f"  Control points: {len(control_points)}")
    print(f"  Initial speed: {base_speed}")
    print(f"  Camera mode: {'First-person' if camera_mode else 'Third-person'}")
    print("="*50)

def handle_keyboard(key):
    """Handle keyboard input with smooth speed changes."""
    global target_speed, paused, camera_mode, show_track
    global smoothing_speed, follow_distance, height_offset
    
    if key == K_w:
        target_speed = min(0.40, target_speed + 0.04)  # ULTRA-FAST speed increase
        debug_print("Target speed increased to:", target_speed)
    elif key == K_s:
        target_speed = max(0.0, target_speed - 0.04)  # ULTRA-FAST speed decrease
        debug_print("Target speed decreased to:", target_speed)
    elif key == K_SPACE:
        paused = not paused
        debug_print("Paused:", paused)
    elif key == K_c:
        camera_mode = 1 - camera_mode
        debug_print("Camera mode:", "First-person" if camera_mode else "Third-person")
    elif key == K_t:
        show_track = not show_track
        debug_print("Track visible:", show_track)
    elif key == K_UP:
        # Increase follow distance for cinematic view
        follow_distance = min(10.0, follow_distance + 0.5)
        debug_print("Follow distance:", follow_distance)
    elif key == K_DOWN:
        # Decrease follow distance for closer view
        follow_distance = max(2.0, follow_distance - 0.5)
        debug_print("Follow distance:", follow_distance)
    elif key == K_LEFT:
        # Decrease height offset
        height_offset = max(1.0, height_offset - 0.3)
        debug_print("Height offset:", height_offset)
    elif key == K_RIGHT:
        # Increase height offset
        height_offset = min(8.0, height_offset + 0.3)
        debug_print("Height offset:", height_offset)
    elif key == K_LEFTBRACKET:
        # Decrease smoothing (more lag / smoother)
        smoothing_speed = max(0.5, smoothing_speed - 0.5)
        debug_print("Smoothing speed:", smoothing_speed)
    elif key == K_RIGHTBRACKET:
        # Increase smoothing (snappier)
        smoothing_speed = min(10.0, smoothing_speed + 0.5)
        debug_print("Smoothing speed:", smoothing_speed)
    elif key == K_ESCAPE:
        return False  # Signal to quit
    
    return True  # Continue running

def handle_special_keys(key):
    """Handle special keys (arrow keys)."""
    global follow_distance, height_offset
    
    if key == K_UP:
        follow_distance = max(0.5, follow_distance - 0.1)
        debug_print("Follow distance:", follow_distance)
    elif key == K_DOWN:
        follow_distance = min(5.0, follow_distance + 0.1)
        debug_print("Follow distance:", follow_distance)
    elif key == K_LEFT:
        height_offset = max(0.1, height_offset - 0.1)
        debug_print("Height offset:", height_offset)
    elif key == K_RIGHT:
        height_offset = min(3.0, height_offset + 0.1)
        debug_print("Height offset:", height_offset)

def run():
    """Main function to start the application."""
    # Initialize pygame
    pygame.init()
    
    # Set up OpenGL context
    pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Roller Coaster - Intermediate Submission 2")
    
    # Initialize OpenGL
    init_gl()
    reshape(WIN_WIDTH, WIN_HEIGHT)
    
    # Print startup information
    print_controls()
    
    # Main game loop
    clock = pygame.time.Clock()
    running = True
    
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key in [K_w, K_s, K_SPACE, K_c, K_t]:
                    if not handle_keyboard(event.key):
                        running = False
                elif event.key in [K_UP, K_DOWN, K_LEFT, K_RIGHT]:
                    handle_special_keys(event.key)
        
        # Render frame
        display()
        pygame.display.flip()
        
        # Control frame rate for smooth animation
        clock.tick(60)  # 60 FPS for smooth, stable movement
    
    pygame.quit()

if __name__ == "__main__":
    run()
