import random


def get_neighbours(
        maze: list[list[int]],
        actual: tuple[int, int]) -> list[tuple[int, int]]:
    neighbours = []
    for b in range(4):
        if ((maze[actual[0]][actual[1]] >> b) & 1):
            n = actual[0] + moves[b][0], actual[1] + moves[b][1]
            neighbours.append(n)
    return neighbours


def open_wall(actual: tuple[int, int], next_cell: tuple[int, int], maze: list[list[int]]):


moves = {0: (0, 1), 1: (1, 0), 2: (0, -1), 3: (-1, 0)}
entry = 2, 3
ex = 8, 6
seed = 42
width = 20
height = 15
maze = [[0xf for i in range(width)] for j in range(height)]
gen = random.Random(seed)
stack = [entry]
visited = set()
while stack:
    actual = stack[-1]
    visited.add(actual)
    neighbours = get_neighbours(maze, actual)
    if len(neighbours) == 0:
        next_cell = gen.choice(neighbours)
        if next_cell in visited:
            open_wall()
            stack.append(next_cell)
    else:
        stack.pop()
