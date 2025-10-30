#!/usr/bin/env python3
"""
FINAL PERFECT ROLLER COASTER
Simple, smooth, works perfectly - GUARANTEED!
Few trees, smooth movement, perfect controls
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math
import random
import sys
import time
import os

LIGHTS_ON = True
CAVE_SECTIONS = []
NIGHT_MODE = False

# Simple generated 2D checker texture for the track
TRACK_TEX_ID = None

def _gen_checker_texture():
    global TRACK_TEX_ID
    if TRACK_TEX_ID is not None:
        return TRACK_TEX_ID
    size = 64
    data = []
    for y in range(size):
        for x in range(size):
            c = 220 if ((x//8 + y//8) % 2)==0 else 120
            data += [c, c, c, 255]
    data = (GLubyte * (size*size*4))(*data)
    TRACK_TEX_ID = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, TRACK_TEX_ID)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, size, size, 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glBindTexture(GL_TEXTURE_2D, 0)
    return TRACK_TEX_ID

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')

WIDTH, HEIGHT = 1400, 900

# Track/vehicle contact tuning
TRACK_HALF_HEIGHT = 0.55
WHEEL_RADIUS = 0.32
WHEEL_CENTER_DROP = 0.8  # local negative Y from body origin to wheel center
CLEARANCE = 0.01         # tiny gap to avoid z-fighting (sharper lock)
TRACK_HALF_WIDTH = 2.7/2.0  # must match ExtendedTrack width

def normalize(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-8 else v

def init_opengl():
    """Simple OpenGL setup"""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("PERFECT ROLLER COASTER 3D")
    
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glShadeModel(GL_SMOOTH)
    
    glLightfv(GL_LIGHT0, GL_POSITION, (100, 150, 100, 1))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.9, 0.9, 0.9, 1))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1, 1, 1, 1))
    
    glClearColor(0.5, 0.75, 1.0, 1.0)
    
    glMatrixMode(GL_PROJECTION)
    gluPerspective(55, WIDTH/HEIGHT, 0.1, 500)
    glMatrixMode(GL_MODELVIEW)
    
    return screen

class SimpleTrack:
    """Simple smooth circular track"""
    def __init__(self):
        # Simple circle with gentle hills
        points = []
        for i in range(360):
            a = math.radians(i)
            r = 60
            x = r * math.cos(a)
            z = r * math.sin(a)
            y = 15 * math.sin(a*2) + 20
            points.append(np.array([x, y, z]))
        
        self.points = np.array(points)
        n = len(self.points)
        
        # Simple tangents
        self.tangents = []
        for i in range(n):
            t = normalize(self.points[(i+1)%n] - self.points[(i-1)%n])
            self.tangents.append(t)
        
        self.tangents = np.array(self.tangents)
        
        # Simple frame
        up = np.array([0, 1, 0])
        self.binormals = np.array([normalize(np.cross(t, up)) for t in self.tangents])
        self.normals = np.array([normalize(np.cross(b, t)) for b, t in zip(self.binormals, self.tangents)])
        
        self.create_geometry()
    
    def create_geometry(self):
        """Create track geometry"""
        self.dl = glGenLists(1)
        glNewList(self.dl, GL_COMPILE)
        
        w, h = 2.5, 0.5
        n = len(self.points)
        
        # BLACK TRACK
        glColor3f(0.05, 0.05, 0.05)
        
        # Top
        glBegin(GL_QUAD_STRIP)
        for i in range(n+1):
            idx = i%n
            p, nm, bn = self.points[idx], self.normals[idx], self.binormals[idx]
            glNormal3fv(nm)
            glVertex3fv(p - bn*w/2 + nm*h)
            glVertex3fv(p + bn*w/2 + nm*h)
        glEnd()
        
        # Bottom
        glBegin(GL_QUAD_STRIP)
        for i in range(n+1):
            idx = i%n
            p, nm, bn = self.points[idx], self.normals[idx], self.binormals[idx]
            glNormal3f(-nm[0], -nm[1], -nm[2])
            glVertex3fv(p - bn*w/2 - nm*h)
            glVertex3fv(p + bn*w/2 - nm*h)
        glEnd()
        
        # Sides
        for s in [-1, 1]:
            glBegin(GL_QUAD_STRIP)
            for i in range(n+1):
                idx = i%n
                p, nm, bn = self.points[idx], self.normals[idx], self.binormals[idx]
                glNormal3fv(bn*s)
                glVertex3fv(p + bn*w/2*s + nm*h)
                glVertex3fv(p + bn*w/2*s - nm*h)
            glEnd()
        
        # Supports
        glColor3f(0.08, 0.08, 0.08)
        q = gluNewQuadric()
        for i in range(0, n, 30):
            p = self.points[i]
            if p[1] > 3:
                glPushMatrix()
                glTranslatef(p[0], 0, p[2])
                gluCylinder(q, 0.35, 0.4, p[1], 10, 1)
                glPopMatrix()
        gluDeleteQuadric(q)
        
        glEndList()
    
    def get_pos(self, t):
        """Get position on track"""
        t = t % 1.0
        idx = int(t * len(self.points)) % len(self.points)
        return self.points[idx], self.tangents[idx], self.normals[idx]
    
    def draw(self):
        glCallList(self.dl)

class SimpleCar:
    """Simple visible car"""
    def draw(self, pos, tang, norm, rot):
        glPushMatrix()
        glTranslatef(pos[0], pos[1] + 1, pos[2])
        
        # Orient to track
        ang = math.atan2(tang[0], tang[2]) * 180/math.pi
        glRotatef(-ang, 0, 1, 0)
        pitch = math.asin(np.clip(tang[1], -1, 1)) * 180/math.pi
        glRotatef(pitch, 1, 0, 0)
        
        q = gluNewQuadric()
        
        # Body - RED
        glColor3f(1, 0.1, 0.1)
        glPushMatrix()
        glScalef(2.5, 1.5, 1.8)
        gluSphere(q, 0.75, 18, 18)
        glPopMatrix()
        
        # Roof - WHITE
        glColor3f(1, 1, 1)
        glPushMatrix()
        glTranslatef(0, 1.2, 0)
        glScalef(2.3, 0.5, 1.6)
        gluSphere(q, 0.7, 16, 16)
        glPopMatrix()
        
        # Wheels - BLACK
        glColor3f(0.05, 0.05, 0.05)
        for x, z in [(1.2, -0.9), (1.2, 0.7), (-1.2, -0.9), (-1.2, 0.7)]:
            glPushMatrix()
            glTranslatef(x, -0.85, z)
            glRotatef(90, 0, 1, 0)
            glRotatef(rot, 0, 0, 1)
            gluCylinder(q, 0.35, 0.35, 0.28, 14, 1)
            gluDisk(q, 0, 0.35, 14, 1)
            glTranslatef(0, 0, 0.28)
            gluDisk(q, 0, 0.35, 14, 1)
            glPopMatrix()
        
        gluDeleteQuadric(q)
        glPopMatrix()

def gl_draw_fullscreen_surface(surf: pygame.Surface):
    """Blit a pygame Surface to the full OpenGL framebuffer.
    Assumes an OpenGL context is current and viewport == (0,0, WIDTH, HEIGHT).
    """
    td = pygame.image.tostring(surf, "RGBA", True)
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WIDTH, HEIGHT, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(0, 0)
    glDrawPixels(WIDTH, HEIGHT, GL_RGBA, GL_UNSIGNED_BYTE, td)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)

class SimpleTree:
    """Simple tree - not too many!"""
    def __init__(self, x, z):
        self.x, self.z = x, z
        self.h = random.uniform(10, 15)
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        q = gluNewQuadric()
        
        # Trunk
        glColor3f(0.4, 0.3, 0.2)
        gluCylinder(q, 0.4, 0.35, self.h*0.5, 8, 1)
        
        # Crown
        glTranslatef(0, self.h*0.4, 0)
        glColor3f(0.12, 0.7, 0.22)
        gluSphere(q, 5, 10, 10)
        
        gluDeleteQuadric(q)
        glPopMatrix()

def draw_ground():
    """Simple ground"""
    glDisable(GL_LIGHTING)
    glColor3f(0.2, 0.65, 0.22)
    glBegin(GL_QUADS)
    s = 200
    glVertex3f(-s, 0, -s)
    glVertex3f(s, 0, -s)
    glVertex3f(s, 0, s)
    glVertex3f(-s, 0, s)
    glEnd()
    glEnable(GL_LIGHTING)

CONTROL_BUTTONS = []  # updated each frame for mouse hit testing

def draw_ui(screen, fonts, data):
    """Minimal modern UI + right-side control buttons."""
    global CONTROL_BUTTONS
    CONTROL_BUTTONS = []
    surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    surf.fill((0,0,0,0))
    # Speed + LIVE badge
    pygame.draw.rect(surf, (205,58,214,218), (24,20,300,118), border_radius=16)
    t = fonts[0].render(f"SPEED: {data['spd']:.2f} m/s", True, (254,254,254))
    surf.blit(t, (36,42))
    badge = fonts[2].render("LIVE", True, (255,255,255))
    pygame.draw.rect(surf, (240,80,50,230), (230,26,80,28), border_radius=10)
    surf.blit(badge, (244,31))
    # Day/Night indicator
    mode_txt = "NIGHT" if data.get('night', False) else "DAY"
    mt = fonts[2].render(f"{mode_txt} MODE", True, (255,255,255))
    pygame.draw.rect(surf, (60,60,60,180), (24,150,160,28), border_radius=10)
    surf.blit(mt, (30,154))
    # Boost meter
    pygame.draw.rect(surf, (255,255,255,70), (36,70,240,14), border_radius=8)
    boostw = int((data['boost_power']/100.0)*240)
    pygame.draw.rect(surf, (255,165,0,235), (36,70,boostw,14), border_radius=8)
    bt = fonts[3].render(f"Boost x{data.get('boost_strength',1.0):.1f} (Q-/E+)", True, (40,40,40))
    surf.blit(bt, (36,88))
    # Progress and time
    pygame.draw.rect(surf, (255,255,255,70), (30,100,250,18), border_radius=10)
    prog = int(data['prog']*250)
    pygame.draw.rect(surf, (24,184,211,240), (30,100,prog,18), border_radius=10)
    mins = int(data['time'] // 60); secs = int(data['time'] % 60)
    t = fonts[1].render(f"Time Left: {mins}:{secs:02d}", True, (255,201,100))
    surf.blit(t, (36,124))
    # Status row
    status_text = "PAUSED" if data['paused'] else "RUNNING"
    col = (255,220,90) if data['paused'] else (180,255,180)
    t = fonts[2].render(status_text, True, (40,40,40))
    pygame.draw.rect(surf, (*col,200), (24,182,140,30), border_radius=10)
    surf.blit(t, (34,187))
    # Action callouts (Accelerated / Slow down)
    callout = None
    callout_col = None
    if data.get('boost'):
        callout = "ACCELERATED"
        callout_col = (255,120,30,235)
    elif data.get('brake'):
        callout = "SLOW DOWN"
        callout_col = (255,80,80,235)
    elif data.get('throttle'):
        callout = "ACCELERATING"
        callout_col = (70,200,110,220)
    if callout:
        cw, ch = 260, 48
        cx, cy = WIDTH//2 - cw//2, int(HEIGHT*0.12)
        pygame.draw.rect(surf, callout_col, (cx, cy, cw, ch), border_radius=14)
        ct = fonts[1].render(callout, True, (255,255,255))
        surf.blit(ct, (cx + (cw-ct.get_width())//2, cy + (ch-ct.get_height())//2))
    # Right-side controls
    bx, by, bw, bh, bgap = WIDTH-320, 30, 280, 56, 14
    def btn(label, color, action_key):
        nonlocal by
        rect = pygame.Rect(bx, by, bw, bh)
        pygame.draw.rect(surf, color, rect, border_radius=18)
        t = fonts[2].render(label, True, (255,255,255))
        surf.blit(t, (bx+18, by+16))
        CONTROL_BUTTONS.append((action_key, rect))
        by += bh + bgap
    btn("FIRST-PERSON VIEW (C)", (95,60,220,220), 'cam')
    start_label = ("START RIDE (Space)" if (data['paused'] and data['spd']<=0.01) else ("RESUME RIDE (Space)" if data['paused'] else "PAUSE RIDE (Space)"))
    btn(start_label, (230,90,90,230), 'pause')
    btn("RESET RIDE (R)", (240,110,60,230), 'reset')
    btn("EXPORT TRACK (X)", (160,60,200,230), 'export')
    btn("LOAD SPLINE FILE (F)", (30,120,230,230), 'load')
    btn(("LIGHTING ON (L)" if data['light_on'] else "LIGHTING OFF (L)"), (230,150,20,230), 'light')
    btn(("DAY/NIGHT (N)"), (60,60,60,220), 'night')
    # Render to GL
    td = pygame.image.tostring(surf, "RGBA", True)
    glDisable(GL_DEPTH_TEST); glDisable(GL_LIGHTING); glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); glOrtho(0, WIDTH, HEIGHT, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity(); glRasterPos2f(0, 0)
    glDrawPixels(WIDTH, HEIGHT, GL_RGBA, GL_UNSIGNED_BYTE, td)
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST); glEnable(GL_LIGHTING)

# Build a proper orthonormal frame and OpenGL 4x4 matrix from forward and up vectors
def build_gl_matrix(forward: np.ndarray, up_hint: np.ndarray):
    f = normalize(forward)
    # Make up orthogonal to forward
    u = up_hint - np.dot(up_hint, f) * f
    u = normalize(u if np.linalg.norm(u) > 1e-8 else np.array([0.,1.,0.]))
    r = normalize(np.cross(u, f))
    # Column-major 4x4 for OpenGL
    m = np.array([
        [r[0], u[0], f[0], 0.0],
        [r[1], u[1], f[1], 0.0],
        [r[2], u[2], f[2], 0.0],
        [0.0 , 0.0 , 0.0 , 1.0]
    ], dtype=np.float32)
    return m

class CoasterCar:
    """Realistic single car with body and wheel assemblies that grip the slab track."""
    def _wheel(self, q, radius, width, spin_deg):
        glRotatef(90, 0, 1, 0)
        glRotatef(spin_deg, 1, 0, 0)
        gluCylinder(q, radius, radius, width, 18, 1)
        gluDisk(q, 0, radius, 18, 1)
        glTranslatef(0, 0, width)
        gluDisk(q, 0, radius, 18, 1)
    def _draw_bogie(self, q, z_off, spin):
        glPushMatrix(); glTranslatef(0,0,z_off)
        glColor3f(0.15,0.15,0.16)
        glPushMatrix(); glScalef(1.3,0.20,1.0); gluSphere(q,0.65,12,12); glPopMatrix()
        top_y = TRACK_HALF_HEIGHT + CLEARANCE
        bot_y = -TRACK_HALF_HEIGHT - CLEARANCE
        side_x = TRACK_HALF_WIDTH + 0.05
        roll_r = 0.30; roll_w = 0.22
        guide_r = 0.24; guide_w = 0.18
        upstop_r= 0.24; upstop_w= 0.18
        glColor3f(0.07,0.07,0.07)
        for x in (-TRACK_HALF_WIDTH+0.22, TRACK_HALF_WIDTH-0.22):
            glPushMatrix(); glTranslatef(x, top_y, 0)
            self._wheel(q, roll_r, roll_w, spin)
            glPopMatrix()
        for x,sign in ((side_x,1), (-side_x,-1)):
            glPushMatrix(); glTranslatef(x, 0.0, 0)
            glRotatef(90, 1, 0, 0)
            gluCylinder(q, guide_r, guide_r, guide_w, 14, 1)
            glPopMatrix()
        for x in (-TRACK_HALF_WIDTH+0.22, TRACK_HALF_WIDTH-0.22):
            glPushMatrix(); glTranslatef(x, bot_y, 0)
            self._wheel(q, upstop_r, upstop_w, 0)
            glPopMatrix()
        glPopMatrix()
    def _draw_body(self, q):
        glPushMatrix(); glTranslatef(0, TRACK_HALF_HEIGHT + WHEEL_CENTER_DROP*0.6 + 0.18, 0)
        # Extended chassis (longer & wider)
        glColor3f(0.18,0.18,0.20)
        glPushMatrix(); glScalef(2.0,0.30,4.0); gluSphere(q,0.6,16,14); glPopMatrix()
        glMaterialf(GL_FRONT, GL_SHININESS, 90.0)
        glMaterialfv(GL_FRONT, GL_SPECULAR, (GLfloat*4)(0.95,0.95,0.95,1))
        # Front (deep red)
        glColor3f(0.92,0.15,0.18)
        glPushMatrix(); glTranslatef(0, 0.42, 1.50); glScalef(1.55,0.68,1.12); gluSphere(q,0.72,26,22); glPopMatrix()
        # Midfront (magenta blend)
        glColor3f(0.86,0.20,0.66)
        glPushMatrix(); glTranslatef(0, 0.42, 0.70); glScalef(1.55,0.68,1.12); gluSphere(q,0.70,26,22); glPopMatrix()
        # Middle (electric blue)
        glColor3f(0.12,0.35,1.00)
        glPushMatrix(); glTranslatef(0, 0.42, -0.10); glScalef(1.55,0.68,1.22); gluSphere(q,0.69,26,22); glPopMatrix()
        # Rear (vivid yellow)
        glColor3f(0.99,0.90,0.12)
        glPushMatrix(); glTranslatef(0, 0.42, -1.10); glScalef(1.55,0.68,1.12); gluSphere(q,0.72,26,22); glPopMatrix()
        # Long white glossy roof stripe
        glColor3f(0.96,0.96,0.98)
        glPushMatrix(); glTranslatef(0, 0.78, 0.30); glScalef(1.12,0.12,3.0); gluSphere(q,0.72,22,18); glPopMatrix()
        # Safety bar (wider)
        glColor3f(0.2,0.2,0.2)
        glPushMatrix(); glTranslatef(0,0.66,0.60); glRotatef(90,1,0,0); gluCylinder(q,0.06,0.06,1.6,12,1); glPopMatrix()
        glPopMatrix()
    def _draw_attached_balloons(self, q, t):
        for side in (-1,1):
            glPushMatrix()
            glTranslatef(side*1.1, TRACK_HALF_HEIGHT+1.6, -1.6)
            glColor3f(0.25,0.25,0.25)
            glRotatef(-90,1,0,0); gluCylinder(q,0.02,0.02,1.3,6,1); glRotatef(90,1,0,0)
            col_phase = (0.5+0.5*math.sin(t*1.7 + side))
            glColor3f(1.0,0.3+0.4*col_phase,0.4+0.5*col_phase)
            glTranslatef(0,1.3+0.1*math.sin(t*2.0+side),0)
            gluSphere(q,0.30,16,14)
            glPopMatrix()
    def draw(self, pos, tang, norm, rot, *_):
        glPushMatrix()
        glTranslatef(pos[0], pos[1], pos[2])
        mat = build_gl_matrix(tang, norm)
        glMultMatrixf(mat.T)
        q = gluNewQuadric()
        self._draw_bogie(q, z_off=-2.0, spin=rot)
        self._draw_bogie(q, z_off= 2.0, spin=rot)
        self._draw_body(q)
        current_time = pygame.time.get_ticks()/1000.0
        self._draw_attached_balloons(q, current_time)
        gluDeleteQuadric(q)
        glPopMatrix()

class ExtendedTrack:
    """Winding, hilly track; can load from 'spline.txt' or build default sketch."""
    def __init__(self):
        pts = self._load_from_file('spline.txt')
        if pts is None:
            pts = self._build_sketch_default()
        # Raise track into the air for better visibility and ensure smoothness
        base_elev = 24.0
        pts = [np.array([p[0], p[1] + base_elev, p[2]]) for p in pts]
        # Light smoothing (moving average) to reduce harsh dips
        for _ in range(2):
            smooth = []
            n=len(pts)
            for i in range(n):
                p = (pts[(i-1)%n] + pts[i] + pts[(i+1)%n]) / 3.0
                smooth.append(p)
            pts = smooth
        self.points = np.array(pts)
        n = len(self.points)
        self.tangents = [normalize(self.points[(i+1)%n] - self.points[(i-1)%n]) for i in range(n)]
        self.tangents = np.array(self.tangents)
        up = np.array([0,1,0])
        self.binormals = np.array([normalize(np.cross(t,up)) for t in self.tangents])
        self.normals = np.array([normalize(np.cross(b,t)) for b,t in zip(self.binormals,self.tangents)])
        self.create_geometry()
    def _load_from_file(self, path):
        try:
            with open(path,'r',encoding='utf-8') as f:
                pts = []
                for line in f:
                    line=line.strip()
                    if not line: continue
                    xs=line.split()
                    if len(xs)<3: continue
                    x,y,z = map(float, xs[:3])
                    pts.append(np.array([x,y,z]))
            if len(pts) >= 8:
                return pts
        except Exception:
            return None
        return None
    def _build_sketch_default(self):
        # Build a closed loop approximating the provided sketch:
        # flat start -> big hill -> long valley -> series of humps -> end big hill -> return
        pts = []
        # Segment A: flat start
        for i in range(40):
            t = i/39
            x = -120 + t*40
            y = 12
            z = -30
            pts.append(np.array([x,y,z]))
        # Segment B: big hill up
        for i in range(60):
            t = i/59
            x = -80 + t*50
            y = 12 + 40*math.sin(t*math.pi*0.5)
            z = -25 + 10*t
            pts.append(np.array([x,y,z]))
        # Segment C: deep valley down
        for i in range(60):
            t = i/59
            x = -30 + t*60
            y = 52 - 60*t
            z = -15 + 15*t
            pts.append(np.array([x,y,z]))
        # Segment D: 6 humps
        humps = 6
        length = 90
        for i in range(180):
            t = i/179
            phase = t*humps*math.pi
            x = 30 + t*length
            y = -8 + 10*math.sin(phase)
            z = 0 + 8*math.sin(t*math.pi)
            pts.append(np.array([x,y,z]))
        # Segment E: final big hill
        for i in range(70):
            t = i/69
            x = 120 - t*30
            y = 2 + 35*t
            z = 8 + 10*t
            pts.append(np.array([x,y,z]))
        # Segment F: curve back to start and close loop
        center = np.array([0,0,40])
        radius = 140
        for i in range(160):
            a = (i/159)*math.pi
            x = center[0] + radius*math.cos(a)
            z = center[2] + radius*math.sin(a)
            y = 8 + 6*math.sin(a*1.5)
            pts.append(np.array([x,y,z]))
        return pts
    def create_geometry(self):
        # Solid rich grey/black track with subtle shine
        self.dl = glGenLists(1); glNewList(self.dl, GL_COMPILE)
        glDisable(GL_TEXTURE_2D)
        # Material for subtle shine
        spec = (GLfloat * 4)(0.9, 0.9, 0.9, 1.0)
        amb  = (GLfloat * 4)(0.10, 0.10, 0.10, 1.0)
        diff = (GLfloat * 4)(0.20, 0.20, 0.20, 1.0)
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, spec)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, amb)
        glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, diff)
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 64.0)
        w,h=2.7,0.55; n=len(self.points)
        # Top (slightly lighter grey)
        glColor3f(0.18,0.18,0.18)
        glBegin(GL_QUAD_STRIP)
        for i in range(n+1):
            idx=i%n; p,nm,bn=self.points[idx],self.normals[idx],self.binormals[idx]
            glNormal3fv(nm)
            glVertex3fv(p - bn*w/2 + nm*h); glVertex3fv(p + bn*w/2 + nm*h)
        glEnd()
        # Bottom (darker)
        glColor3f(0.08,0.08,0.08)
        glBegin(GL_QUAD_STRIP)
        for i in range(n+1):
            idx=i%n; p,nm,bn=self.points[idx],self.normals[idx],self.binormals[idx]
            glNormal3f(-nm[0],-nm[1],-nm[2])
            glVertex3fv(p - bn*w/2 - nm*h); glVertex3fv(p + bn*w/2 - nm*h)
        glEnd()
        # Sides
        glColor3f(0.12,0.12,0.12)
        glBegin(GL_QUAD_STRIP)
        for i in range(n+1):
            idx=i%n; p,nm,bn=self.points[idx],self.normals[idx],self.binormals[idx]
            glNormal3fv(bn*-1)
            glVertex3fv(p+bn*w/2*-1+nm*h); glVertex3fv(p+bn*w/2*-1-nm*h)
        glEnd()
        glBegin(GL_QUAD_STRIP)
        for i in range(n+1):
            idx=i%n; p,nm,bn=self.points[idx],self.normals[idx],self.binormals[idx]
            glNormal3fv(bn*1)
            glVertex3fv(p+bn*w/2*1+nm*h); glVertex3fv(p+bn*w/2*1-nm*h)
        glEnd()
        # Supports
        glColor3f(0.10,0.10,0.10)
        q=gluNewQuadric()
        for i in range(0, n, 50):
            p = self.points[i]
            if p[1]>3:
                glPushMatrix(); glTranslatef(p[0],0,p[2]); gluCylinder(q,0.34,0.39,p[1],9,1); glPopMatrix()
        gluDeleteQuadric(q)
        glEndList()
    def _mix(self, a, b, t):
        return a*(1.0-t) + b*t
    def get_pos(self, t):
        n = len(self.points)
        ft = (t % 1.0) * n
        i0 = int(ft) % n
        frac = ft - int(ft)
        p0 = self.points[i0]
        p1 = self.points[(i0+1)%n]
        pos = self._mix(p0, p1, frac)
        pm0 = self.points[(i0-1)%n]; pm1 = self.points[i0]
        pp0 = self.points[(i0+1)%n]; pp1 = self.points[(i0+2)%n]
        prev_p = self._mix(pm0, pm1, frac)
        next_p = self._mix(pp0, pp1, frac)
        tang = normalize(next_p - prev_p)
        up = np.array([0,1,0])
        bn = np.cross(tang, up)
        if np.linalg.norm(bn) < 1e-6:
            bn = np.array([1,0,0])
        bn = normalize(bn)
        nm = normalize(np.cross(bn, tang))
        return pos, tang, nm
    def draw(self): glCallList(self.dl)

def draw_cave(pos, tang, norm, length=14.):
    # Open-ended cave tunnel (no back cap)
    glPushMatrix()
    glTranslatef(*pos)
    ang=math.atan2(tang[0], tang[2])*180/math.pi
    glRotatef(-ang,0,1,0)
    q=gluNewQuadric()
    glColor3f(0.16,0.13,0.14)
    glTranslatef(0,-2.4,0)
    gluCylinder(q,6,6,length,24,2)
    # Only front disk cap for entrance
    glPushMatrix(); glColor3f(0.20,0.18,0.17); glTranslatef(0,0,0); gluDisk(q,0,6,24,1); glPopMatrix()
    gluDeleteQuadric(q)
    glPopMatrix()

def is_in_cave(t):
    for a,b in CAVE_SECTIONS:
        if a <= t <= b:
            return True
    return False

def show_start_menu(screen, fonts):
    title_font = pygame.font.Font(None, 120)
    sub_font = pygame.font.Font(None, 44)
    tip_font = pygame.font.Font(None, 32)
    start_time = pygame.time.get_ticks()
    while True:
        glClearColor(0.5,0.75,1.0,1.0)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        # Fancy gradient
        for y in range(HEIGHT):
            a = y/HEIGHT
            col = (int(50+100*a), int(140+80*a), int(230-80*a), 255)
            pygame.draw.line(surf, col, (0,y), (WIDTH,y))
        # Title
        title = title_font.render("ULTRA COASTER", True, (255,255,255))
        shadow = title_font.render("ULTRA COASTER", True, (0,0,0))
        surf.blit(shadow, (WIDTH//2-title.get_width()//2+3, HEIGHT//3-title.get_height()//2+3))
        surf.blit(title, (WIDTH//2-title.get_width()//2, HEIGHT//3-title.get_height()//2))
        # Subtitle and prompt
        sub = sub_font.render("Press Enter/Space to Start", True, (255,230,80))
        surf.blit(sub, (WIDTH//2-sub.get_width()//2, int(HEIGHT*0.58)))
        tips = ["W/S throttle & brake", "Shift boost • Q-/E+ power", "C camera • L light • N day/night"]
        y0 = int(HEIGHT*0.70)
        for i,t in enumerate(tips):
            st = tip_font.render(t, True, (245,245,245))
            surf.blit(st, (WIDTH//2-st.get_width()//2, y0+i*28))
        td = pygame.image.tostring(surf, "RGBA", True)
        gl_draw_fullscreen_surface(surf)
        pygame.display.flip()
        # Input or timeout
        for event in pygame.event.get():
            if event.type == KEYDOWN and (event.key==K_RETURN or event.key==K_SPACE):
                return
            if event.type == MOUSEBUTTONDOWN:
                return
            if event.type == QUIT:
                pygame.quit(); sys.exit(0)
        if (pygame.time.get_ticks() - start_time) > 2500:
            return

def start_ready_countdown(screen, fonts):
    # Gradient splash + countdown with shadow and subtitle
    title_font = pygame.font.Font(None, 200)
    sub_font = pygame.font.Font(None, 48)
    for txt,sec in [("READY",0.7),("3",0.7),("2",0.7),("1",0.7),("GO!",0.7)]:
        glClearColor(0.5,0.75,1.0,1.0)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(HEIGHT):
            a = y/HEIGHT
            col = (int(20+100*a), int(120+100*a), int(230-70*a), 255)
            pygame.draw.line(surf, col, (0,y), (WIDTH,y))
        # Shadow
        timg_shadow = title_font.render(txt, True, (0,0,0))
        surf.blit(timg_shadow, (WIDTH//2-timg_shadow.get_width()//2+4, HEIGHT//2-timg_shadow.get_height()//2+4))
        timg=title_font.render(txt,True,(255,230,40) if txt!='GO!' else (110,255,100))
        surf.blit(timg, (WIDTH//2-timg.get_width()//2, HEIGHT//2-timg.get_height()//2))
        # Subtitle
        hint = "Press Space to start/pause, W/S throttle/brake, Shift boost"
        sh = sub_font.render(hint, True, (255,255,255))
        surf.blit(sh, (WIDTH//2 - sh.get_width()//2, int(HEIGHT*0.72)))
        td = pygame.image.tostring(surf, "RGBA", True)
        gl_draw_fullscreen_surface(surf)
        pygame.display.flip(); pygame.time.wait(int(sec*1000))

JOURNEY_TIME = 60.0  # seconds for one full loop at full throttle
BASE_RATE = 1.0 / JOURNEY_TIME

def main():
    global LIGHTS_ON
    global CAVE_SECTIONS
    global NIGHT_MODE
    screen=init_opengl(); clock=pygame.time.Clock(); fonts=[
        pygame.font.Font(None,44),pygame.font.Font(None,32),pygame.font.Font(None,26),pygame.font.Font(None,22)
    ];

    # Local reliable UI blit (fallback if global is missing)
    def ui_blit(surf):
        # Robust textured quad blit (more reliable than glDrawPixels on some drivers)
        data = pygame.image.tostring(surf, "RGBA", True)
        glDisable(GL_DEPTH_TEST); glDisable(GL_LIGHTING); glEnable(GL_TEXTURE_2D); glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        tex = glGenTextures(1); glBindTexture(GL_TEXTURE_2D, tex)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surf.get_width(), surf.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
        glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); glOrtho(0, WIDTH, HEIGHT, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity(); glColor4f(1,1,1,1)
        glBegin(GL_QUADS)
        # Flip V because pygame.image.tostring(..., True) returns top-left origin
        glTexCoord2f(0,1); glVertex2f(0,0)
        glTexCoord2f(1,1); glVertex2f(WIDTH,0)
        glTexCoord2f(1,0); glVertex2f(WIDTH,HEIGHT)
        glTexCoord2f(0,0); glVertex2f(0,HEIGHT)
        glEnd()
        glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
        glBindTexture(GL_TEXTURE_2D, 0); glDeleteTextures(int(tex))
        glDisable(GL_TEXTURE_2D); glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST); glEnable(GL_LIGHTING)

    def loading(msg):
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        surf.fill((0,0,0,180))
        t = fonts[0].render(msg, True, (255,255,255))
        surf.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - t.get_height()//2))
        ui_blit(surf); pygame.display.flip()

    def play_intro_sequence():
        """Polished pre-game loading and countdown sequence.
        Shows a dark full-screen loading for ~2.2s, then 3-2-1-GO! with smooth scale/fade.
        """
        # Ensure a consistent clear state
        glClearColor(0.05,0.05,0.08,1.0)
        big_font = pygame.font.Font(None, 200)
        mid_font = pygame.font.Font(None, 60)

        def draw_text_center(text, color, scale=1.0, alpha=255, subtitle=None):
            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            # Dark background
            pygame.draw.rect(surf, (12,12,18,255), (0,0,WIDTH,HEIGHT))
            # Render main text large, then scale
            base = big_font.render(text, True, color)
            tw, th = base.get_width(), base.get_height()
            sw, sh = int(tw*scale), int(th*scale)
            if sw <= 1: sw = 1
            if sh <= 1: sh = 1
            scaled = pygame.transform.smoothscale(base, (sw, sh))
            scaled.set_alpha(alpha)
            surf.blit(scaled, (WIDTH//2 - sw//2, HEIGHT//2 - sh//2))
            if subtitle:
                subimg = mid_font.render(subtitle, True, (220,220,220))
                surf.blit(subimg, (WIDTH//2 - subimg.get_width()//2, int(HEIGHT*0.72)))
            return surf

        # Loading phase (~2.2s) with subtle pulsing dots
        load_start = pygame.time.get_ticks()
        load_duration = 2200
        while True:
            now = pygame.time.get_ticks()
            if now - load_start >= load_duration:
                break
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit(); sys.exit(0)
            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
            # Animate dots 0..3
            dots = int(((now - load_start) / 350) % 4)
            txt = "Loading" + "."*dots
            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(surf, (12,12,18,255), (0,0,WIDTH,HEIGHT))
            timg = mid_font.render(txt, True, (255,255,160))
            surf.blit(timg, (WIDTH//2 - timg.get_width()//2, HEIGHT//2 - timg.get_height()//2))
            ui_blit(surf)
            pygame.display.flip()
        
        # Countdown items and per-item animation (1s each)
        items = ["3","2","1","GO!"]
        for label in items:
            item_start = pygame.time.get_ticks()
            item_dur = 1000
            while True:
                now = pygame.time.get_ticks()
                t = (now - item_start) / item_dur
                if t >= 1.0:
                    break
                for event in pygame.event.get():
                    if event.type == QUIT:
                        pygame.quit(); sys.exit(0)
                glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
                # Ease in/out for alpha and scale
                # fade-in 0..0.25, hold 0.25..0.75, fade-out 0.75..1.0
                if t < 0.25:
                    a = t/0.25
                elif t > 0.75:
                    a = max(0.0, (1.0 - t)/0.25)
                else:
                    a = 1.0
                # subtle pop scale around 0.9..1.1
                scale = 0.9 + 0.2*(1.0 - abs(2.0*t - 1.0))
                col = (255, 230, 80)  # warm yellow for high contrast
                surf = draw_text_center(label, col, scale=scale, alpha=int(255*a), subtitle=("Get Ready" if label!="GO!" else None))
                ui_blit(surf)
                pygame.display.flip()
        # One final clear before entering scene
        glClearColor(0.5,0.75,1.0,1.0)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)

    # Loading UI
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); loading("LOADING GAME…")
    pygame.time.wait(400)
    # Use extended track!
    track=ExtendedTrack()
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); loading("PLACING ENVIRONMENT…")
    pygame.time.wait(400)

    def show_pause_overlay():
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        surf.fill((0,0,0,160))
        t_big = fonts[0].render("PAUSED", True, (254,224,90))
        surf.blit(t_big, (WIDTH//2-t_big.get_width()//2, HEIGHT//2-t_big.get_height()//2))
        ui_blit(surf)

    def show_start_menu_local():
        title_font = pygame.font.Font(None, 120)
        sub_font = pygame.font.Font(None, 44)
        tip_font = pygame.font.Font(None, 32)
        start_time = pygame.time.get_ticks()
        while True:
            glClearColor(0.5,0.75,1.0,1.0); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for y in range(HEIGHT):
                a = y/HEIGHT
                col = (int(50+100*a), int(140+80*a), int(230-80*a), 255)
                pygame.draw.line(surf, col, (0,y), (WIDTH,y))
            title = title_font.render("ULTRA COASTER", True, (255,255,255))
            shadow = title_font.render("ULTRA COASTER", True, (0,0,0))
            surf.blit(shadow, (WIDTH//2-title.get_width()//2+3, HEIGHT//3-title.get_height()//2+3))
            surf.blit(title, (WIDTH//2-title.get_width()//2, HEIGHT//3-title.get_height()//2))
            sub = sub_font.render("Press Enter/Space to Start", True, (255,230,80))
            surf.blit(sub, (WIDTH//2-sub.get_width()//2, int(HEIGHT*0.58)))
            tips = ["W/S throttle & brake", "Shift boost • Q-/E+ power", "C camera • L light • N day/night"]
            y0 = int(HEIGHT*0.70)
            for i,t in enumerate(tips):
                st = tip_font.render(t, True, (245,245,245))
                surf.blit(st, (WIDTH//2-st.get_width()//2, y0+i*28))
            ui_blit(surf); pygame.display.flip()
            for event in pygame.event.get():
                if event.type == KEYDOWN and (event.key==K_RETURN or event.key==K_SPACE):
                    return
                if event.type == MOUSEBUTTONDOWN: return
                if event.type == QUIT: pygame.quit(); sys.exit(0)
            if (pygame.time.get_ticks() - start_time) > 2500: return

    def start_ready_countdown_local():
        title_font = pygame.font.Font(None, 200)
        sub_font = pygame.font.Font(None, 48)
        for txt,sec in [("READY",0.7),("3",0.7),("2",0.7),("1",0.7),("GO!",0.7)]:
            glClearColor(0.5,0.75,1.0,1.0); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for y in range(HEIGHT):
                a = y/HEIGHT
                col = (int(20+100*a), int(120+100*a), int(230-70*a), 255)
                pygame.draw.line(surf, col, (0,y), (WIDTH,y))
            timg_shadow = title_font.render(txt, True, (0,0,0))
            surf.blit(timg_shadow, (WIDTH//2-timg_shadow.get_width()//2+4, HEIGHT//2-timg_shadow.get_height()//2+4))
            timg=title_font.render(txt,True,(255,230,40) if txt!='GO!' else (110,255,100))
            surf.blit(timg, (WIDTH//2-timg.get_width()//2, HEIGHT//2-timg.get_height()//2))
            hint = "Press Space to start/pause, W/S throttle/brake, Shift boost"
            sh = sub_font.render(hint, True, (255,255,255))
            surf.blit(sh, (WIDTH//2 - sh.get_width()//2, int(HEIGHT*0.72)))
            ui_blit(surf); pygame.display.flip(); pygame.time.wait(int(sec*1000))

    # Polished pre-game intro (loading + countdown) before main loop
    play_intro_sequence()
    # Runtime state initialization
    running = True
    paused = False
    auto_start = 1.2
    need_countdown = False
    # Camera and motion state
    camera_mode = 0
    cam_pos = np.array([0.0, 40.0, 120.0], dtype=float)
    cam_target = np.array([0.0, 25.0, 0.0], dtype=float)
    up_vec = np.array([0.0, 1.0, 0.0], dtype=float)
    # Ride state
    track_pos = 0.0
    speed_norm = 0.0
    target_speed_norm = 0.0
    wheel_rotation = 0.0
    boost_power = 100.0
    boost_strength = 1.0
    # Environment seeds
    sun_pos = np.array([140.0, 160.0, -140.0], dtype=float)
    cloud_seeds = [(random.uniform(-140,140), random.uniform(70,110), random.uniform(-140,140), random.uniform(6,12)) for _ in range(12)]
    mountain_seeds = [(random.uniform(-220,220), random.uniform(35,85), random.uniform(-220,220), random.uniform(22,40)) for _ in range(9)]
    air_balloons = [(random.uniform(-160,160), random.uniform(40,90), random.uniform(-160,160), (random.uniform(0.6,1.0), random.uniform(0.3,0.9), random.uniform(0.3,0.9))) for _ in range(6)]
    trees = [SimpleTree(random.uniform(-180,180), random.uniform(-180,180)) for _ in range(40)]
    car = CoasterCar()

    def export_current_track():
        """Export current ExtendedTrack points to exported_track.txt for inspection."""
        try:
            with open("exported_track.txt", "w", encoding="utf-8") as f:
                for p in track.points:
                    f.write(f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
            print("Track exported to exported_track.txt")
        except Exception as ex:
            print("Export failed:", ex)

    def get_pose_relative(*_args, **_kwargs):
        return None

    while running:
        dt=clock.tick(60)/1000.0; throttle=brake=boost_active=False
        for event in pygame.event.get():
            if event.type==QUIT: running=False
            elif event.type==MOUSEBUTTONDOWN and event.button==1:
                mx,my = pygame.mouse.get_pos()
                for action, rect in CONTROL_BUTTONS:
                    if rect.collidepoint(mx,my):
                        if action=='cam': camera_mode=(camera_mode+1)%3
                        elif action=='pause':
                            paused = not paused
                            if paused: target_speed_norm=0.0; speed_norm=0.0; auto_start=0.0
                        elif action=='reset':
                            track_pos=0.0; speed_norm=0.0; target_speed_norm=0.0; boost_power=100.0; auto_start=1.6; need_countdown=True; paused=False
                        elif action=='export':
                            export_current_track()
                        elif action=='load':
                            try:
                                newt = ExtendedTrack()  # will read spline.txt if present
                                track = newt
                                track_pos=0.0; speed_norm=0.0; target_speed_norm=0.0; need_countdown=True
                                print('Spline loaded (if spline.txt present).')
                            except Exception as ex: print('Load failed:', ex)
                        elif action=='light': LIGHTS_ON = not LIGHTS_ON
                        elif action=='night': NIGHT_MODE = not NIGHT_MODE
                        break
            elif event.type==KEYDOWN:
                if event.key==K_ESCAPE: running=False
                elif event.key==K_c: camera_mode=(camera_mode+1)%3
                elif event.key==K_r:
                    track_pos=0.0; speed_norm=0.0; target_speed_norm=0.0; boost_power=100.0; auto_start=1.6
                    need_countdown = True; paused=False
                elif event.key==K_l: LIGHTS_ON=not LIGHTS_ON
                elif event.key==K_n: NIGHT_MODE = not NIGHT_MODE
                elif event.key==K_SPACE:
                    paused = not paused
                    if paused:
                        target_speed_norm = 0.0
                        speed_norm = 0.0
                        auto_start = 0.0
                elif event.key==K_q:
                    boost_strength = max(0.5, boost_strength - 0.1)
                elif event.key==K_e:
                    boost_strength = min(3.0, boost_strength + 0.1)
                elif event.key==K_x:  # optional extra: X to export quickly
                    export_current_track()
        if need_countdown:
            start_ready_countdown(screen, fonts); need_countdown=False; paused=False; auto_start = 1.2
        if paused:
            glClearColor(0.5,0.75,1.0,1.0)
            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); glLoadIdentity(); show_pause_overlay(); pygame.display.flip(); continue
        keys = pygame.key.get_pressed()
        accel_rate=0.40; brake_rate=0.55; boost_rate=1.40
        if auto_start>0:
            k = 1.0 - max(0.0, auto_start-0)/1.6
            target_speed_norm = min(0.25, target_speed_norm + 0.20*k*dt); throttle=True; auto_start -= dt
        if keys[K_w] or keys[K_UP]: target_speed_norm = min(1.0, target_speed_norm + accel_rate*dt); throttle=True
        if keys[K_s] or keys[K_DOWN]: target_speed_norm = max(0.0, target_speed_norm - brake_rate*dt); brake=True
        if (keys[K_LSHIFT] or keys[K_RSHIFT]) and boost_power>2:
            target_speed_norm = min(1.0, target_speed_norm + boost_rate*boost_strength*dt); boost_active=True; boost_power=max(0, boost_power-26*dt)
        else:
            boost_power=min(100, boost_power+12*dt)
        # Motion pacing
        response=0.20; speed_norm += (target_speed_norm - speed_norm) * response; speed_norm = max(0.0, min(1.0, speed_norm))
        track_pos = (track_pos + speed_norm * BASE_RATE * dt) % 1.0
        wheel_rotation = (wheel_rotation + speed_norm * 90.0 * dt) % 360
        speed_kmh = speed_norm * 72.0
        if LIGHTS_ON: glEnable(GL_LIGHTING)
        else: glDisable(GL_LIGHTING)
        pos,tang,norm = track.get_pos(track_pos)
        world_up = np.array([0,1,0]); stable_up = normalize(norm*0.4 + world_up*0.6)
        if camera_mode==0:
            target_pos=pos+stable_up*3.8+tang*2.2;target_look=pos+tang*54
            cam_pos+=(target_pos-cam_pos)*0.12; cam_target+=(target_look-cam_target)*0.12; up_vec=stable_up
        elif camera_mode==1:
            target_pos=pos-tang*22+stable_up*15
            cam_pos+=(target_pos-cam_pos)*0.11; cam_target+=(pos-cam_target)*0.11; up_vec=world_up
        else:
            dist=168;height=68;angle=track_pos*2*math.pi; target_pos=np.array([dist*math.cos(angle),height,dist*math.sin(angle)])
            cam_pos+=(target_pos-cam_pos)*0.10; cam_target+=(pos-cam_target)*0.10; up_vec=world_up
        glClearColor(0.5,0.75,1.0,1.0)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); glLoadIdentity();
        gluLookAt(cam_pos[0],cam_pos[1],cam_pos[2],cam_target[0],cam_target[1],cam_target[2],up_vec[0],up_vec[1],up_vec[2]);
        draw_ground(); track.draw()
        # Simple environment
        glDisable(GL_LIGHTING)
        # Day/Night sky objects
        if not NIGHT_MODE:
            # Sun
            glColor3f(1.0,0.95,0.65)
            glPushMatrix(); glTranslatef(sun_pos[0], sun_pos[1], sun_pos[2]); q=gluNewQuadric(); gluSphere(q, 6.5, 18, 16); gluDeleteQuadric(q); glPopMatrix()
            # Clouds
            glColor3f(0.96,0.98,1.0)
            for cx,cy,cz,rr in cloud_seeds:
                glPushMatrix(); glTranslatef(cx, cy, cz)
                q=gluNewQuadric();
                gluSphere(q, rr, 16, 14)
                glTranslatef(rr*0.9, rr*0.15, -rr*0.3); gluSphere(q, rr*0.8, 14, 12)
                glTranslatef(-rr*1.4, -rr*0.05, rr*0.4); gluSphere(q, rr*0.7, 12, 10)
                gluDeleteQuadric(q)
                glPopMatrix()
        else:
            # Stars
            glPointSize(2.0)
            glBegin(GL_POINTS)
            glColor3f(1,1,1)
            for i in range(200):
                glVertex3f(random.uniform(-300,300), random.uniform(80,200), random.uniform(-300,300))
            glEnd()
        # Mountains removed for a clear track view
        # Air balloons
        tsec = pygame.time.get_ticks()/1000.0
        for bx,by,bz,cc in air_balloons:
            glPushMatrix(); glTranslatef(bx, by+2.0*math.sin(tsec*0.7 + bx*0.1), bz)
            glColor3f(0.25,0.25,0.25)
            glRotatef(-90,1,0,0); q=gluNewQuadric(); gluCylinder(q,0.02,0.02,1.6,6,1); glRotatef(90,1,0,0)
            # Dim balloons slightly at night
            scale = 0.7 if NIGHT_MODE else 1.0
            glColor3f(cc[0]*scale, cc[1]*scale, cc[2]*scale)
            gluSphere(q, 0.9, 18, 16); gluDeleteQuadric(q)
            glPopMatrix()
        glEnable(GL_LIGHTING)
        # Caves removed
        for tree in trees: tree.draw()
        car.draw(pos,tang,norm,wheel_rotation,0.0,get_pose_relative)
        # UI
        journey_progress = track_pos % 1.0
        time_left = max(0, JOURNEY_TIME * (1-journey_progress))
        draw_ui(screen, fonts, { 'spd':speed_kmh, 'max':72.0, 'throttle':throttle, 'brake':brake, 'boost':boost_active, 'cam':camera_mode, 'prog': journey_progress, 'time': time_left, 'paused': paused, 'light_on': LIGHTS_ON, 'boost_power': boost_power, 'boost_strength': boost_strength, 'night': NIGHT_MODE })
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()


