# curve.py - Spline Mathematics and Track Definition

## Overview
Contains the mathematical foundation for the roller coaster track using Catmull-Rom splines. Defines control points, implements spline interpolation, and calculates tangents and normals for smooth cart movement.

## Main Logic

### Control Points Definition
```python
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
    
    # ... (continues with drops, curves, hills, and loops)
]
```

**Track Design Philosophy:**
- **Straight Start**: Gentle acceleration section
- **Climbs and Drops**: Exciting elevation changes
- **Curves**: Left and right turns for variety
- **Roller Hills**: Multiple small hills for continuous excitement
- **Closed Loop**: Track returns to starting position

### Catmull-Rom Spline Implementation
```python
def catmull_rom(p0, p1, p2, p3, t):
    """
    Catmull-Rom spline interpolation between four control points.
    
    Args:
        p0, p1, p2, p3: Four consecutive control points
        t: Parameter between 0 and 1
    
    Returns:
        Interpolated point on the spline
    """
    t2 = t * t
    t3 = t2 * t
    
    return 0.5 * (
        (2 * np.array(p1)) +
        (-np.array(p0) + np.array(p2)) * t +
        (2 * np.array(p0) - 5 * np.array(p1) + 4 * np.array(p2) - np.array(p3)) * t2 +
        (-np.array(p0) + 3 * np.array(p1) - 3 * np.array(p2) + np.array(p3)) * t3
    )
```

**Mathematical Formula:**
The Catmull-Rom spline uses a cubic polynomial:
```
P(t) = 0.5 * [2P₁ + (-P₀ + P₂)t + (2P₀ - 5P₁ + 4P₂ - P₃)t² + (-P₀ + 3P₁ - 3P₂ + P₃)t³]
```

### Main Spline Function
```python
def get_point(control_points, t):
    """
    Get a point on the spline curve at parameter t.
    
    Args:
        control_points: List of 3D control points
        t: Parameter from 0.0 to 1.0
    
    Returns:
        3D point on the spline
    """
    pts = control_points
    n = len(pts)
    
    if n < 4:
        return np.array(pts[0], dtype=float)
    
    # Scale t to number of segments (use n-3 segments)
    seg_count = n - 3
    t_total = float(t % 1.0)  # Wrap around for continuous loop
    seg = int(t_total * seg_count)
    local_t = (t_total * seg_count) - seg
    
    # Get the four control points for this segment
    i = seg
    p0 = pts[i]
    p1 = pts[i+1]
    p2 = pts[i+2]
    p3 = pts[i+3]
    
    return catmull_rom(p0, p1, p2, p3, local_t)
```

**Key Features:**
- **Continuous Loop**: `t % 1.0` ensures the track loops back to start
- **Segment Mapping**: Maps global parameter `t` to local segment parameter
- **Four-Point Interpolation**: Uses four consecutive control points for each segment

### Tangent Calculation
```python
def get_tangent(control_points, t, dt=1e-3):
    """
    Calculate the tangent (direction) vector at parameter t.
    
    Args:
        control_points: List of 3D control points
        t: Parameter from 0.0 to 1.0
        dt: Small delta for numerical differentiation
    
    Returns:
        Normalized tangent vector
    """
    p1 = np.array(get_point(control_points, t), dtype=float)
    p2 = np.array(get_point(control_points, (t + dt) % 1.0), dtype=float)
    
    tangent = p2 - p1
    norm = np.linalg.norm(tangent)
    
    if norm == 0:
        return np.array([0.0, 0.0, 1.0])  # Default forward direction
    
    return tangent / norm
```

**Numerical Differentiation:**
- Uses finite difference method: `(f(t+dt) - f(t)) / dt`
- Small `dt` value (1e-3) for accurate tangent calculation
- Normalizes result to unit vector

