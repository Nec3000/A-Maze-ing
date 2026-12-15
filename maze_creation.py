import random
from typing import Callable


Maze = list[list[int]]


class MazeGenerator:
    def __init__(self, width: int, height: int, seed: int,
                 is_perfect: bool,
                 creation: str, search: str,
                 entry: tuple[int, int], exitt: tuple[int, int]) -> None:
        self._width = width
        self._height = height
        self._seed = seed
        self._entry = entry
        self._exit = exitt
        self._creation_selected = creation
        self._search_selected = search
        self._is_perfect = is_perfect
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

    def __is_42(self, n: tuple[int, int]) -> bool:
        return False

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
        gen = random.Random(self._seed)
        stack = [self._entry]
        visited = set()
        while stack:
            actual = stack[-1]
            visited.add(actual)
            neighbours = self.__get_neighbours(actual, visited, 1)
            if neighbours:
                n = gen.choice(neighbours)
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
                    pass

    def __search_dfs(self) -> str:
        directions = {
            0: "N",
            1: "E",
            2: "S",
            3: "O"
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


if __name__ == "__main__":
    mazeGen = MazeGenerator(
        10, 20, 42, True, "dfs", "dfs", (1, 2), (5, 7))
    maze = mazeGen.gen_maze()
    for linea in maze:
        print(linea)
    print(mazeGen.find_path())
