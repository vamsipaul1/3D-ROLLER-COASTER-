# Roller Coaster Simulation - Intermediate Submission 2

A 3D roller coaster simulation built with Python and PyOpenGL, featuring smooth cart animation, dual camera modes, and interactive controls.

## 🎢 Project Overview

This project upgrades a basic PyOpenGL scene into a fully interactive roller coaster simulation. The cart moves smoothly along a Catmull-Rom spline track with realistic physics, while users can control speed, switch camera perspectives, and enjoy a complete 3D experience.

## 🚀 Features

### Core Functionality
- **Smooth Cart Animation**: Cart moves along a mathematical spline curve with realistic physics
- **Dual Camera Modes**: 
  - Third-person follow camera (behind the cart)
  - First-person driver camera (from cart perspective)
- **Interactive Controls**: Real-time speed adjustment and camera switching
- **3D Environment**: Sky dome, ground plane, and procedural trees
- **Track Visualization**: Double-railed track with cross-ties

### Technical Features
- **Frame-rate Independent Animation**: Smooth movement regardless of FPS
- **Exponential Smoothing**: Natural, physics-based cart movement
- **Vector Mathematics**: Proper orientation and tangent calculations
- **Cross-platform Compatibility**: Works on Windows, Mac, and Linux

## 📁 Project Structure

```
Project-Assignment-2/
├── main.py              # Main application and rendering engine
├── camera.py            # Camera system and transformations
├── curve.py             # Spline mathematics and track definition
├── requirements.txt     # Python dependencies
└── README.md           # This documentation
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Git (for version control)

### Step-by-Step Project Development

#### Phase 1: Initial Project Setup
```bash
# Navigate to project directory
cd C:\Users\rangu\Downloads\P1_Python\Project-Assignment-2

# Initialize Git repository
git init

# Create initial project structure
mkdir Project-Assignment-2
cd Project-Assignment-2
```

#### Phase 2: Dependency Installation
```bash
# Install core dependencies
pip install numpy>=1.21.0
pip install PyOpenGL>=3.1.0
pip install PyOpenGL_accelerate>=3.1.0
pip install pygame>=2.0.0
pip install Pillow>=8.0.0

# Create requirements.txt
echo numpy>=1.21.0 > requirements.txt
echo PyOpenGL>=3.1.0 >> requirements.txt
echo PyOpenGL_accelerate>=3.1.0 >> requirements.txt
echo Pillow>=8.0.0 >> requirements.txt
echo pygame>=2.0.0 >> requirements.txt
```

#### Phase 3: Core File Creation
```bash
# Create main application file
# (Created main.py with PyOpenGL and Pygame integration)

# Create camera system
# (Created camera.py with dual camera modes)

# Create mathematical foundation
# (Created curve.py with Catmull-Rom splines)
```

#### Phase 4: Development and Testing Commands
```bash
# Test the application
python main.py

# Check for running processes
tasklist | findstr python

# Stop running processes (if needed)
taskkill /F /IM python.exe

# Check Python processes specifically
tasklist /FI "IMAGENAME eq python.exe"
```

#### Phase 5: Version Control Commands
```bash
# Add files to Git
git add main.py
git add camera.py
git add curve.py
git add requirements.txt

# Commit changes
git commit -m "Initial roller coaster simulation implementation"

# Add all files
git add .

# Commit with detailed message
git commit -m "Complete roller coaster simulation with smooth animation"

# Check Git status
git status

# View commit history
git log --oneline
```

#### Phase 6: Error Resolution Commands
```bash
# Fix GLUT errors by switching to Pygame
# (Replaced all GLUT functions with Pygame equivalents)

# Fix Unicode errors in Windows
# (Replaced Unicode symbols with ASCII equivalents)

# Fix import errors
pip install --upgrade PyOpenGL PyOpenGL_accelerate

# Verify installations
python -c "import OpenGL; print('OpenGL available')"
python -c "import pygame; print('Pygame available')"
python -c "import numpy; print('NumPy available')"
```

#### Phase 7: Documentation Creation
```bash
# Create comprehensive documentation
# (Created README.md, MAIN_PY_DOCUMENTATION.md, etc.)

# Add documentation to Git
git add README.md
git add MAIN_PY_DOCUMENTATION.md
git add CAMERA_PY_DOCUMENTATION.md
git add CURVE_PY_DOCUMENTATION.md
git add CODE_ARCHITECTURE.md

# Commit documentation
git commit -m "COMPREHENSIVE DOCUMENTATION - Complete project documentation"
```

### Final Installation Steps

1. **Clone or download the project**
   ```bash
   cd Project-Assignment-2
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the simulation**
   ```bash
   python main.py
   ```