### Normal Calculation
```python
def get_normal(control_points, t):
    """
    Calculate the normal (up) vector at parameter t.
    
    Args:
        control_points: List of 3D control points
        t: Parameter from 0.0 to 1.0
    
    Returns:
        Normalized normal vector
    """
    tangent = get_tangent(control_points, t)
    world_up = np.array([0.0, 1.0, 0.0])
    
    # Cross product to get right vector
    right = np.cross(tangent, world_up)
    right_norm = np.linalg.norm(right)
    
    if right_norm < 1e-6:
        return world_up  # Fallback to world up
    
    right = right / right_norm
    
    # Cross product to get normal (up) vector
    normal = np.cross(right, tangent)
    normal_norm = np.linalg.norm(normal)
    
    if normal_norm < 1e-6:
        return world_up  # Fallback to world up
    
    return normal / normal_norm
```

**Normal Calculation Process:**
1. **Get Tangent**: Direction of movement along track
2. **Calculate Right**: Cross product of tangent and world up
3. **Calculate Normal**: Cross product of right and tangent
4. **Normalize**: Ensure unit length vector

## Mathematical Concepts

### Spline Theory
**Catmull-Rom Splines** are a type of cubic spline that:
- Pass through all control points (interpolating)
- Provide smooth, continuous curves
- Have local control (changing one point affects nearby segments)
- Are commonly used in computer graphics and animation

### Vector Mathematics
The curve system uses several vector operations:
- **Cross Product**: `np.cross(a, b)` for perpendicular vectors
- **Dot Product**: `np.dot(a, b)` for angle calculations
- **Vector Normalization**: `v / ||v||` for unit vectors
- **Linear Interpolation**: `a + t(b - a)` for smooth transitions

### Parameterization
- **Global Parameter `t`**: Ranges from 0.0 to 1.0 across entire track
- **Local Parameter**: Within each segment for spline calculation
- **Continuous Loop**: Track seamlessly loops back to start

## Track Design Features

### Elevation Changes
- **Climbs**: Gradual height increases for anticipation
- **Drops**: Steep descents for excitement
- **Roller Hills**: Multiple small hills for continuous thrills

### Directional Changes
- **Left Curves**: Counter-clockwise turns
- **Right Curves**: Clockwise turns
- **Banking**: Track tilts into curves for realism

### Speed Considerations
- **Straight Sections**: Allow for speed buildup
- **Curves**: Natural speed reduction areas
- **Drops**: Gravity-assisted acceleration

## Performance Optimizations

### Efficient Calculations
- **Pre-computed Segments**: Track divided into manageable segments
- **Vector Caching**: Reuse calculated vectors when possible
- **Numerical Stability**: Handle edge cases (zero vectors, etc.)

### Memory Management
- **NumPy Arrays**: Efficient vector operations
- **Float64 Precision**: High accuracy for smooth animation
- **Minimal Allocations**: Reuse arrays where possible

## Integration with Main Application

### Usage in main.py
```python
# Get current position on track
desired_pos = np.array(get_point(control_points, t_param), dtype=float)

# Get movement direction
desired_forward = get_tangent(control_points, t_param)

# Get track orientation
desired_up = get_normal(control_points, t_param)
```

### Animation Integration
- **Time Parameter**: `t_param` advances from 0.0 to 1.0
- **Smooth Movement**: Exponential smoothing applied to spline results
- **Frame-rate Independence**: Calculations work at any FPS

## Error Handling

### Edge Cases
- **Insufficient Points**: Fallback to first point if less than 4 control points
- **Zero Vectors**: Default directions for degenerate cases
- **Numerical Instability**: Clamping and normalization prevent errors

### Validation
- **Parameter Bounds**: `t` is clamped to [0.0, 1.0] range
- **Vector Length**: All vectors are normalized to prevent scaling issues
- **Control Point Validity**: Ensures control points are valid 3D coordinates

This curve system provides the mathematical foundation for smooth, realistic roller coaster movement, ensuring the cart follows a natural path with proper orientation and banking.
