import pygame
import random
import math
import time
import heapq

# ===============================
# CONFIGURATION
# ===============================
WIDTH, HEIGHT = 1000, 700
GRID_WIDTH = 700
PANEL_WIDTH = 300
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dynamic Pathfinding Agent")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)

# Colors
WHITE = (245,245,245)
BLACK = (30,30,30)
GRAY = (200,200,200)
DARK_GRAY = (50,50,50)
GREEN = (0,200,0)
PURPLE = (160,32,240)
ORANGE = (255,140,0)
YELLOW = (255,255,0)
RED = (255,100,100)
BLUE = (0,0,255)

# ===============================
# NODE AND GRID
# ===============================
class Node:
    def __init__(self, r, c):
        self.row, self.col = r, c
        self.is_wall = False
        self.reset()

    def reset(self):
        self.g = float("inf")
        self.h = 0
        self.f = float("inf")
        self.parent = None

class Grid:
    def __init__(self, rows, cols):
        self.rows, self.cols = rows, cols
        self.cell = GRID_WIDTH // cols
        self.grid = [[Node(r,c) for c in range(cols)] for r in range(rows)]
        self.start = self.grid[0][0]
        self.goal = self.grid[rows-1][cols-1]

    def draw(self, path=[], visited=set(), frontier=set()):
        for r in range(self.rows):
            for c in range(self.cols):
                node = self.grid[r][c]
                color = WHITE
                if node.is_wall: color = BLACK
                if node == self.start: color = ORANGE
                if node == self.goal: color = PURPLE
                if node in frontier: color = YELLOW
                if node in visited: color = RED
                if node in path: color = GREEN
                pygame.draw.rect(screen, color,
                                 (c*self.cell, r*self.cell, self.cell, self.cell))
                pygame.draw.rect(screen, GRAY,
                                 (c*self.cell, r*self.cell, self.cell, self.cell), 1)

    def neighbors(self, node):
        directions = [(1,0),(-1,0),(0,1),(0,-1)]
        result = []
        for dr,dc in directions:
            r, c = node.row+dr, node.col+dc
            if 0<=r<self.rows and 0<=c<self.cols:
                if not self.grid[r][c].is_wall:
                    result.append(self.grid[r][c])
        return result

# ===============================
# HEURISTICS
# ===============================
def manhattan(a,b):
    return abs(a.row-b.row) + abs(a.col-b.col)

def euclidean(a,b):
    return math.sqrt((a.row-b.row)**2 + (a.col-b.col)**2)

# ===============================
# PATH UTILITIES
# ===============================
def build_path(goal):
    path = []
    while goal.parent:
        path.append(goal)
        goal = goal.parent
    path.reverse()
    return path

# ===============================
# SEARCH ALGORITHM
# ===============================
def search(grid, heuristic, algo):
    for row in grid.grid:
        for node in row:
            node.reset()

    start, goal = grid.start, grid.goal
    start.g = 0
    start.h = heuristic(start, goal)
    start.f = start.h

    pq = []
    heapq.heappush(pq, (start.f, id(start), start))
    visited_nodes = set()
    frontier_nodes = set([start])

    while pq:
        _, _, current = heapq.heappop(pq)
        frontier_nodes.discard(current)
        visited_nodes.add(current)

        if current == goal:
            return build_path(goal), visited_nodes, frontier_nodes

        for nb in grid.neighbors(current):
            if nb in visited_nodes:
                continue

            if algo == "A*":
                temp_g = current.g + 1
                if temp_g < nb.g:
                    nb.g = temp_g
                    nb.h = heuristic(nb, goal)
                    nb.f = nb.g + nb.h
                    nb.parent = current
                    heapq.heappush(pq, (nb.f, id(nb), nb))
                    frontier_nodes.add(nb)
            else:  # GBFS
                nb.h = heuristic(nb, goal)
                nb.f = nb.h
                nb.parent = current
                heapq.heappush(pq, (nb.f, id(nb), nb))
                frontier_nodes.add(nb)

    return [], visited_nodes, frontier_nodes

