"""Entry point: read the config, generate and save the maze, then show it."""
import sys

from config_parser import parse_config
from maze_creation import Maze, MazeGenerator, Step, output_maze
from ui.main_interface import Interface


def main() -> None:
    """Run the program; print a clear message and exit 1 on any error."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        sys.exit(1)
    config = parse_config(sys.argv[1])
    if config is None:
        sys.exit(1)
    try:
        gen = MazeGenerator(config.WIDTH, config.HEIGHT, config.SEED,
                            config.PERFECT, config.CREATION, config.SEARCH,
                            config.ENTRY, config.EXIT)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    def new_maze() -> tuple[Maze, str, list[Step]]:
        """Generate a maze, write it to OUTPUT_FILE and return it to the UI.

        The same generator is reused, so R gives a different maze each time
        while a fixed SEED still reproduces the whole sequence.
        """
        maze = gen.gen_maze()
        path = gen.find_path()
        output_maze(maze, config.ENTRY, config.EXIT, path, config.OUTPUT_FILE)
        return maze, path, list(gen.steps)

    try:
        maze, path, steps = new_maze()
    except OSError as e:
        print(f"Error: cannot write {config.OUTPUT_FILE}: {e}")
        sys.exit(1)
    print(gen)
    gen.gen_maze()
    print(gen)
    Interface(800, 600, maze, config.ENTRY, config.EXIT, path, steps,
              new_maze).run_interface()


if __name__ == "__main__":
    main()
