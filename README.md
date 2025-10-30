# Ultra Coaster 3D (Python + OpenGL)

A smooth, modern 3D roller coaster built with Python, PyOpenGL and Pygame. It features a clean HUD, polished loading + countdown intro, interactive controls, a glossy grey/black track, day/night toggle, boost meter, and one‑click/export via keyboard.

## Quick Start

```bash
pip install -r requirements.txt
python final_perfect_coaster.py
```

(Optional) You can also launch via:
```bash
python launcher.py
```

## Requirements
- Python 3.11 (recommended)
- Pygame 2.6+
- PyOpenGL 3.1+
- PyOpenGL-accelerate 3.1.10+
- NumPy

## Controls
- W / Up: Accelerate
- S / Down: Brake (shows “SLOW DOWN”)
- Shift: Boost (shows “ACCELERATED”)
- Q / E: Decrease/Increase boost strength (up to 3.0)
- C: Change camera (first‑person, chase, orbit)
- L: Toggle lighting
- N: Day/Night mode
- Space: Pause/Resume (instant stop)
- R: Reset (replays countdown)
- X: Export track as text
- Esc: Quit

Right‑side UI buttons mirror these actions (mouse‑clickable).

## Features
- Polished intro: full‑screen loading, then animated 3‑2‑1‑GO countdown
- Smooth elevated track with subtle specular shine (procedural)
- Responsive cameras + stable “up” for comfort
- HUD: speed, progress, time remaining, boost meter with strength
- Action callouts: “ACCELERATED”, “SLOW DOWN”, “ACCELERATING”
- Simple environment: trees, clouds/sun, stars at night (mountains removed for clear track view)

## Track Export
- Press X or click “EXPORT TRACK (X)” to save the current track points to `exported_track.txt` (x y z per line) in the project folder.
- If you place a `spline.txt` (x y z per line) in the project root, loading/reset will rebuild the coaster using that spline; otherwise a default loop is generated.

## Troubleshooting (Windows)
- OpenGL accelerate warning: we pin `PyOpenGL-accelerate>=3.1.10`; install/upgrade via `pip install -r requirements.txt`.
- Black/blank overlays: we use textured-quad blits; update GPU drivers if you still see issues.
- Performance: reduce window size; close GPU‑heavy apps.

## Project Layout (simplified)
- `final_perfect_coaster.py` – main game
- `launcher.py` – optional entry point
- `requirements.txt` – dependencies
- `exported_track.txt` – generated on export

Enjoy the ride! 🎢
