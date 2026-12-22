"""Reusable maze generator (DFS / Prim) with a shortest-path solver.

A maze is a table ``maze[x][y]`` of 4-bit values where a set bit means a
closed wall: bit 0 = North, 1 = East, 2 = South, 3 = West.
"""
import random
from collections import deque
from typing import Callable


Maze = list[list[int]]
Step = tuple[tuple[int, int], tuple[int, int], int]
DIRECTIONS = {0: "N", 1: "E", 2: "S", 3: "W"}
HEX = "0123456789ABCDEF"


class MazeGenerator:
    """Generate a maze, perfect or not, with an optional "42" pattern.

    Example::

        gen = MazeGenerator(20, 15, 42, True, "dfs", "bfs", (0, 0), (19, 14))
        maze = gen.gen_maze()      # maze[x][y] -> wall bits
        path = gen.find_path()     # "EESW..." from entry to exit
    """

    def __init__(self, width: int, height: int,
                 seed: int | None, is_perfect: bool,
                 creation: str, search: str,
                 entry: tuple[int, int], exitt: tuple[int, int]) -> None:
        """Store the settings; raise ValueError if entry/exit is in the 42."""
        self._width = width
        self._height = height
        self._seed = seed
        self._gen: random.Random = random.Random(seed)
        self._entry = entry
        self._exit = exitt
        self._creation_selected = creation
        self._search_selected = search
        self._is_perfect = is_perfect
        self._pattern = self.__get_42_cells()
        if entry in self._pattern:
            raise ValueError(
                "Entry can't be in 42 pattern")
        if exitt in self._pattern:
            raise ValueError(
                "Exit can't be in 42 pattern")
        self.__moves: dict[int, tuple[int, int]] = {
            0: (0, -1),
            1: (1, 0),
            2: (0, 1),
            3: (-1, 0)}
        self._maze: Maze = [[0xf for j in range(height)] for i in range(width)]
        # Walls opened, in order: the interface replays them to animate
        self.steps: list[Step] = []
        self._creation: dict[str, Callable[[], Maze]] = {
            "dfs": self.__gen_dfs,
            "prim": self.__gen_prim
        }
        self._search: dict[str, Callable[[], str]] = {
            "dfs": self.__search_dfs,
            "bfs": self.__search_bfs
        }

    def __get_42_cells(self) -> set[tuple[int, int]]:
        """Cells of the centred "42" (empty set if the maze is too small)."""
        if self._width < 11 or self._height < 9:
            print("Maze too little for 42 pattern")
            return set()
        pattern = ["f...fff",
                   "f.....f",
                   "fff.fff",
                   "..f.f..",
                   "..f.fff"]
        in_pattern = set()
        p_cols = len(pattern[0])
        p_rows = len(pattern)
        ox = (self._width - p_cols) // 2
        oy = (self._height - p_rows) // 2
        for j in range(p_cols):
            for i in range(p_rows):
                if pattern[i][j] == "f":
                    in_pattern.add((ox + j, oy + i))
        return in_pattern

    def __is_42(self, n: tuple[int, int]) -> bool:
        """Return True if the cell belongs to the "42" pattern."""
        return n in self._pattern

    def __get_neighbours(self,
                         actual: tuple[int, int],
                         visited: set[tuple[int, int]],
                         op_cl: int
                         ) -> list[tuple[tuple[int, int], int]]:
        """Unvisited neighbours behind a wall: closed if op_cl=1, open if 0.

        Returns (cell, bit) pairs. Closed walls are used to carve, open
        walls to walk when solving.
        """
        neighbours = []
        for b in range(4):
            if ((self._maze[actual[0]][actual[1]] >> b) & 1) == op_cl:
                n = (actual[0] + self.__moves[b][0],
                     actual[1] + self.__moves[b][1])
                if (0 <= n[0] < self._width
                        and 0 <= n[1] < self._height
                        and n not in visited
                        and (not op_cl or not self.__is_42(n))):
                    neighbours.append((n, b))
        return neighbours

    def __open_wall(self, actual: tuple[int, int],
                    n: tuple[tuple[int, int], int]) -> None:
        """Open the wall on both sides, so neighbours stay coherent."""
        next_cell = n[0]
        b = n[1]
        self.steps.append((actual, next_cell, b))
        self._maze[actual[0]][actual[1]] &= ~(1 << b)
        self._maze[next_cell[0]][next_cell[1]] &= ~(1 << ((b + 2) % 4))

    def __gen_prim(self) -> Maze:
        """Randomised Prim: grow from the entry by random frontier walls."""
        visited: set[tuple[int, int]] = {self._entry}
        frontier = [
            (self._entry, n)
            for n in self.__get_neighbours(self._entry, visited, 1)
        ]

        while frontier:
            idx = self._gen.randrange(len(frontier))
            actual, n = frontier.pop(idx)
            next_cell = n[0]

            if next_cell not in visited:
                visited.add(next_cell)
                self.__open_wall(actual, n)
                for nb in self.__get_neighbours(next_cell, visited, 1):
                    frontier.append((next_cell, nb))

        return self._maze

    def __gen_dfs(self) -> Maze:
        """Recursive backtracker: carve randomly, step back at dead ends."""
        stack = [self._entry]
        visited: set[tuple[int, int]] = set()
        while stack:
            actual = stack[-1]
            visited.add(actual)
            neighbours = self.__get_neighbours(actual, visited, 1)
            if neighbours:
                n = self._gen.choice(neighbours)
                if n[0] not in visited:
                    self.__open_wall(actual, n)
                    stack.append(n[0])
            else:
                stack.pop()
        return self._maze

    def __clean_dead_ends(self) -> None:
        """Open one wall of each dead end, which creates loops."""
        for j in range(self._height):
            for i in range(self._width):
                if self._maze[i][j].bit_count() == 3:
                    neighbours = self.__get_neighbours((i, j), set(), 1)
                    dead_ends = [
                        n for n in neighbours
                        if self._maze[n[0][0]][n[0][1]].bit_count() == 3
                    ]
                    if dead_ends:
                        chosen = self._gen.choice(dead_ends)
                    elif neighbours:
                        chosen = self._gen.choice(neighbours)
                    else:
                        continue
                    self.__open_wall((i, j), chosen)

    def __search_dfs(self) -> str:
        """Depth-first search: finds a path, not always the shortest."""
        path: list[str] = []
        stack = [self._entry]
        visited: set[tuple[int, int]] = set()
        while stack:
            actual = stack[-1]
            if actual == self._exit:
                return "".join(path)
            visited.add(actual)
            neighbours = self.__get_neighbours(actual, visited, 0)
            if neighbours:
                n = neighbours[0]
                next_cell = n[0]
                path += DIRECTIONS[n[1]]
                stack.append(next_cell)
            else:
                if path:
                    path.pop()
                stack.pop()
        return "".join(path)

    def __search_bfs(self) -> str:
        """Breadth-first search: always returns the shortest path."""
        queue: deque[tuple[tuple[int, int], str]] = deque([(self._entry, "")])
        visited: set[tuple[int, int]] = {self._entry}
        while queue:
            actual, path = queue.popleft()
            if actual == self._exit:
                return path
            for next_cell, b in self.__get_neighbours(actual, visited, 0):
                visited.add(next_cell)
                queue.append((next_cell, path + DIRECTIONS[b]))
        return ""

    def gen_maze(self) -> Maze:
        """Generate a new maze (callable again: it starts from scratch)."""
        self._maze = [[0xf] * self._height for _ in range(self._width)]
        self._gen = random.Random(self._seed)
        self.steps = []
        self._creation[self._creation_selected]()
        if not self._is_perfect:
            self.__clean_dead_ends()
        return self._maze

    def find_path(self) -> str:
        """Return the path from entry to exit as N/E/S/W letters."""
        return self._search[self._search_selected]()

    def __str__(self) -> str:
        """ASCII drawing of the maze (E = entry, S = exit, ### = 42)."""
        lines: list[str] = []
        for y in range(self._height):
            top = ""
            mid = ""
            for x in range(self._width):
                cell = self._maze[x][y]
                top += "+---" if (cell & 1) else "+   "
                wall_w = "|" if (cell & 8) else " "

                if (x, y) == self._entry:
                    body = " E "
                elif (x, y) == self._exit:
                    body = " S "
                elif cell == 0xf:
                    body = "###"
                else:
                    body = "   "

                mid += wall_w + body

            lines.append(top + "+")
            lines.append(mid + ("|" if (
                self._maze[self._width - 1][y] & 2) else " "))

        bottom = "".join(
            "+---" if (self._maze[x][self._height - 1] & 4) else "+   "
            for x in range(self._width)
        )
        lines.append(bottom + "+")
        return "\n".join(lines)


def output_maze(maze: Maze, entry: tuple[int, int], exit_pos: tuple[int, int],
                solution: str, filename: str) -> None:
    """Write the maze in the subject format: hex rows, blank line, footer."""
    with open(filename, "w") as f:
        for y in range(len(maze[0])):
            f.write("".join(HEX[column[y]] for column in maze) + "\n")
        f.write(f"\n{entry[0]},{entry[1]}\n{exit_pos[0]},{exit_pos[1]}\n")
        f.write(solution + "\n")


if __name__ == "__main__":
    demo = MazeGenerator(20, 15, 42, False, "dfs", "bfs", (1, 2), (10, 12))
    demo.gen_maze()
    print(demo)
    print(demo.find_path())
