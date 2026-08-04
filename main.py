# import everything
import math
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import random
import time


# maze geneartion
mazeSize = 25       # cells per side
cellSize = 4.0      # world units per cell
wallThick = 0.25    # how thick the walls
wallHeight = 5.0    # how tall the walls
playerRadius = 0.3  # add a general border for collisions
mazeSpan = mazeSize * cellSize # actual physical size

ceilingHeight = wallHeight * 2 # its in the name
pendantY = wallHeight + 1.5   # hangs down from the tall ceiling, closer to shelf height
ceilingLights = [
    (mazeSpan*0.2, pendantY, mazeSpan*0.2),
    (mazeSpan*0.2, pendantY, mazeSpan*0.8),
    (mazeSpan*0.8, pendantY, mazeSpan*0.2),
    (mazeSpan*0.8, pendantY, mazeSpan*0.8),
    (mazeSpan*0.5, pendantY, mazeSpan*0.5),
]

goalX = (mazeSize - 0.5) * cellSize # goal parameters
goalZ = (mazeSize - 0.5) * cellSize

# simple random cell picker
def pickRandomCells(size, avoid, count):
    cells = set()
    while len(cells) < count:
        cell = (random.randrange(size), random.randrange(size))
        if cell not in avoid and cell not in cells:
            cells.add(cell)
    return cells

# this one isn't mine, found it online, but the preformance imporvment increased 10 fold so it gotta stay
def buildWallList(walls, textureId, texUV):
    listId = glGenLists(1)
    glNewList(listId, GL_COMPILE)
    glBindTexture(GL_TEXTURE_2D, textureId)
    for xMin, xMax, zMin, zMax in walls:
        renderMaze(xMin, xMax, zMin, zMax, -2, wallHeight, texUV)
    glEndList()
    return listId

# random maze generator
def generateMaze(size):
    # produce a grid for which all directions are closed initally
    grid = [[{'N': True, 'S': True, 'E': True, 'W': True} for _ in range(size)] for _ in range(size)]
    visited = [[False]*size for _ in range(size)] # all cells are unvisited
    opposite = {'N':'S', 'S':'N', 'E':'W', 'W':'E'} # simple opposite dictionary

    c, r = 0, 0
    visited[c][r] = True
    stack = [(c, r)] # start a stack at the original cell

    while stack:
        c, r = stack[-1]
        options = []
        # for each cell, determine if cells around are potential next cell canadites and mark
        if r > 0 and not visited[c][r-1]: options.append(('N', c, r-1))
        if r < size-1 and not visited[c][r+1]: options.append(('S', c, r+1))
        if c > 0 and not visited[c-1][r]: options.append(('W', c-1, r))
        if c < size-1 and not visited[c+1][r]: options.append(('E', c+1, r))

        # given the collection of canadites, randomly pick one and drop a wall, and start the stack by the next cell
        if options:
            d, nc, nr = random.choice(options)
            grid[c][r][d] = False
            grid[nc][nr][opposite[d]] = False
            visited[nc][nr] = True
            stack.append((nc, nr))
        else:
            stack.pop()

    return grid
    
# build the wall layout
def buildWalls(grid, size):
    walls = []  # each entry: (xMin, xMax, zMin, zMax)

    def hWall(x0, z): # horizontal
        walls.append((x0 - wallThick/2, x0 + cellSize + wallThick/2,
                      z - wallThick/2, z + wallThick/2))

    def vWall(x, z0): # vertical
        walls.append((x - wallThick/2, x + wallThick/2,
                      z0 - wallThick/2, z0 + cellSize + wallThick/2))

    # for every cell, position all four walls
    for c in range(size):
        for r in range(size):
            cell = grid[c][r]
            x0, z0 = c * cellSize, r * cellSize
            if cell['N']: hWall(x0, z0)
            if cell['W']: vWall(x0, z0)
            if r == size - 1 and cell['S']: hWall(x0, z0 + cellSize)
            if c == size - 1 and cell['E']: vWall(x0 + cellSize, z0)

    return walls

