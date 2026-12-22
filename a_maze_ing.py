import sys
from ui.main_interface import Interface
from config_parser import parse_config
from maze_creation import MazeGenerator


def main():
    if len(sys.argv) != 2: 
        sys.exit(1)
    config = parse_config(sys.argv[1])
    if config is None:
        exit(1)
    try:
        MazeGen = MazeGenerator(
            config.WIDTH,
            config.HEIGHT,
            config.SEED,
            config.PERFECT,
            config.CREATION,
            config.SEARCH,
            config.ENTRY,
            config.EXIT
        )
    except ValueError as e:
        print(e)
        exit(1)
# Esto es pa probar, hay que enlazarlo con lo grafico y tal

    def creator(gen_og: MazeGenerator):
        gen = gen_og

        def new_maze():
            return gen.gen_maze(), gen.find_path(), gen.steps
        return new_maze
    new_maze = creator(MazeGen)
    maze, path, steps = new_maze()
    interface = Interface(800, 600, maze, MazeGen._entry, MazeGen._exit, path, steps,
                          new_maze)
    print(MazeGen)
    interface.run_interface()


if __name__ == "__main__":
    main()
