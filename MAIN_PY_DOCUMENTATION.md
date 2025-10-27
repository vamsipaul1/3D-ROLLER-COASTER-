# main.py - Core Application Logic

## Overview
The main application file that orchestrates the entire roller coaster simulation. Contains the rendering engine, animation system, input handling, and 3D object drawing functions.

## Main Logic Flow

### 1. Initialization Phase
```python
# Configuration
DEBUG = False
WIN_WIDTH = 1024
WIN_HEIGHT = 768

# Animation and control globals
t_param = 0.0          # Time parameter along spline (0.0 to 1.0)
base_speed = 0.05      # Base movement speed
current_speed = 0.05   # Current actual speed
target_speed = 0.05    # Target speed (for smooth acceleration)
paused = False         # Animation pause state
camera_mode = 0        # 0=third-person, 1=first-person
```

### 2. Vehicle Initialization
```python
# Initialize vehicle at the START of the track (t=0)
initial_track_pos = np.array(get_point(control_points, 0.0), dtype=float)
initial_track_forward = get_tangent(control_points, 0.0)
initial_track_up = get_normal(control_points, 0.0)

# Initialize smoothing pose (start at track position)
smooth_pos = initial_track_pos.copy()
smooth_forward = initial_track_forward.copy()
smooth_up = initial_track_up.copy()
```

### 3. Core Animation System
The animation system uses exponential smoothing for natural movement:

```python
def display():
    # Compute delta time for frame-rate independent animation
    now = time.time()
    if last_time is None:
        dt = 1 / 120.0  # Target 120 FPS
    else:
        dt = now - last_time
        dt = min(dt, 1 / 30.0)  # Cap dt to avoid large jumps
    
    # Animation system
    if not paused:
        # Smooth speed changes
        speed_diff = target_speed - current_speed
        current_speed += speed_diff * 4.0 * dt  # Smooth acceleration
        current_speed = max(0.0, min(current_speed, 0.15))  # Reasonable max speed
        
        # Advance parameter continuously (frame-rate independent)
        t_param = (t_param + current_speed * dt) % 1.0

    # Get desired pose at current time parameter
    desired_pos = np.array(get_point(control_points, t_param), dtype=float)
    desired_forward = get_tangent(control_points, t_param)
    desired_up = get_normal(control_points, t_param)

    # Apply exponential smoothing for smooth movement
    alpha = 1.0 - math.exp(-smoothing_speed * dt)
    
    # Apply position smoothing
    smooth_pos = smooth_pos + (desired_pos - smooth_pos) * alpha
    
    # Apply orientation smoothing
    smooth_forward = smooth_vector_lerp(smooth_forward, desired_forward, alpha)
    smooth_up = smooth_vector_lerp(smooth_up, desired_up, alpha)
```

### 4. Rendering Pipeline
The rendering follows a specific order for proper 3D visualization:

```python
def display():
    # 1. Clear buffers and set up projection
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    # 2. Calculate animation and smoothing
    # ... (animation code above)
    
    # 3. Apply camera transformation
    apply_camera(camera_mode, smooth_pos, smooth_forward, smooth_up, 
                 follow_distance, height_offset, lookahead, driver_height)
    
    # 4. Draw environment (sky, ground, trees)
    draw_environment()
    
    # 5. Draw track if enabled
    if show_track:
        draw_track(control_points)
    
    # 6. Draw roller coaster vehicle
    draw_roller_coaster_vehicle(smooth_pos, smooth_forward, smooth_up, size=0.25)
    
    # 7. Draw speed indicator
    draw_speed_indicator()
```

## Key Functions

### draw_environment()
Creates the 3D world around the track:
- **Sky Dome**: Blue gradient background using triangle strips
- **Ground Plane**: Green grass texture using quad primitives
- **Trees**: Procedurally placed 3D trees with varied heights

### draw_track(control_points, samples=200)
Renders the roller coaster track:
- **Double Rails**: Left and right steel rails offset from centerline
- **Cross-ties**: Wooden ties connecting the rails
- **Supports**: Vertical posts supporting the track structure

### draw_roller_coaster_vehicle(pos, forward, up, size=0.25)
Draws the 3D cart at the specified position and orientation:
- **Orientation**: Cart faces the forward direction using rotation matrix
- **Realistic Proportions**: Detailed vehicle with wheels, body, and details
- **Dynamic Positioning**: Follows track curves and banking

### handle_keyboard(key)
Processes user input for real-time control:
- **W/S**: Speed increase/decrease with smooth acceleration
- **SPACE**: Pause/resume animation
- **C**: Toggle between camera modes
- **T**: Toggle track visibility
- **ESC**: Quit application

## Mathematical Concepts

### Exponential Smoothing
Used for natural movement interpolation:
```python
alpha = 1.0 - math.exp(-smoothing_speed * dt)
smooth_value = smooth_value + (target_value - smooth_value) * alpha
```

### Vector Interpolation
Smooth orientation changes using normalized vectors:
```python
def smooth_vector_lerp(a, b, t):
    """Smooth interpolation between two normalized vectors."""
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    
    # Linear interpolation
    result = a + (b - a) * t
    
    # Normalize to maintain unit length
    norm = np.linalg.norm(result)
    return result / norm if norm != 0 else result
```

### Frame-rate Independence
All movement calculations use delta time to ensure consistent speed regardless of FPS:
```python
# Advance parameter continuously (frame-rate independent)
t_param = (t_param + current_speed * dt) % 1.0
```

## Performance Optimizations

1. **Double Buffering**: Smooth rendering without flicker
2. **Frame-rate Capping**: Consistent 60 FPS for stable animation
3. **Efficient Vector Operations**: NumPy for fast mathematical calculations
4. **Minimal Draw Calls**: Optimized rendering pipeline
5. **Delta Time Clamping**: Prevents large time jumps from causing teleportation

## Error Handling

- **Graceful Degradation**: Falls back to default values if calculations fail
- **Input Validation**: Clamps speed and camera parameters to safe ranges
- **Debug Mode**: Optional verbose output for troubleshooting

This file serves as the central nervous system of the roller coaster simulation, coordinating all subsystems to create a smooth, interactive 3D experience.
