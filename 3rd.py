import tkinter as tk
from tkinter import ttk, messagebox
import time, heapq, math

# === PATHFINDING VISUALIZER (DAA Mini Project) ===

ROWS, COLS = 20, 40
CELL_SIZE = 25
SPEED = 0.02

class PathfindingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pathfinding Visualizer (BFS / DFS / Dijkstra / A*)")
        self.root.resizable(False, False)

        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.start = None
        self.end = None
        self.running = False

        # === UI SETUP ===
        top_frame = tk.Frame(root)
        top_frame.pack(pady=5)

        self.algorithm = tk.StringVar(value="BFS")
        ttk.Label(top_frame, text="Select Algorithm: ").pack(side=tk.LEFT)
        ttk.Combobox(top_frame, textvariable=self.algorithm,
                     values=["BFS", "DFS", "Dijkstra", "A*"], width=10).pack(side=tk.LEFT, padx=5)

        ttk.Button(top_frame, text="Start", command=self.start_search).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Clear", command=self.clear_grid).pack(side=tk.LEFT, padx=5)

        # === CANVAS ===
        self.canvas = tk.Canvas(root, width=COLS*CELL_SIZE, height=ROWS*CELL_SIZE, bg="white")
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.handle_click)
        self.draw_grid()

    # === Draw Grid Lines ===
    def draw_grid(self):
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c*CELL_SIZE, r*CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
                color = "white"
                if self.grid[r][c] == 1: color = "black"  # obstacle
                elif self.grid[r][c] == "S": color = "green"
                elif self.grid[r][c] == "E": color = "red"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")

    # === Handle Mouse Clicks ===
    def handle_click(self, event):
        if self.running: return
        c, r = event.x // CELL_SIZE, event.y // CELL_SIZE
        if r >= ROWS or c >= COLS: return

        if not self.start:
            self.grid[r][c] = "S"
            self.start = (r, c)
        elif not self.end and (r, c) != self.start:
            self.grid[r][c] = "E"
            self.end = (r, c)
        elif (r, c) not in [self.start, self.end]:
            self.grid[r][c] = 1 - self.grid[r][c]  # toggle wall
        self.draw_grid()

    # === Visualization Update ===
    def update_cell(self, r, c, color):
        x1, y1 = c*CELL_SIZE, r*CELL_SIZE
        x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")
        self.root.update()
        time.sleep(SPEED)

    # === Clear Grid ===
    def clear_grid(self):
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.start = self.end = None
        self.running = False
        self.draw_grid()

    # === BFS Algorithm ===
    def bfs(self):
        from collections import deque
        q = deque([self.start])
        parent = {self.start: None}
        while q:
            r, c = q.popleft()
            if (r, c) == self.end:
                return parent
            for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] not in [1, "S"]:
                    if (nr, nc) not in parent:
                        parent[(nr, nc)] = (r, c)
                        q.append((nr, nc))
                        if (nr, nc) != self.end:
                            self.update_cell(nr, nc, "yellow")
        return None

    # === DFS Algorithm ===
    def dfs(self):
        stack = [self.start]
        parent = {self.start: None}
        while stack:
            r, c = stack.pop()
            if (r, c) == self.end:
                return parent
            for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] not in [1, "S"]:
                    if (nr, nc) not in parent:
                        parent[(nr, nc)] = (r, c)
                        stack.append((nr, nc))
                        if (nr, nc) != self.end:
                            self.update_cell(nr, nc, "yellow")
        return None

    # === Dijkstra Algorithm ===
    def dijkstra(self):
        dist = {self.start: 0}
        pq = [(0, self.start)]
        parent = {self.start: None}
        while pq:
            d, (r, c) = heapq.heappop(pq)
            if (r, c) == self.end:
                return parent
            for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] != 1:
                    new_d = d + 1
                    if (nr, nc) not in dist or new_d < dist[(nr, nc)]:
                        dist[(nr, nc)] = new_d
                        parent[(nr, nc)] = (r, c)
                        heapq.heappush(pq, (new_d, (nr, nc)))
                        if (nr, nc) != self.end:
                            self.update_cell(nr, nc, "yellow")
        return None

    # === A* Algorithm ===
    def astar(self):
        def heuristic(a, b):
            return abs(a[0]-b[0]) + abs(a[1]-b[1])
        g = {self.start: 0}
        f = {self.start: heuristic(self.start, self.end)}
        pq = [(f[self.start], self.start)]
        parent = {self.start: None}
        while pq:
            _, current = heapq.heappop(pq)
            if current == self.end:
                return parent
            for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                nr, nc = current[0]+dr, current[1]+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] != 1:
                    temp_g = g[current] + 1
                    if (nr, nc) not in g or temp_g < g[(nr, nc)]:
                        g[(nr, nc)] = temp_g
                        f[(nr, nc)] = temp_g + heuristic((nr, nc), self.end)
                        heapq.heappush(pq, (f[(nr, nc)], (nr, nc)))
                        parent[(nr, nc)] = current
                        if (nr, nc) != self.end:
                            self.update_cell(nr, nc, "yellow")
        return None

    # === Draw Final Path ===
    def reconstruct_path(self, parent):
        node = self.end
        while parent[node]:
            node = parent[node]
            if node != self.start:
                self.update_cell(node[0], node[1], "lime")

    # === Start Algorithm ===
    def start_search(self):
        if not self.start or not self.end:
            messagebox.showwarning("Warning", "Set both Start and End points!")
            return
        self.running = True
        algo = self.algorithm.get()
        start_time = time.time()

        if algo == "BFS":
            parent = self.bfs()
        elif algo == "DFS":
            parent = self.dfs()
        elif algo == "Dijkstra":
            parent = self.dijkstra()
        elif algo == "A*":
            parent = self.astar()
        else:
            parent = None

        end_time = time.time()
        if parent:
            self.reconstruct_path(parent)
            messagebox.showinfo("Path Found",
                                f"{algo} completed!\nTime: {end_time - start_time:.3f} sec")
        else:
            messagebox.showerror("No Path", "No path found!")
        self.running = False


# === MAIN ===
if __name__ == "__main__":
    root = tk.Tk()
    app = PathfindingApp(root)
    root.mainloop()