# builing walls (reused from HW5, just swapped out d)
def renderMaze(xMin, xMax, zMin, zMax, yMin, yMax, texture):
    glBegin(GL_QUADS)

    vertices = ((xMax, yMin, zMin), (xMax, yMax, zMin), (xMin, yMax, zMin), (xMin, yMin, zMin),
                (xMax, yMin, zMax), (xMax, yMax, zMax), (xMin, yMin, zMax), (xMin, yMax, zMax))

    surfaces = ((0,1,2,3), (3,2,7,6), (6,7,5,4), (4,5,1,0), (1,5,7,2), (4,0,3,6))
    normals  = ((0,0,-1), (-1,0,0), (0,0,1), (1,0,0), (0,1,0), (0,-1,0))

    for surface_index, surface in enumerate(surfaces):
        glNormal3fv(normals[surface_index])
        for vertex_index, vertex in enumerate(surface):
            glTexCoord2fv(texture[surface_index][vertex_index])
            glVertex3fv(vertices[vertex])
    glEnd()

# just two planes interceting and adding a simple sin hover
def renderBeacon(x, z, t, r, g, b, launched):
    # if up on lader, makesure all beacons are risen as well
    if(launched):
        hover = ceilingHeight - 1.0
    else:
        hover = 0.5
        
    # basic hovering math
    y = hover + math.sin(t * 2) * 0.3
    size = 0.6

    # just make it a plane semi transparent color, no texture or lighting
    glDisable(GL_TEXTURE_2D)
    glDisable(GL_LIGHTING)            
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(r, g, b, 0.85)

    glBegin(GL_QUADS)
    # plane facing along Z
    glVertex3f(x - size, y - size, z)
    glVertex3f(x + size, y - size, z)
    glVertex3f(x + size, y + size, z)
    glVertex3f(x - size, y + size, z)
    # plane facing along X (the "cross")
    glVertex3f(x, y - size, z - size)
    glVertex3f(x, y - size, z + size)
    glVertex3f(x, y + size, z + size)
    glVertex3f(x, y + size, z - size)
    glEnd()

    glDisable(GL_BLEND)
    glEnable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)

# simple plane, but reuses the same texture spread evenly
def Floor():
    glColor4f(1, 1, 1, 1)
    glNormal3f(0, 1, 0)
    size = mazeSize * cellSize
    tileSize = 2.5
    rep = size / tileSize
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0);     glVertex3f(0, -2, 0) # found this online when finding how to make the texture repeat
    glTexCoord2f(rep, 0);   glVertex3f(size, -2, 0)
    glTexCoord2f(rep, rep); glVertex3f(size, -2, size)
    glTexCoord2f(0, rep);   glVertex3f(0, -2, size)
    glEnd()
    
# exact same as Floor()
def Ceiling():
    glColor4f(1, 1, 1, 1)
    glNormal3f(0, -1, 0)
    size = mazeSize * cellSize
    tileSize = 2.5
    rep = size / tileSize
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0);     glVertex3f(0, ceilingHeight, 0)
    glTexCoord2f(rep, 0);   glVertex3f(size, ceilingHeight, 0)
    glTexCoord2f(rep, rep); glVertex3f(size, ceilingHeight, size)
    glTexCoord2f(0, rep);   glVertex3f(0, ceilingHeight, size)
    glEnd()

