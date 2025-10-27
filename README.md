# Roller Coaster Simulation - Intermediate Submission 2

A 3D roller coaster simulation built with Python and PyOpenGL, featuring smooth cart animation, dual camera modes, and interactive controls.

## Features

- **Smooth Cart Animation**: Cart moves along a Catmull-Rom spline track with realistic physics
- **Dual Camera Modes**: 
  - Third-person follow camera (behind the cart)
  - First-person camera (from driver's perspective)
- **Interactive Controls**: Speed adjustment, pause/resume, camera switching
- **3D Environment**: Ground plane, sky elements, and track visualization
- **Real-time Speed Indicator**: Visual speed bar on screen
- **Track Visualization**: Optional track rendering with support structures

## Requirements

- Python 3.9 or higher
- PyOpenGL 3.1.0 or higher
- NumPy 1.21.0 or higher
- Pillow 8.0.0 or higher (for texture support)
- Pygame 2.0.0 or higher (for Windows compatibility)

## Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the simulation**:
   ```bash
   python main.py
   ```

### Troubleshooting GLUT Issues
The main.py now uses pygame instead of GLUT for better Windows compatibility. If you still encounter issues, ensure pygame is installed:
```bash
pip install pygame
```

## Controls

| Key | Action |
|-----|--------|
| `W` | Increase speed |
| `S` | Decrease speed |
| `SPACE` | Pause/Resume animation |
| `C` | Toggle camera mode (3rd person ↔ 1st person) |
| `T` | Toggle track visibility |
| `↑/↓` | Adjust follow distance (3rd person camera) |
| `←/→` | Adjust height offset (3rd person camera) |
| `ESC` | Quit application |

## Project Structure

```
Project-Assignment-2/
├── main.py              # Main application entry point (pygame-based)
├── curve.py             # Catmull-Rom spline implementation
├── camera.py            # Camera utilities (3rd/1st person)
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Technical Details

### Animation System
- **Time-based parameterization**: Uses `t ∈ [0,1)` for position along the track
- **Smooth interpolation**: Catmull-Rom splines ensure smooth curves
- **Realistic physics**: Speed affects animation rate, not position jumps
- **Pause/Resume**: Maintains state during pause

### Camera System
- **Third-person mode**: Follows cart from behind with adjustable distance and height
- **First-person mode**: Driver's eye view with realistic positioning
- **Smooth transitions**: Instant switching between modes
- **Dynamic orientation**: Camera automatically orients based on track direction

### Track Generation
- **Control points**: 13 predefined points creating an interesting roller coaster layout
- **Catmull-Rom splines**: Smooth interpolation between control points
- **Tangent calculation**: Numerical differentiation for forward direction
- **Normal calculation**: Cross product for up direction

### Rendering Features
- **3D cart**: Oriented cube that faces the direction of travel
- **Track visualization**: Black line strip with gray support structures
- **Environment**: Ground plane and distant sky elements
- **Lighting**: Basic OpenGL lighting for 3D appearance
- **HUD elements**: Speed indicator overlay

## Customization

### Adding Your Own Track
Modify the `DEFAULT_CONTROL_POINTS` in `curve.py`:

```python
DEFAULT_CONTROL_POINTS = [
    (x1, y1, z1),  # Start point
    (x2, y2, z2),  # Control points
    # ... add more points
    (xn, yn, zn),  # End point
]
```

### Adjusting Camera Parameters
Modify camera settings in `main.py`:

```python
follow_distance = 2.0    # Distance behind cart (3rd person)
height_offset = 1.0      # Height above track (3rd person)
lookahead = 0.5          # How far ahead to look
driver_height = 0.2      # Eye height above cart (1st person)
```

### Changing Cart Appearance
Modify cart properties in `cart.py`:

```python
def draw_cart_at(pos, forward, up=None, size=0.2):
    # Change size, colors, or add more details
```

## Troubleshooting

### Common Issues

1. **"No module named OpenGL"**
   - Solution: Install PyOpenGL: `pip install PyOpenGL PyOpenGL_accelerate`

2. **GLUT errors on Windows**
   - Solution: Install freeglut and ensure DLLs are in PATH
   - Alternative: Use conda: `conda install freeglut`

3. **Cart not visible**
   - Solution: Increase cart size or adjust camera parameters
   - Check if track is visible (press 'T' to toggle)

4. **Poor performance**
   - Solution: Reduce track samples in `draw_track()` function
   - Disable cart detail mode (press 'D')

5. **Import errors**
   - Solution: Ensure all files are in the same directory
   - Check Python version compatibility

### Debug Mode
Enable debug output by setting `DEBUG = True` in `main.py`:

```python
DEBUG = True  # Enable debug prints
```

## Integration with Existing Projects

This implementation is designed to integrate with existing PyOpenGL projects:

1. **Preserve existing code**: The modular design allows you to keep your existing skybox, heightmap, or other rendering code
2. **Import existing functions**: Add calls to your existing rendering functions in the `display()` function
3. **Use existing get_point**: If you have an existing `get_point()` function, replace the import in `main.py`

### Example Integration
```python
# In display() function, add your existing rendering:
def display():
    # ... existing code ...
    
    # Add your existing rendering calls here:
    draw_skybox()      # Your existing skybox function
    draw_heightmap()   # Your existing heightmap function
    
    # ... rest of the code ...
```

## Performance Notes

- **Frame rate**: Targets 60 FPS with smooth animation
- **Memory usage**: Minimal - no large textures or models
- **CPU usage**: Low - simple mathematical calculations
- **GPU usage**: Basic OpenGL operations

## Future Enhancements

Potential improvements for advanced submissions:

- **Arc-length parameterization**: Constant speed regardless of curve tightness
- **Multiple carts**: Support for multiple carts on the same track
- **Sound effects**: Audio feedback for speed and movement
- **Particle effects**: Sparks, smoke, or environmental effects
- **Advanced lighting**: Dynamic shadows and reflections
- **Texture mapping**: Apply textures to cart and track
- **Physics simulation**: Realistic cart physics with momentum

## Credits

- **Author**: AI Assistant
- **Purpose**: Intermediate Submission 2 for Roller Coaster Simulation
- **Technologies**: Python, PyOpenGL, NumPy
- **Algorithm**: Catmull-Rom spline interpolation

## License

This project is created for educational purposes as part of a university assignment.
