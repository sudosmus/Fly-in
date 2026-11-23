from models import Network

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


def rgb(color: str | None) -> tuple[int, int, int]:
    if color is None:
        return DEFAULT
    return COLORS.get(color.lower(), DEFAULT)

def paint(text: str, color: str | None) -> str:
    if color == "rainbow":
        letters: list[str] = []
        for i, ch in enumerate(text):
            color_name = RAINBOW[i % len(RAINBOW)]
            letters.append(paint(ch, color_name))
        return "".join(letters)
    r, g, b = rgb(color)
    return f"\033[38;2;{r};{g};{b}m{text}{RESET}"

def block(text: str, color: str | None) -> str:
    if color == "rainbow":
        color = "violet"
    r, g, b = rgb(color)
    light = r * 0.3 + g * 0.6 + b * 0.1 > 140
    front = "30" if light else "97"
    return f"\033[48;2;{r};{g};{b}m\033[{front}m{text}{RESET}"

class Visualiser:
    
    def __init__(self, network: Network) -> None:
        self.network = network
        
    def color_line(self, line: str) -> str:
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
        
        