# simply place 4 planes to entrap the maze
def renderOuterWalls():
    glDisable(GL_TEXTURE_2D)
    glColor4f(0.5, 0.5, 0.4, 1.0)

    glBegin(GL_QUADS)
    # north edge (z = 0), facing +Z into the maze
    glNormal3f(0, 0, 1)
    glVertex3f(0, wallHeight, 0); glVertex3f(mazeSpan, wallHeight, 0)
    glVertex3f(mazeSpan, ceilingHeight, 0); glVertex3f(0, ceilingHeight, 0)

    # south edge (z = mazeSpan), facing -Z
    glNormal3f(0, 0, -1)
    glVertex3f(mazeSpan, wallHeight, mazeSpan); glVertex3f(0, wallHeight, mazeSpan)
    glVertex3f(0, ceilingHeight, mazeSpan); glVertex3f(mazeSpan, ceilingHeight, mazeSpan)

    # west edge (x = 0), facing +X
    glNormal3f(1, 0, 0)
    glVertex3f(0, wallHeight, mazeSpan); glVertex3f(0, wallHeight, 0)
    glVertex3f(0, ceilingHeight, 0); glVertex3f(0, ceilingHeight, mazeSpan)

    # east edge (x = mazeSpan), facing -X
    glNormal3f(-1, 0, 0)
    glVertex3f(mazeSpan, wallHeight, 0); glVertex3f(mazeSpan, wallHeight, mazeSpan)
    glVertex3f(mazeSpan, ceilingHeight, mazeSpan); glVertex3f(mazeSpan, ceilingHeight, 0)
    glEnd()

    glEnable(GL_TEXTURE_2D)

# original code from the FPS python file provided by Proffesor Dan
def renderHud(font, bigFont, clock, startTime, cam_x, cam_z, winWidth, winHeight, won, winTime, launched, speedBoosted, drowsy):
    elapsed = time.time() - startTime
    cellX, cellZ = int(cam_x // cellSize), int(cam_z // cellSize)

    lines = [
        f"Time: {elapsed:.1f}s",
        f"Cell: ({cellX}, {cellZ})",
        f"FPS: {clock.get_fps():.0f}",
    ]
    
    if launched:
        lines.append("~ Overlook active ~")
        
    if speedBoosted:
        lines.append("~ Speed Boost! ~")
        
    if drowsy:
        lines.append("~ Getting drowsy... ~")

    # Per line, create text, make into image, draw the image directly on the screen, move to next line
    y = winHeight - 20
    for line in lines:
        text = font.render(line, True, (255, 255, 255), (0, 0, 0))
        data = pygame.image.tostring(text, "RGBA", True)
        glWindowPos2d(10, y)
        glDrawPixels(text.get_width(), text.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, data)
        y -= text.get_height() + 4   # step down for the next line
        
    # win message (same mechanism for top left hud)
    if won:
        winLines = ["YOU WIN", f"Time: {winTime:.1f}s"]
        # make sure its actually centerd
        totalH = sum(bigFont.size(l)[1] for l in winLines)
        y = winHeight / 2 + totalH / 2
        for line in winLines:
            text = bigFont.render(line, True, (0, 255, 0), (0, 0, 0))
            data = pygame.image.tostring(text, "RGBA", True)
            x = int((winWidth - text.get_width()) / 2)
            glWindowPos2d(x, int(y))
            glDrawPixels(text.get_width(), text.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, data)
            y -= text.get_height() + 4
  
# same load texture from previous HWs
def loadTexture(filename):
    textureSurface = pygame.image.load(filename)
    textureData = pygame.image.tostring(textureSurface, "RGBA", 1)
    width = textureSurface.get_width()
    height = textureSurface.get_height()

    texid = glGenTextures(1)

    glBindTexture(GL_TEXTURE_2D, texid)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height,
                 0, GL_RGBA, GL_UNSIGNED_BYTE, textureData)

    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
    # found this that allows the texture to be squished in wall thick sides
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glGenerateMipmap(GL_TEXTURE_2D)

    return texid

# simple collision check
def collides(x, z, walls):
    for xMin, xMax, zMin, zMax in walls:
        if (xMin - playerRadius <= x <= xMax + playerRadius and
            zMin - playerRadius <= z <= zMax + playerRadius):
            return True
    return False

