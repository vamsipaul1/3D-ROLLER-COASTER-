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
from spline_loader import load_spline_file, create_sample_spline_files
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
base_speed = 0.05
current_speed = 0.05
target_speed = 0.05
paused = False
last_time = None
camera_mode = 0  # 0 = third-person, 1 = first-person
show_track = True
cart_detail = False

# Load spline file if provided, otherwise use default
current_control_points = control_points
spline_filename = None

# Check for command line arguments for spline file
import sys
if len(sys.argv) > 1:
    spline_filename = sys.argv[1]
    loaded_points = load_spline_file(spline_filename)
    if loaded_points:
        current_control_points = loaded_points
        print(f"Using spline file: {spline_filename}")
    else:
        print(f"Failed to load {spline_filename}, using default track")
else:
    print("No spline file provided, using default track")
    print("Usage: python main.py [spline_file.txt]")

# Initialize vehicle at the START of the track (t=0)
initial_track_pos = np.array(get_point(current_control_points, 0.0), dtype=float)
initial_track_forward = get_tangent(current_control_points, 0.0)
initial_track_up = get_normal(current_control_points, 0.0)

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

# Camera parameters
follow_distance = 2.0
height_offset = 1.0
lookahead = 0.5
driver_height = 0.2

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
    gluPerspective(60.0, w / float(h if h != 0 else 1), 0.1, 500.0)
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
    """Draw simple environment with basic sky and ground."""
    # Draw simple sky background
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glDisable(GL_LIGHTING)
    glColor3f(0.5, 0.8, 1.0)  # Blue sky
    
    # Draw sky dome
    glBegin(GL_TRIANGLES)
    for i in range(0, 360, 10):
        angle1 = math.radians(i)
        angle2 = math.radians(i + 10)
        x1 = 200.0 * math.cos(angle1)
        z1 = 200.0 * math.sin(angle1)
        x2 = 200.0 * math.cos(angle2)
        z2 = 200.0 * math.sin(angle2)
        
        glVertex3f(x1, 30.0, z1)
        glVertex3f(x2, 30.0, z2)
        glVertex3f(0.0, 50.0, 0.0)  # Sky center
    glEnd()
    
    glPopAttrib()
    
    # Draw simple ground plane
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glDisable(GL_LIGHTING)
    glColor3f(0.3, 0.5, 0.2)  # Green ground
    
    glBegin(GL_QUADS)
    glVertex3f(-300.0, -1.0, -300.0)
    glVertex3f(300.0, -1.0, -300.0)
    glVertex3f(300.0, -1.0, 300.0)
    glVertex3f(-300.0, -1.0, 300.0)
    glEnd()
    
    glPopAttrib()
    
    # Simple tree placement
    import random
    random.seed(42)  # Consistent tree placement
    
    # Place a few simple trees around the track
    tree_positions = [
        (-10, 0, 10), (10, 0, -10), (50, 0, 15), (80, 0, -15),
        (120, 0, 12), (150, 0, -12), (200, 0, 8), (230, 0, -8)
    ]
    
    for pos in tree_positions:
        tree_pos = np.array(pos)
        height = random.uniform(6.0, 10.0)
        trunk_width = random.uniform(0.3, 0.5)
        draw_tree(tree_pos, height=height, trunk_width=trunk_width)

