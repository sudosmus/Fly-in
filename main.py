"""Entry point: parse a map, run the simulation and print each turn."""
import sys

from parser import MapParser, ParseError
from path_finder import Pathfinder
from simulation import Simulation
from visualiser import Visualiser

USAGE = "Usage: python3 main.py [--visual] <map_file>"


def main() -> None:
    """Read the arguments, run the simulation and print the moves.
    Usage: python3 main.py [--visual] <mao_file>. With --visual, the
    map grid is printed after every turn. Every error is printed as a
    message and the program exits with status 1, without a traceback.
    """
    args = sys.argv[1:]
    visual = "--visual" in args
    files = [arg for arg in args if not arg.startswith("--")]
    unknown = [arg for arg in args
               if arg.startswith("--") and arg != "--visual"]
    if len(files) != 1 or unknown:
        print(USAGE)
        sys.exit(1)
    map_file = files[0]

    try:
        network = MapParser().parse(map_file)
    except FileNotFoundError:
        print(f"Error: file not found: {map_file}")
        sys.exit(1)
    except IsADirectoryError:
        print(f"Error: not a file: {map_file}")
        sys.exit(1)
    except OSError as error:
        print(f"Error: cannot read {map_file}: {error.strerror}")
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"Error: {map_file} is not a text file")
        sys.exit(1)
    except ParseError as error:
        print(f"Error: {error}")
        sys.exit(1)
    distances = Pathfinder(network).distance_to_goal()
    if network.start.name not in distances:
        print("Error: no path found")
        sys.exit(1)

    simulation = Simulation(network)
    view = Visualiser(network)
    color = sys.stdout.isatty()
    turn = 0
    if visual:
        print(view.board(turn, simulation.drones) + "\n")
    try:
        while not simulation.finished():
            line = simulation.step()
            turn += 1
            if visual:
                print(view.board(turn, simulation.drones))
            if color:
                print(view.color_line(line))
            else:
                print(line)
    except RuntimeError as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