def main():
    pygame.init()
    info = pygame.display.Info()
    # should be windowed full screen
    display = (info.current_w, info.current_h)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL | pygame.NOFRAME)
    clock = pygame.time.Clock()
 
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(65, (display[0] / display[1]), 0.1, mazeSpan * 2)
 
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)
    
    glEnable(GL_TEXTURE_2D)
    glClearColor(0.25, 0.16, 0.10, 1.0)
    
    # textures
    dirtTex = loadTexture('assets/checkers.webp')
    wallTex_id = loadTexture('assets/bookshelf.jpeg')
    ceilingTex = loadTexture('assets/ceiling_gold.jpg')
    # wall cords
    uv = ((0,0), (0,1), (1,1), (1,0))
    wallTex = (uv, uv, uv, uv, uv, uv)
 
    # inital camera/player set up
    pitch = 25
    yaw = 0
    spawnX, spawnY, spawnZ = 1.0, 0.0, 1.0
    cam_x, cam_y, cam_z = spawnX, spawnY, spawnZ
    speed = 6.0
    sens = 0.15
    
    # Mouse Stuff
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    pygame.mouse.get_rel()
    
    #FPS/HUD Stuff and initalize win tracker
    font = pygame.font.SysFont("Arial", 18)
    bigFont = pygame.font.SysFont("Arial", 48)
    startTime = time.time()
    won = False
    winTime = 0.0
    
    # build the maze once, use to be every heavy but now with wallList much faster 
    walls = buildWalls(generateMaze(mazeSize), mazeSize)
    wallList = buildWallList(walls, wallTex_id, wallTex)
    
    # Ladder powerup, randomly spawn and given one right at the start
    ladderCellList = list(pickRandomCells(mazeSize, {(0, 0), (mazeSize-1, mazeSize-1)}, mazeSize // 3))
    ladderCells = set(ladderCellList)
    ladderInfo = [(cell, ((cell[0]+0.5)*cellSize, (cell[1]+0.5)*cellSize)) for cell in ladderCellList]
    usedLadderCells = set()
    launchHeight = ceilingHeight - 1.0
    launchDuration = 6.0
    
    # start the run already airborne, point down
    launched = True
    launchTimer = launchDuration
    cam_y = launchHeight
    pitch = -60.0
    wasInLadderCell = False
    
    # Speed boost (random cell each maze), make sure to avoid lader, start, and goal
    speedBoostCount = mazeSize // 3
    avoidCells = {(0, 0), (mazeSize-1, mazeSize-1)} | ladderCells
    speedCells = pickRandomCells(mazeSize, avoidCells, speedBoostCount)
    # center the power up at the cells
    speedPositions = [((c + 0.5) * cellSize, (r + 0.5) * cellSize) for c, r in speedCells]
    # actual speed buff
    speedBoostMultiplier = 1.6
    speedBoostDuration = 4.0
    
    speedBoosted = False
    speedBoostTimer = 0.0
    wasInSpeedCell = False
    
    # drowsey debuff (crt c crtl v speed)
    drowsyCells = pickRandomCells(mazeSize, avoidCells, mazeSize // 3)
    drowsyPositions = [((c + 0.5) * cellSize, (r + 0.5) * cellSize) for c, r in drowsyCells]
    drowsyDuration = 5.0
    
    drowsy = False
    drowsyTimer = 0.0
    wasInDrowsyCell = False
    
    # lighting
    glEnable(GL_LIGHTING)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, [0.22, 0.22, 0.24, 1.0])
    # produce 5 lights eavnly spaced out 
    for i in range(len(ceilingLights)):
        glEnable(GL_LIGHT0 + i)
        glLightfv(GL_LIGHT0 + i, GL_DIFFUSE, [1.0, 0.9, 0.7, 1.0])
        glLightf(GL_LIGHT0 + i, GL_CONSTANT_ATTENUATION, 1.0)
        glLightf(GL_LIGHT0 + i, GL_LINEAR_ATTENUATION, 0.015)
        glLightf(GL_LIGHT0 + i, GL_QUADRATIC_ATTENUATION, 0.003)
 
    print("COSC 4370 HW 5 by Alexander Betancourt")
    print("WASD move | Mouse look | R: full reset | T: reset to start | N: new maze | ESC: quit")
    print("Beacons: gold=goal, blue=overlook, green=speed boost, purple=drowsy zone")
 
    while True:
        dt = clock.tick(60) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
                elif event.key == pygame.K_r:          # full reset, same maze
                    cam_x, cam_z = spawnX, spawnZ
                    yaw, pitch = 0.0, -60.0
                    startTime = time.time()
                    
                    won = False # reset win
                    winTime = 0.0
                    
                    launched = True # reset camera back to launch height
                    launchTimer = launchDuration
                    cam_y = launchHeight
                    wasInLadderCell = False
                    usedLadderCells = set()
                    
                    speedBoosted = False; wasInSpeedCell = False # reset drowsy and speed
                    drowsy = False; wasInDrowsyCell = False
                    
                elif event.key == pygame.K_t:          # reset-to-start, keep view, same maze
                    cam_x, cam_z = spawnX, spawnZ
                    startTime = time.time()
                    
                    won = False # reset win
                    winTime = 0.0
                    
                    launched = True # reset camera back to launch height
                    launchTimer = launchDuration
                    cam_y = launchHeight
                    wasInLadderCell = False
                    usedLadderCells = set()
                    
                    speedBoosted = False; wasInSpeedCell = False # reset drowsy and speed
                    drowsy = False; wasInDrowsyCell = False
                    
                elif event.key == pygame.K_n:   # full reset, re-generate maze
                    walls = buildWalls(generateMaze(mazeSize), mazeSize) # create the new mazelist
                    glDeleteLists(wallList, 1)
                    wallList = buildWallList(walls, wallTex_id, wallTex)
                    
                    ladderCellList = list(pickRandomCells(mazeSize, {(0, 0), (mazeSize-1, mazeSize-1)},  mazeSize // 3)) # have to respawn a new set of ladders
                    ladderCells = set(ladderCellList)
                    ladderInfo = [(cell, ((cell[0]+0.5)*cellSize, (cell[1]+0.5)*cellSize)) for cell in ladderCellList]
                    usedLadderCells = set()
                    
                    speedCells = pickRandomCells(mazeSize, {(0,0), (mazeSize-1, mazeSize-1)} | ladderCells, speedBoostCount) # have to respawn a new set of speed booster
                    speedPositions = [((c + 0.5) * cellSize, (r + 0.5) * cellSize) for c, r in speedCells]
                    speedBoosted = False; wasInSpeedCell = False
                    
                    drowsyCells = pickRandomCells(mazeSize, {(0,0), (mazeSize-1, mazeSize-1)} | ladderCells, mazeSize // 3) # have to respawn a new set of drowsey debuff
                    drowsyPositions = [((c + 0.5) * cellSize, (r + 0.5) * cellSize) for c, r in drowsyCells]
                    drowsy = False; wasInDrowsyCell = False
                    
                    cam_x, cam_z = spawnX, spawnZ
                    yaw = 0.0
                    startTime = time.time()
                    
                    won = False
                    winTime = 0.0
                    
                    launched = True
                    launchTimer = launchDuration
                    cam_y = launchHeight
                    pitch = -60.0
                    wasInLadderCell = False
 
            
        # get mouse movment
        mdx, mdy = pygame.mouse.get_rel()
        # drowsy manipulates sens
        if drowsy:
            effectiveSens = sens * 0.4
        else:
            effectiveSens = sens
        
        yaw += mdx * effectiveSens
        pitch += mdy * effectiveSens
        pitch = max(-89, min(89, pitch)) # make sure camera can't flip vertically
        
        # simple win check
        cellX, cellZ = int(cam_x // cellSize), int(cam_z // cellSize)
        if not won and cellX == mazeSize - 1 and cellZ == mazeSize - 1:
            won = True
            winTime = time.time() - startTime
            
        # ladder check
        inLadderCell = (cellX, cellZ) in ladderCells
        if inLadderCell and not wasInLadderCell and not launched and (cellX, cellZ) not in usedLadderCells:
            launched = True
            usedLadderCells.add((cellX, cellZ)) # can only use once
            # launch player up for launch duration
            launchTimer = launchDuration
            cam_y = launchHeight
            pitch = -60.0
        wasInLadderCell = inLadderCell
        
        # make sure to drop down once timer is gone
        if launched:
            launchTimer -= dt
            if launchTimer <= 0:
                launched = False
                cam_y = spawnY
    
        # speed check
        inSpeedCell = (cellX, cellZ) in speedCells
        if inSpeedCell and not wasInSpeedCell and not speedBoosted:
            speedBoosted = True
            speedBoostTimer = speedBoostDuration
        wasInSpeedCell = inSpeedCell
        
        # speed till timer is done
        if speedBoosted:
            speedBoostTimer -= dt
            if speedBoostTimer <= 0:
                speedBoosted = False
                
        # drowsey check
        inDrowsyCell = (cellX, cellZ) in drowsyCells
        if inDrowsyCell and not wasInDrowsyCell and not drowsy:
            drowsy = True
            drowsyTimer = drowsyDuration
        wasInDrowsyCell = inDrowsyCell
        
        # drowsy till timer is done
        if drowsy:
            drowsyTimer -= dt
            if drowsyTimer <= 0:
                drowsy = False
        
 
        # movement relative to looking, use to be tank controls but one youtube tutorial later
        rad = math.radians(yaw)
        fx, fz = math.sin(rad), -math.cos(rad)   # forward vector
        rx, rz = math.cos(rad), math.sin(rad)    # right vector
        
        step = speed * dt
        dx = dz = 0.0
        
        # produce a canadite direction movement to head to
        key = pygame.key.get_pressed()
        if key[pygame.K_w]:
            dx += fx * step; dz += fz * step
        if key[pygame.K_s]:
            dx -= fx * step; dz -= fz * step
        if key[pygame.K_d]:
            dx += rx * step; dz += rz * step
        if key[pygame.K_a]:
            dx -= rx * step; dz -= rz * step
        if key[pygame.K_LSHIFT]: # shift to run
            speed = 9.0
        else:
            speed = 6.0
            
        # speed/drowsy speed manipulators
        if speedBoosted:
            speed *= speedBoostMultiplier
        if drowsy:
            speed *= 0.5
        
        # ladder manipulator
        if launched:
            dx = dz = 0.0
        
        # collision check, seperate per x/y axis, if canadite movement is valid allow it
        newX = cam_x + dx
        if not collides(newX, cam_z, walls):
            cam_x = newX
        newZ = cam_z + dz
        if not collides(cam_x, newZ, walls):
            cam_z = newZ

        # render
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # for drowsey, add a simple sin sway
        if drowsy:
            swayPitch = math.sin(time.time() * 3) * 4
            swayYaw = math.cos(time.time() * 2) * 3
        else:
            swayPitch = swayYaw = 0.0
        
        # camera movement plus potentially drowsey
        glRotatef(pitch + swayPitch, 1, 0, 0)
        glRotatef(yaw + swayYaw, 0, 1, 0)
        
        glTranslatef(-cam_x, -cam_y, -cam_z)
        
        # ceiling lights
        for i, pos in enumerate(ceilingLights):
            glLightfv(GL_LIGHT0 + i, GL_POSITION, [pos[0], pos[1], pos[2], 1.0])
        
        # redeer non maze objects
        glBindTexture(GL_TEXTURE_2D, dirtTex)
        Floor()
        glBindTexture(GL_TEXTURE_2D, ceilingTex)
        Ceiling()
        glCallList(wallList)
        renderOuterWalls()
        
        # render the beacon powerups, 
        renderBeacon(goalX, goalZ, time.time(), 1, 0.85, 0.2, launched) # goal
        for cell, (lx, lz) in ladderInfo:
            if cell not in usedLadderCells:
                renderBeacon(lx, lz, time.time(), 0.2, 0.85, 1, launched)
        for sx, sz in speedPositions: # speed
            renderBeacon(sx, sz, time.time(), 0.3, 1.0, 0.3, launched)
        for dx_, dz_ in drowsyPositions: # debuff
            renderBeacon(dx_, dz_, time.time(), 0.6, 0.4, 0.9, launched)
        
        # Hud
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)
        renderHud(font, bigFont, clock, startTime, cam_x, cam_z, display[0], display[1], won, winTime, launched, speedBoosted, drowsy)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_DEPTH_TEST)
        
 
        pygame.display.flip()
main()