def draw_track(control_points, samples=200):
    """Draw textured roller coaster track with proper lighting and normals."""
    glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Set up track materials
    track_material = [0.7, 0.7, 0.7, 1.0]  # Steel rail material
    tie_material = [0.4, 0.3, 0.2, 1.0]     # Wooden tie material
    
    # Draw textured steel rails with proper normals
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, track_material)
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 50.0)
    
    # Left rail - textured cylinder
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(samples + 1):
        s = i / float(samples)
        p = get_point(control_points, s)
        forward = get_tangent(control_points, s)
        up = get_normal(control_points, s)
        right = np.cross(forward, up)
        right = normalize(right)
        
        # Create rail cross-section
        rail_radius = 0.05
        left_pos = p + right * 0.3
        
        # Top and bottom of rail
        glNormal3f(float(right[0]), float(right[1]), float(right[2]))
        glVertex3f(float(left_pos[0] + right[0] * rail_radius), 
                   float(left_pos[1] + right[1] * rail_radius), 
                   float(left_pos[2] + right[2] * rail_radius))
        glVertex3f(float(left_pos[0] - right[0] * rail_radius), 
                   float(left_pos[1] - right[1] * rail_radius), 
                   float(left_pos[2] - right[2] * rail_radius))
    glEnd()
    
    # Right rail - textured cylinder
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(samples + 1):
        s = i / float(samples)
        p = get_point(control_points, s)
        forward = get_tangent(control_points, s)
        up = get_normal(control_points, s)
        right = np.cross(forward, up)
        right = normalize(right)
        
        # Create rail cross-section
        rail_radius = 0.05
        right_pos = p - right * 0.3
        
        # Top and bottom of rail
        glNormal3f(float(-right[0]), float(-right[1]), float(-right[2]))
        glVertex3f(float(right_pos[0] - right[0] * rail_radius), 
                   float(right_pos[1] - right[1] * rail_radius), 
                   float(right_pos[2] - right[2] * rail_radius))
        glVertex3f(float(right_pos[0] + right[0] * rail_radius), 
                   float(right_pos[1] + right[1] * rail_radius), 
                   float(right_pos[2] + right[2] * rail_radius))
    glEnd()
    
    # Draw textured wooden cross-ties with proper normals
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, tie_material)
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 10.0)
    
    for i in range(0, samples + 1, 8):
        s = i / float(samples)
        p = get_point(control_points, s)
        forward = get_tangent(control_points, s)
        up = get_normal(control_points, s)
        right = np.cross(forward, up)
        right = normalize(right)
        
        # Draw textured cross-tie
        left_pos = p + right * 0.35
        right_pos = p - right * 0.35
        tie_height = 0.1
        
        # Cross-tie top face
        glBegin(GL_QUADS)
        glNormal3f(float(up[0]), float(up[1]), float(up[2]))
        glVertex3f(float(left_pos[0]), float(left_pos[1] + tie_height), float(left_pos[2]))
        glVertex3f(float(right_pos[0]), float(right_pos[1] + tie_height), float(right_pos[2]))
        glVertex3f(float(right_pos[0]), float(right_pos[1]), float(right_pos[2]))
        glVertex3f(float(left_pos[0]), float(left_pos[1]), float(left_pos[2]))
        glEnd()
        
        # Cross-tie sides
        glBegin(GL_QUADS)
        glNormal3f(float(right[0]), float(right[1]), float(right[2]))
        glVertex3f(float(left_pos[0]), float(left_pos[1]), float(left_pos[2]))
        glVertex3f(float(left_pos[0]), float(left_pos[1] + tie_height), float(left_pos[2]))
        glVertex3f(float(right_pos[0]), float(right_pos[1] + tie_height), float(right_pos[2]))
        glVertex3f(float(right_pos[0]), float(right_pos[1]), float(right_pos[2]))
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
    speed_percent = min(current_speed / 0.15, 1.0)  # Normalize to max speed
    bar_width = 200 * speed_percent
    
    glColor3f(1.0 - speed_percent, speed_percent, 0.0)  # Red to green
    glBegin(GL_QUADS)
    glVertex2f(20, 20)
    glVertex2f(20 + bar_width, 20)
    glVertex2f(20 + bar_width, 40)
    glVertex2f(20, 40)
    glEnd()
    
    # Restore matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    
    glPopAttrib()

def display():
    """Main display function."""
    global t_param, last_time, interpolation_factor, target_t
    global current_pos, current_forward, current_up
    global smooth_pos, smooth_forward, smooth_up
    global current_speed, target_speed, smoothing_speed
    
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

    # Animation system
    if not paused:
        # Smooth speed changes
        speed_diff = target_speed - current_speed
        current_speed += speed_diff * 4.0 * dt  # Smooth acceleration
        current_speed = max(0.0, min(current_speed, 0.15))  # Reasonable max speed
        
        # Advance parameter continuously (frame-rate independent)
        t_param = (t_param + current_speed * dt) % 1.0

    # Desired (target) pose at continuous t_param
    desired_pos = np.array(get_point(current_control_points, t_param), dtype=float)
    desired_forward = get_tangent(current_control_points, t_param)
    desired_up = get_normal(current_control_points, t_param)

    # Apply exponential smoothing for smooth movement
    alpha = 1.0 - math.exp(-smoothing_speed * dt)
    
    # Apply position smoothing
    smooth_pos = smooth_pos + (desired_pos - smooth_pos) * alpha
    
    # Apply orientation smoothing
    smooth_forward = smooth_vector_lerp(smooth_forward, desired_forward, alpha)
    smooth_up = smooth_vector_lerp(smooth_up, desired_up, alpha)
    
    # Apply camera transformation with smooth position
    apply_camera(camera_mode, smooth_pos, smooth_forward, smooth_up, follow_distance, height_offset, lookahead, driver_height)
    
    # Draw environment
    draw_environment()
    
    # Draw track if enabled
    if show_track:
        draw_track(current_control_points)
    
    # Draw roller coaster vehicle
    draw_roller_coaster_vehicle(smooth_pos, smooth_forward, smooth_up, size=0.25)
    
    # Draw speed indicator
    draw_speed_indicator()
    
    # pygame.display.flip() is called in the main loop

def print_controls():
    """Print control instructions."""
    print("\n" + "="*50)
    print("ROLLER COASTER SIMULATION - INTERMEDIATE SUBMISSION 2")
    print("="*50)
    print("Controls:")
    print("  W/S     - Increase/Decrease speed")
    print("  SPACE   - Pause/Resume")
    print("  C       - Toggle camera (3rd person / 1st person)")
    print("  T       - Toggle track visibility")
    print("  ESC     - Quit")
    print("="*50)
    print("Runtime Status:")
    print(f"  PyOpenGL available: True")
    print(f"  get_point function: Available")
    print(f"  Control points: {len(current_control_points)}")
    print(f"  Spline file: {spline_filename if spline_filename else 'Default track'}")
    print(f"  Initial speed: {base_speed}")
    print(f"  Camera mode: {'First-person' if camera_mode else 'Third-person'}")
    print("="*50)

def handle_keyboard(key):
    """Handle keyboard input with smooth speed changes."""
    global target_speed, paused, camera_mode, show_track
    global smoothing_speed, follow_distance, height_offset
    
    if key == K_w:
        target_speed = min(0.15, target_speed + 0.01)  # Speed increase
        debug_print("Target speed increased to:", target_speed)
    elif key == K_s:
        target_speed = max(0.0, target_speed - 0.01)  # Speed decrease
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
