import sys

from parser import MapParser, ParseError
from path_finder import Pathfinder
from simulation import Simulation
from visualiser import Visualiser

def main() -> None:

    args = sys.argv[1]
    try:
        network = MapParser().parse(sys.argv[1])
    except FileNotFoundError:
        print(f"Error: file not found: {sys.argv[1]}")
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
    try:
        while not simulation.finished():
            line = simulation.step()
            if color:
                print(view.color_line(line))
            else:
                print(line)
    except RuntimeError as error:
        print(f"Error: {error}")
        sys.exit(1)
    

if __name__ == "__main__":
    main()