# camera.py - Camera System and Transformations

## Overview
Handles all camera-related functionality including mode switching, view matrix calculations, and smooth camera transitions. Provides both third-person follow and first-person driver perspectives.

## Main Logic

### Core Camera Function
```python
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
```

### Camera Mode Logic

#### Third-Person Follow Camera (mode = 0)
```python
if mode == 0:  # Third-person follow camera
    eye = pos - forward * follow_distance + up * height_offset
    center = pos + forward * lookahead
```

**How it works:**
- **Eye Position**: Positioned behind the cart at `follow_distance` units back and `height_offset` units up
- **Look Target**: Focuses on a point `lookahead` units ahead of the cart
- **Effect**: Creates a cinematic "chase camera" that follows the cart smoothly

#### First-Person Driver Camera (mode = 1)
```python
else:  # First-person camera
    eye = pos + up * driver_height
    center = pos + forward * lookahead
```

**How it works:**
- **Eye Position**: Positioned at driver's eye level (`driver_height` above cart)
- **Look Target**: Looks forward along the track direction
- **Effect**: Provides immersive driver's perspective

### Vector Normalization
```python
def normalize(v):
    """Normalize a vector to unit length."""
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    return v / n if n != 0 else v
```

**Purpose:**
- Ensures all direction vectors have unit length (magnitude = 1)
- Prevents camera calculations from being affected by vector magnitude
- Handles edge cases where vectors might be zero-length

### Camera Transformation Application
```python
# Apply the camera transformation
gluLookAt(
    float(eye[0]), float(eye[1]), float(eye[2]),      # Eye position
    float(center[0]), float(center[1]), float(center[2]), # Look target
    float(up[0]), float(up[1]), float(up[2])          # Up vector
)
```

**OpenGL Integration:**
- Uses `gluLookAt()` to set up the view matrix
- Converts NumPy arrays to Python floats for OpenGL compatibility
- Establishes the camera's position, target, and orientation

## Camera Parameters

### Third-Person Parameters
- **follow_distance**: How far behind the cart (default: 2.0)
- **height_offset**: How high above the track (default: 1.0)
- **lookahead**: How far ahead to look (default: 0.5)

### First-Person Parameters
- **driver_height**: Height of driver's eyes above cart (default: 0.2)
- **lookahead**: Distance to look ahead (default: 0.5)

### Default World Orientation
- **Up Vector**: `[0.0, 1.0, 0.0]` (Y-axis points up)
- **Forward**: Track tangent direction
- **Right**: Cross product of forward and up vectors

## Mathematical Concepts

### Vector Mathematics
The camera system relies heavily on 3D vector operations:

1. **Position Vectors**: 3D coordinates (x, y, z)
2. **Direction Vectors**: Normalized vectors indicating orientation
3. **Cross Products**: Used to calculate right vectors from forward and up

### Coordinate System
- **World Space**: Global coordinate system
- **Camera Space**: Local coordinate system relative to camera
- **View Matrix**: Transformation from world to camera space

### Camera Positioning Formula
```python
# Third-person camera
eye = cart_position - cart_forward * follow_distance + world_up * height_offset
center = cart_position + cart_forward * lookahead

# First-person camera  
eye = cart_position + world_up * driver_height
center = cart_position + cart_forward * lookahead
```

## Integration with Main Application

### Usage in main.py
```python
# Apply camera transformation with smooth position
apply_camera(camera_mode, smooth_pos, smooth_forward, smooth_up, 
             follow_distance, height_offset, lookahead, driver_height)
```

### Camera Mode Switching
The camera mode is toggled via keyboard input:
```python
elif key == K_c:
    camera_mode = 1 - camera_mode  # Toggle between 0 and 1
    debug_print("Camera mode:", "First-person" if camera_mode else "Third-person")
```

## Performance Considerations

### Efficient Calculations
- **Vector Normalization**: Only when necessary
- **Matrix Operations**: Leverages OpenGL's optimized `gluLookAt()`
- **Minimal State Changes**: Camera parameters are set once per frame

### Smooth Transitions
The camera system works with the main animation's smoothing system:
- **Smooth Position**: Camera follows the smoothed cart position
- **Smooth Orientation**: Camera uses smoothed forward and up vectors
- **Consistent Framing**: Maintains stable view during rapid movements

## Error Handling

### Edge Cases
- **Zero Vectors**: Normalization function handles zero-length vectors
- **Invalid Orientations**: Fallback to world up vector if needed
- **Extreme Positions**: Camera parameters are clamped to reasonable ranges

### Debugging Support
- **Verbose Output**: Optional debug prints for camera mode changes
- **Parameter Validation**: Ensures camera parameters are within valid ranges

## Future Enhancements

Potential improvements could include:
- **Smooth Camera Transitions**: Interpolate between camera modes
- **Camera Shake**: Add subtle movement for realism
- **Multiple Camera Angles**: Additional predefined viewpoints
- **Camera Constraints**: Prevent camera from going underground or too far away

This camera system provides the foundation for immersive 3D navigation, allowing users to experience the roller coaster from multiple perspectives while maintaining smooth, natural movement.
