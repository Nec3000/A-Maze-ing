import random
from typing import Callable


Maze = list[list[int]]


class MazeGenerator:
    def __init__(self, width: int, height: int,
                 seed: int | None, is_perfect: bool,
                 creation: str, search: str,
                 entry: tuple[int, int], exitt: tuple[int, int]) -> None:
        self._width = width
        self._height = height
        self._gen: random.Random = random.Random(seed)
        self._entry = entry
        self._exit = exitt
        self._creation_selected = creation
        self._search_selected = search
        self._is_perfect = is_perfect
        self._pattern = self.__get_42_cells()
        self.__moves: dict[int, tuple[int, int]] = {
            0: (0, -1),
            1: (1, 0),
            2: (0, 1),
            3: (-1, 0)}
        self._maze: Maze = [[0xf for i in range(height)] for j in range(width)]
        self._creation: dict[str, Callable[[], Maze]] = {
            "dfs": self.__gen_dfs
        }
        self._search: dict[str, Callable[[], str]] = {
            "dfs": self.__search_dfs
        }

    def __get_42_cells(self) -> set[tuple[int, int]]:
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
        return n in self._pattern

    def __get_neighbours(self,
                         actual: tuple[int, int],
                         visited: set[tuple[int, int]],
                         op_cl: int
                         ) -> list[tuple[tuple[int, int], int]]:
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
                    n: tuple[tuple[int, int], int]):
        next_cell = n[0]
        b = n[1]
        self._maze[actual[0]][actual[1]] &= ~(1 << b)
        self._maze[next_cell[0]][next_cell[1]] &= ~(1 << ((b + 2) % 4))

    def __gen_dfs(self):
        stack = [self._entry]
        visited = set()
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

    def __clean_dead_ends(self):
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
                    self.__open_wall((i, j), chosen)

    def __search_dfs(self) -> str:
        directions = {
            0: "N",
            1: "E",
            2: "S",
            3: "W"
        }
        path: list[str] = []
        stack = [self._entry]
        visited = set()
        while stack:
            actual = stack[-1]
            if actual == self._exit:
                return "".join(path)
            visited.add(actual)
            neighbours = self.__get_neighbours(actual, visited, 0)
            if neighbours:
                n = neighbours[0]
                next_cell = n[0]
                path += directions[n[1]]
                stack.append(next_cell)
            else:
                if path:
                    path.pop()
                stack.pop()
        return "".join(path)

    def gen_maze(self) -> Maze:
        self._creation[self._creation_selected]()
        if not self._is_perfect:
            self.__clean_dead_ends()
        return self._maze

    def find_path(self) -> str:
        return self._search[self._search_selected]()

    def __str__(self) -> str:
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


if __name__ == "__main__":
    mG = MazeGenerator(20, 15, None, True, "dfs", "dfs", (1, 2), (10, 12))
    mG.gen_maze()
    print(mG)
