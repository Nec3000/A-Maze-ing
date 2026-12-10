import random

moves = {0: (0, 1), 1: (1, 0), 2: (0, -1), 3: (-1, 0)}
entry = 2, 3
ex = 8, 6
seed = 42
width = 20
height = 15
maze = [[0xf for i in range(width)] for j in range(height)]
gen = random.Random(seed)
stack = [entry]
visited = ()
while stack:
    actual = stack[-1]
    if 1:
        pass
    else:
        stack.pop()
