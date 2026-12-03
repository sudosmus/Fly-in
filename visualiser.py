"""Colored terminal output and grid view of the simulation."""
from models import Network, Zone, ZoneType
from simulation import Drone

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

COLORS: dict[str, tuple[int, int, int]] = {
    "black": (110, 90, 160),
    "blue": (110, 140, 255),
    "brown": (185, 125, 150),
    "crimson": (255, 50, 175),
    "cyan": (0, 240, 255),
    "darkred": (205, 40, 90),
    "gold": (255, 205, 120),
    "gray": (130, 120, 160),
    "green": (80, 230, 180),
    "lime": (185, 255, 150),
    "magenta": (240, 90, 255),
    "maroon": (150, 60, 145),
    "orange": (255, 150, 120),
    "purple": (160, 90, 255),
    "red": (255, 80, 100),
    "violet": (200, 160, 255),
    "yellow": (255, 240, 150),
}

RAINBOW = ["crimson", "orange", "gold", "green", "cyan", "purple"]
DEFAULT = (190, 180, 220)
CELL = 5


def rgb(color: str | None) -> tuple[int, int, int]:
    """Return the RGB value of a color name, or DEFAULT if unknown."""
    if color is None:
        return DEFAULT
    return COLORS.get(color.lower(), DEFAULT)


def paint(text: str, color: str | None) -> str:
    """Color the text with a zone color, using ANSI escape codes.
    For "rainbow", each letter gets the next color of RAINBOW.
    Args:
        text: The text to color.
        color: The color name from the map, or None.
    Returns:
        The text wrapped in color codes, followed by RESET.
    """
    if color == "rainbow":
        letters: list[str] = []
        for i, ch in enumerate(text):
            color_name = RAINBOW[i % len(RAINBOW)]
            letters.append(paint(ch, color_name))
        return "".join(letters)
    r, g, b = rgb(color)
    return f"\033[38;2;{r};{g};{b}m{text}{RESET}"


def block(text: str, color: str | None) -> str:
    """Put the text on a colored background, like a box.
    The text is black on light colors and white on dark ones, so it
    stays readable.
    Args:
        text: The text inside the box.
        color: Color name from the map, or None.
    Returns:
        The text with background and text color codes, then RESET.
    """
    if color == "rainbow":
        color = "violet"
    r, g, b = rgb(color)
    light = r * 0.3 + g * 0.6 + b * 0.1 > 140
    front = "30" if light else "97"
    return f"\033[48;2;{r};{g};{b}m\033[{front}m{text}{RESET}"


class Visualiser:
    """Draw the simulation in the terminal with the map colors."""

    def __init__(self, network: Network) -> None:
        """Store the network and map each (x, y) to its zone."""
        self.network = network
        zones = network.zones.values()
        self.min_x = min(z.x for z in zones)
        self.max_x = max(z.x for z in zones)
        self.min_y = min(z.y for z in zones)
        self.max_y = max(z.y for z in zones)
        self.grid: dict[tuple[int, int], Zone] = {}
        for zone in zones:
            self.grid[(zone.x, zone.y)] = zone

    def color_line(self, line: str) -> str:
        """Color an output line: each zone name gets its zone color.
        Moves toward a restricted zone are showed dimmed.
        """
        parts: list[str] = []
        for move in line.split():
            drone, place = move.split("-", 1)
            zone = self.network.zones.get(place)
            if zone is not None:
                place_text = paint(place, zone.color)
            else:
                place_text = DIM + place + RESET
            parts.append(BOLD + drone + RESET + "-" + place_text)
        return " ".join(parts)

    def board(self, turn: int, drones: list[Drone]) -> str:
        """Draw the map grid with the number of drones in each zone.
        Args:
            turn: Turn number shown in the tittle.
            drones: All drones of the simulation.
        Returns:
            The grid rows and a status line, joined with new lines.
        """
        count: dict[str, int] = {name: 0 for name in self.network.zones}
        flying: list[str] = []
        delivered = 0
        for drone in drones:
            if drone.delivered:
                delivered += 1
            elif drone.flying_to is not None:
                target = drone.flying_to
                flying.append(f"D{drone.drone_id}->"
                              + paint(target.name, target.color))
            else:
                count[drone.zone.name] += 1
        count[self.network.end.name] = delivered

        rows = [f"---turn {turn}"]
        for y in range(self.min_y, self.max_y + 1):
            if y > self.min_y:
                rows.append("")
            cells: list[str] = []
            for x in range(self.min_x, self.max_x + 1):
                zone = self.grid.get((x, y))
                if zone is None:
                    cells.append(" " * CELL)
                else:
                    cells.append(self._cell(zone, count[zone.name]))
            rows.append("".join(cells))
        status = f"delivered {delivered}/{self.network.nb_drones}"
        if flying:
            status += "  in flight: " + " ".join(flying)
        rows.append(status)
        return "\n".join(rows)

    def _cell(self, zone: Zone, drones: int) -> str:
        """Return one grid box with the zone mark and drone count.
        Marks: S start, E end, x blocked, r restricted.
        """
        if zone is self.network.start:
            mark = "S"
        elif zone is self.network.end:
            mark = "E"
        elif zone.zone_type == ZoneType.BLOCKED:
            mark = "x"
        elif zone.zone_type == ZoneType.RESTRICTED:
            mark = "r"
        else:
            mark = ""
        if drones:
            text = f"{mark}{drones}"
        else:
            text = mark or "."
        color = zone.color
        return block(text.center(CELL - 1), color) + " "
