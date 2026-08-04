# library-maze-opengl

First-person maze game in Python/PyOpenGL — a procedurally generated library with traps, power-ups, and dynamic lighting.

A randomly-generated first-person maze built with Python, pygame, and legacy (fixed-function) OpenGL. Explore an endless library of shifting bookshelves, dodge drowsy zones and speed boosts, and use the overlook ladder to scout your path from above.

Built for COSC 4370 (Computer Graphics), Homework 5.

## Features

- Randomized maze generation (recursive backtracker / randomized DFS), 25x25 cells
- Textured walls (bookshelves), floor, and ceiling
- Real-time lighting: ceiling pendant lights, a light that follows the player, and ambient fill
- Collision detection with wall-sliding (no clipping through walls)
- Position (grid cell) and elapsed time displayed on screen
- Win detection with an on-screen banner and final time
- Optimized wall rendering via GL display lists (holds a smooth frame rate even at large maze sizes)

## Traps & Power-Ups

Each is marked in-world by a colored glowing beacon and gives on-screen feedback when active:

| Beacon | Effect |
|---|---|
| 🟡 Gold | Goal marker |
| 🔵 Blue | **Overlook** — launches the player above the walls for a timed bird's-eye view. Single-use per location. The player also starts every run already airborne for a free establishing view. |
| 🟢 Green | **Speed boost** — temporarily increases movement speed |
| 🟣 Purple | **Drowsy zone** — temporarily slows movement, reduces mouse sensitivity, and adds a visual camera sway |

## Controls

| Key | Action |
|---|---|
| `W` `A` `S` `D` | Move |
| Mouse | Look around |
| `Shift` | Sprint |
| `R` | Full reset (new position, view, and timer — same maze) |
| `T` | Reset to start, keep current view (same maze) |
| `N` | Re-randomize the maze (new layout, position, and timer) |
| `Esc` | Quit |

## How to Run

**Requirements**
- Python 3
- `pygame` — `pip install pygame`
- `PyOpenGL` — `pip install PyOpenGL PyOpenGL_accelerate`

**Setup**
1. Keep the `.py` file and the `assets/` folder together in the same directory (`assets/checkers.webp`, `assets/bookshelf.jpeg`, `assets/ceiling_gold.jpg` must sit next to the script).
2. From that directory, run:
   ```
   python main.py
   ```
3. The game opens in windowed fullscreen. Move the mouse to look around — the cursor is captured automatically.

## Assets

| File | Used for |
|---|---|
| `assets/checkers.webp` | Floor texture |
| `assets/bookshelf.jpeg` | Wall texture |
| `assets/ceiling_gold.jpg` | Ceiling texture |

## Attributions

- HUD text rendering (`glWindowPos2d`/`glDrawPixels`) adapted from the FPS display example provided by Professor Dan.
- `loadTexture()` reused/adapted from prior COSC 4370 homeworks.
- Display-list optimization technique for wall geometry found online (used to fix a major frame-rate issue at larger maze sizes).