### Dependencies Installed
- `numpy>=1.21.0` - Mathematical operations and vector calculations
- `PyOpenGL>=3.1.0` - OpenGL graphics rendering
- `PyOpenGL_accelerate>=3.1.0` - OpenGL performance acceleration
- `pygame>=2.0.0` - Window management and input handling
- `Pillow>=8.0.0` - Image processing (if needed for textures)

## 🎮 Controls

| Key | Action |
|-----|--------|
| **W** | Increase speed |
| **S** | Decrease speed |
| **SPACE** | Pause/Resume animation |
| **C** | Toggle camera mode (3rd person ↔ 1st person) |
| **T** | Toggle track visibility |
| **ESC** | Quit application |

## 📈 Project Development Timeline

### Phase 1: Initial Setup (Day 1)
- **Created project structure** with basic PyOpenGL setup
- **Implemented GLUT-based** initial version
- **Encountered Windows compatibility issues** with GLUT

### Phase 2: Windows Compatibility Fix (Day 1)
- **Replaced GLUT with Pygame** for Windows compatibility
- **Fixed OpenGL function errors** (`glutSolidCube`, `glutInit`, etc.)
- **Implemented custom 3D drawing functions** using raw OpenGL

### Phase 3: Core Animation System (Day 1)
- **Implemented Catmull-Rom spline** mathematics
- **Created smooth animation** with exponential smoothing
- **Added dual camera modes** (third-person and first-person)

### Phase 4: Track and Environment (Day 1)
- **Designed comprehensive track** with 50+ control points
- **Added 3D environment** (sky, ground, trees)
- **Implemented double-railed track** with cross-ties

### Phase 5: User Controls (Day 1)
- **Added keyboard controls** (W/S for speed, C for camera, etc.)
- **Implemented pause/resume** functionality
- **Added track visibility toggle**

### Phase 6: Smoothing and Polish (Day 1)
- **Refined animation system** for ultra-smooth movement
- **Fixed vehicle positioning** to start at track beginning
- **Optimized camera following** for cinematic experience

### Phase 7: Error Resolution (Day 1)
- **Fixed Unicode encoding errors** for Windows compatibility
- **Resolved variable scope issues** in animation functions
- **Fixed tree alignment problems** with world axis

### Phase 8: Feature Enhancement (Day 1)
- **Added cinematic features** (motion blur, sunset lighting, etc.)
- **Implemented advanced smoothing** with adaptive parameters
- **Enhanced track design** with mountains and depth

### Phase 9: Reversion to Original (Day 1)
- **Removed all cinematic features** as requested
- **Restored original simple functionality**
- **Maintained core roller coaster simulation**

### Phase 10: Documentation (Day 1)
- **Created comprehensive README** with installation guide
- **Documented each code file** with detailed explanations
- **Added architecture overview** and technical details

## 🎯 How It Works

### Animation System
The simulation uses a time-based parameter `t` that moves from 0 to 1 along the spline curve. The cart's position, orientation, and movement are calculated using:

1. **Position**: `get_point(control_points, t)` - Gets 3D position on spline
2. **Forward Direction**: `get_tangent(control_points, t)` - Gets movement direction
3. **Up Vector**: `get_normal(control_points, t)` - Gets track orientation

### Smoothing Algorithm
Exponential smoothing ensures natural movement:
```python
alpha = 1.0 - exp(-smoothing_speed * delta_time)
smooth_pos = smooth_pos + (desired_pos - smooth_pos) * alpha
```

### Camera System
Two camera modes provide different perspectives:
- **Third-person**: Follows behind the cart with configurable distance and height
- **First-person**: Positioned at driver's eye level looking forward

## 🔧 Technical Details

### Rendering Pipeline
1. **Clear buffers** and set up 3D projection
2. **Calculate animation** parameters and smooth movement
3. **Apply camera transformation** based on current mode
4. **Render environment** (sky, ground, trees)
5. **Render track** (rails, ties, supports)
6. **Render cart** at current position
7. **Display speed indicator** and swap buffers

### Performance Optimizations
- **Double buffering** for smooth rendering
- **Frame-rate capping** at 60 FPS
- **Efficient vector operations** using NumPy
- **Minimal draw calls** for optimal performance

## 🎨 Visual Elements

### Environment
- **Sky Dome**: Blue gradient sky background
- **Ground Plane**: Green grass texture
- **Trees**: Procedurally placed 3D trees with varied heights

### Track
- **Steel Rails**: Gray metallic double rails
- **Cross-ties**: Dark wooden ties connecting rails
- **Supports**: Vertical posts supporting the track structure

### Cart
- **3D Vehicle**: Detailed roller coaster car with realistic proportions
- **Dynamic Orientation**: Cart rotates to follow track curves and banking

## 🐛 Troubleshooting

### Common Issues Encountered and Fixed

