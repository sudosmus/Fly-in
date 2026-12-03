"""Data classes for the drone network: zones, connections and the map."""
from enum import Enum


class ZoneType(Enum):
    """Type of a zone, which decides if and how drones can enter it."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Zone:
    """A zone of the map with its coordinates, type, color and capacity."""

    def __init__(self, name: str, x: int, y: int,
                 zone_type: ZoneType = ZoneType.NORMAL,
                 color: str | None = None,
                 max_drones: int = 1) -> None:
        """Create a zone.

        Args:
            name: Zone name from the map file.
            x: Horizontal coordinate.
            y: Vertical coordinate.
            zone_type: Normal, blocked, restricted or priority.
            color: Color name used by visualiser, or None.
            max_drones: Zones drone capacity.
        """
        self.name = name
        self.x = x
        self.y = y
        self.zone_type = zone_type
        self.color = color
        self.max_drones = max_drones

    def move_cost(self) -> int:
        """Return the turns needed to enter the zone (restricted: 2)

        Raises:
            ValueError: If the zone is blocked.
        """
        if self.zone_type == ZoneType.BLOCKED:
            raise ValueError(f"Cannot enter the blocked zone {self.name}")
        if self.zone_type == ZoneType.RESTRICTED:
            return 2
        return 1


class Connection:
    """A two way link between two zones with a drone capacity."""

    def __init__(self, a: Zone, b: Zone, max_link_capacity: int = 1) -> None:
        self.a = a
        self.b = b
        self.max_link_capacity = max_link_capacity

    def other_side(self, zone: Zone) -> Zone:
        """Return the zone at the other side of the link.
        Raises:
            ValueError: If the given zone is not part of this link.
        """
        if zone is self.a:
            return self.b
        if zone is self.b:
            return self.a
        raise ValueError(f"{zone.name} is not connected here")


class Network:
    """The whole map: drones, zones, links and the start and end zones."""

    def __init__(self, nb_drones: int, zones: dict[str, Zone],
                 connections: list[Connection],
                 start: Zone,
                 end: Zone) -> None:
        """Store the map and list the links of every zone.
        Args:
            nb_drones: Number of drones starting at the start zone.
            zones: All zones, keyed by name.
            connections: All links between zones.
            start: The start zone.
            end: The end zone.
        """
        self.nb_drones = nb_drones
        self.zones = zones
        self.start = start
        self.end = end
        self.connecteds: dict[str, list[Connection]] = {}
        for name in zones:
            self.connecteds[name] = []
        for con in connections:
            """Each connection goes into the lists of both zones"""
            self.connecteds[con.a.name].append(con)
            self.connecteds[con.b.name].append(con)
