import random


def is_42(n: tuple[int, int]) -> bool:
    return False


def get_neighbours(
        maze: list[list[int]],
        actual: tuple[int, int],
        visited: set[tuple[int, int]]) -> list[tuple[int, int]]:
    neighbours = []
    for b in range(4):
        if ((maze[actual[0]][actual[1]] >> b) & 1):
            n = actual[0] + moves[b][0], actual[1] + moves[b][1]
            if (0 <= n[0] < height
                    and 0 <= n[1] < width
                    and n not in visited
                    and not is_42(n)):
                neighbours.append(n)
    return neighbours


def open_wall(actual: tuple[int, int],
              next_cell: tuple[int, int], maze: list[list[int]]):
    dirr = next_cell[0] - actual[0], next_cell[1] - actual[1]
    for b, move in moves.items():
        if move == dirr:
            break
    # print(next_cell)
    maze[actual[0]][actual[1]] &= ~(1 << b)
    maze[next_cell[0]][next_cell[1]] &= ~(1 << ((b + 2) % 4))


moves: dict[int, tuple[int, int]] = {0: (0, 1),
                                     1: (1, 0),
                                     2: (0, -1),
                                     3: (-1, 0)}
entry = 2, 3
ex = 8, 6
seed = 42
width = 10
height = 10
maze = [[0xf for i in range(width)] for j in range(height)]
gen = random.Random(seed)
stack = [entry]
visited = set()
while stack:
    actual = stack[-1]
    visited.add(actual)
    neighbours = get_neighbours(maze, actual, visited)
    if neighbours:
        next_cell = gen.choice(neighbours)
        if next_cell not in visited:
            open_wall(actual, next_cell, maze)
            stack.append(next_cell)
    else:
        stack.pop()
for linea in maze:
    print(linea)


def clean_dead_ends(maze: list[list[int]]):
    is_perfect = False
    if not is_perfect:
        for i in range(width):
            for j in range(height):
                if maze[i][j].bit_count == 3:
                    pass