#### 1. GLUT Compatibility Issues
**Error**: `OpenGL.error.NullFunctionError: Attempt to call an undefined function glutInit`
- **Cause**: GLUT not available on Windows systems
- **Solution**: Replaced GLUT with Pygame for Windows compatibility
- **Fix**: `pip install pygame>=2.0.0`

**Error**: `OpenGL.error.NullFunctionError: Attempt to call an undefined function glutSolidCube`
- **Cause**: GLUT primitive functions not available
- **Solution**: Implemented custom 3D drawing functions using raw OpenGL
- **Fix**: Created `draw_cube()`, `draw_sphere()`, `draw_roller_coaster_vehicle()` functions

#### 2. Import and Dependency Issues
**Error**: `ModuleNotFoundError: No module named 'numpy'`
- **Solution**: Install required dependencies
- **Fix**: `pip install -r requirements.txt`

**Error**: `ModuleNotFoundError: No module named 'OpenGL'`
- **Solution**: Install PyOpenGL packages
- **Fix**: `pip install PyOpenGL PyOpenGL_accelerate`

#### 3. Unicode Encoding Issues
**Error**: `UnicodeEncodeError: 'charmap' codec can't encode character`
- **Cause**: Unicode symbols not compatible with Windows console
- **Solution**: Replaced Unicode checkmarks and crosses with ASCII equivalents
- **Fix**: Used `+` and `x` instead of `✓` and `✗`

#### 4. Variable Scope Issues
**Error**: `UnboundLocalError: cannot access local variable 'speed' where it is not associated with a value`
- **Cause**: Variable used before declaration in function scope
- **Solution**: Added proper global declarations
- **Fix**: Added `global current_speed` to function declarations

**Error**: `NameError: name 'smooth_pos' is not defined`
- **Cause**: Variables not initialized before use
- **Solution**: Initialize smoothing variables at startup
- **Fix**: Added initialization in `run()` function

#### 5. Animation and Movement Issues
**Issue**: Cart appears to "jump" or move erratically
- **Cause**: Frame-rate dependent animation
- **Solution**: Implemented frame-rate independent movement
- **Fix**: Used delta time calculations

**Issue**: Cart not moving or "stuck"
- **Cause**: Smoothing too strong or speed too low
- **Solution**: Adjusted smoothing parameters and speed values
- **Fix**: Increased base speed and reduced smoothing strength

#### 6. Camera and Visual Issues
**Issue**: Camera feels too close/far
- **Solution**: Camera parameters can be adjusted in `main.py`
- **Fix**: Modify `follow_distance` and `height_offset` variables

**Issue**: Trees appear tilted or misaligned
- **Cause**: Trees inheriting camera/cart rotation
- **Solution**: Reset transformation matrix before drawing trees
- **Fix**: Added `glLoadIdentity()` and `glRotatef(0,0,0,1)` in `draw_tree()`

#### 7. Syntax and Code Issues
**Error**: `SyntaxError: name 'follow_distance' is used prior to global declaration`
- **Cause**: Global variable used before declaration
- **Solution**: Moved global declarations to function start
- **Fix**: Consolidated global declarations at function beginning

### Performance Tips
- Close other applications to free up GPU memory
- Reduce window size if experiencing frame drops
- Ensure graphics drivers are up to date
- Use `tasklist | findstr python` to check for running processes
- Use `taskkill /F /IM python.exe` to stop stuck processes

### Verification Commands
```bash
# Check if all dependencies are installed
python -c "import OpenGL; print('OpenGL available')"
python -c "import pygame; print('Pygame available')"
python -c "import numpy; print('NumPy available')"

# Check for running Python processes
tasklist | findstr python

# Stop all Python processes if needed
taskkill /F /IM python.exe
```

## 📊 Code Architecture

### Main Components

1. **main.py** - Core application logic
   - Animation loop and timing
   - Input handling and controls
   - Rendering pipeline
   - 3D object drawing functions

2. **camera.py** - Camera system
   - Camera mode switching
   - View matrix calculations
   - Smooth camera transitions

3. **curve.py** - Mathematical foundation
   - Catmull-Rom spline implementation
   - Track control points definition
   - Tangent and normal calculations

## 🎓 Educational Value

This project demonstrates:
- **3D Graphics Programming** with OpenGL
- **Mathematical Curves** and spline interpolation
- **Real-time Animation** and physics simulation
- **Camera Systems** and view transformations
- **Interactive Applications** with user input
- **Software Architecture** with modular design

## 🔮 Future Enhancements

Potential improvements could include:
- Multiple cart support
- Sound effects and music
- More complex track designs
- Particle effects (sparks, smoke)
- Advanced lighting and shadows
- Texture mapping for realistic materials

## 📝 License

This project is created for educational purposes as part of a university assignment.

## 👨‍💻 Author

Created as Intermediate Submission 2 for Roller Coaster Simulation assignment.

---

**Ready to ride?** Run `python main.py` and enjoy your virtual roller coaster! 🎢✨