# ===============================
# MAP UTILITIES
# ===============================
def random_map(grid, density=0.3):
    for row in grid.grid:
        for node in row:
            if node not in (grid.start, grid.goal):
                node.is_wall = random.random() < density

def spawn_wall(grid, prob, path):
    if random.random() < prob:
        r = random.randint(0, grid.rows-1)
        c = random.randint(0, grid.cols-1)
        node = grid.grid[r][c]
        if node not in path and node not in (grid.start, grid.goal):
            node.is_wall = True
            return node in path
    return False

# ===============================
# PANEL DRAWING
# ===============================
def draw_panel(algo, heur, visited, cost, t, dynamic):
    pygame.draw.rect(screen, DARK_GRAY, (GRID_WIDTH,0,PANEL_WIDTH,HEIGHT))
    info = [
        f"Algorithm: {algo}",
        f"Heuristic: {heur}",
        f"Dynamic: {'ON' if dynamic else 'OFF'}",
        f"Visited: {visited}",
        f"Path Cost: {cost}",
        f"Time: {t:.2f} ms",
        "",
        "SPACE - Run",
        "R - Random Map",
        "C - Clear Map",
        "D - Toggle Dynamic",
        "H - Toggle Heuristic",
        "A - Toggle Algorithm"
    ]
    y = 20
    for line in info:
        screen.blit(font.render(line, True, WHITE), (GRID_WIDTH+10, y))
        y += 30

# ===============================
# MAIN LOOP
# ===============================
def main():
    grid = Grid(25,25)
    algorithm = "A*"
    heuristic = manhattan
    heuristic_name = "Manhattan"
    dynamic = False

    path, visited_nodes, frontier_nodes = [], set(), set()
    move_i = 0
    exec_time = 0
    cost = 0

    running = True
    while running:
        clock.tick(FPS)
        screen.fill(WHITE)
        grid.draw(path, visited_nodes, frontier_nodes)
        draw_panel(algorithm, heuristic_name, len(visited_nodes), cost, exec_time, dynamic)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Mouse - place/remove walls
            if pygame.mouse.get_pressed()[0]:
                x,y = pygame.mouse.get_pos()
                if x < GRID_WIDTH:
                    r,c = y//grid.cell, x//grid.cell
                    node = grid.grid[r][c]
                    if node not in (grid.start, grid.goal):
                        node.is_wall = True

            if pygame.mouse.get_pressed()[2]:
                x,y = pygame.mouse.get_pos()
                if x < GRID_WIDTH:
                    r,c = y//grid.cell, x//grid.cell
                    grid.grid[r][c].is_wall = False

            # Keyboard controls
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    random_map(grid)
                    path, visited_nodes, frontier_nodes = [], set(), set()
                    move_i = 0
                if event.key == pygame.K_c:
                    for row in grid.grid:
                        for node in row:
                            node.is_wall = False
                    path, visited_nodes, frontier_nodes = [], set(), set()
                    move_i = 0
                if event.key == pygame.K_d:
                    dynamic = not dynamic
                if event.key == pygame.K_h:
                    if heuristic == manhattan:
                        heuristic = euclidean
                        heuristic_name = "Euclidean"
                    else:
                        heuristic = manhattan
                        heuristic_name = "Manhattan"
                if event.key == pygame.K_a:
                    algorithm = "GBFS" if algorithm=="A*" else "A*"
                if event.key == pygame.K_SPACE:
                    start_time = time.time()
                    path, visited_nodes, frontier_nodes = search(grid, heuristic, algorithm)
                    exec_time = (time.time()-start_time)*1000
                    cost = len(path)
                    move_i = 0

        # Dynamic Mode - move agent step-by-step
        if dynamic and path:
            if move_i < len(path):
                # Check if path is blocked
                if path[move_i].is_wall:
                    grid.start = path[move_i-1] if move_i>0 else grid.start
                    path, visited_nodes, frontier_nodes = search(grid, heuristic, algorithm)
                    move_i = 0
                else:
                    grid.start = path[move_i]
                    move_i += 1
                    spawn_wall(grid, 0.02, path)

    pygame.quit()

if __name__ == "__main__":
    main()