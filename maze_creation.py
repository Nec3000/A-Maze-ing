import random
from typing import Callable


Maze = list[list[int]]


class MazeGenerator:
    def __init__(self, width: int, height: int, seed: int,
                 is_perfect: bool, creation_selected: str,
                 entry: tuple[int, int], exitt: tuple[int, int]) -> None:
        self._width = width
        self._height = height
        self._seed = seed
        self._entry = entry
        self._exit = exitt
        self._creation_selected = creation_selected
        self._is_perfect = is_perfect
        self.__moves: dict[int, tuple[int, int]] = {
            0: (0, -1),
            1: (1, 0),
            2: (0, 1),
            3: (-1, 0)}
        self._maze: Maze = [[0xf for i in range(width)] for j in range(height)]
        self._creation: dict[str, Callable[[], Maze]] = {
            "dfs": self.__gen_dfs
        }

    def __is_42(self, n: tuple[int, int]) -> bool:
        return False

    def __get_neighbours(self,
                         maze: list[list[int]],
                         actual: tuple[int, int],
                         visited: set[tuple[int, int]]
                         ) -> list[tuple[int, int]]:
        neighbours = []
        for b in range(4):
            if ((maze[actual[0]][actual[1]] >> b) & 1):
                n = (actual[0] + self.__moves[b][0],
                     actual[1] + self.__moves[b][1])
                if (0 <= n[0] < self._height
                        and 0 <= n[1] < self._width
                        and n not in visited
                        and not self.__is_42(n)):
                    neighbours.append(n)
        return neighbours

    def __open_wall(self, actual: tuple[int, int],
                    next_cell: tuple[int, int], maze: list[list[int]]):
        dirr = next_cell[0] - actual[0], next_cell[1] - actual[1]
        for b, move in self.__moves.items():
            if move == dirr:
                break
        # print(next_cell)
        maze[actual[0]][actual[1]] &= ~(1 << b)
        maze[next_cell[0]][next_cell[1]] &= ~(1 << ((b + 2) % 4))

    def __gen_dfs(self):
        gen = random.Random(self._seed)
        stack = [self._entry]
        visited = set()
        while stack:
            actual = stack[-1]
            visited.add(actual)
            neighbours = self.__get_neighbours(self._maze, actual, visited)
            if neighbours:
                next_cell = gen.choice(neighbours)
                if next_cell not in visited:
                    self.__open_wall(actual, next_cell, self._maze)
                    stack.append(next_cell)
            else:
                stack.pop()
        return self._maze

    def gen_maze(self) -> Maze:
        return self._creation[self._creation_selected]()


def clean_dead_ends(maze: list[list[int]]):
    is_perfect = False
    if not is_perfect:
        for i in range(height):
            for j in range(width):
                if maze[i][j].bit_count() == 3:
                    pass
