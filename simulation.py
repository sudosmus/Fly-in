"""Turn by turn simulation that moves the drones to the end zone"""
from models import Zone, Connection, Network, ZoneType
from path_finder import Pathfinder


class Drone:
    """One drone and where it is.
    While a drone flies to a restricted zone, zone is the zone it left
    and flying_to is where it will land next turn.
    """

    def __init__(self, drone_id: int, zone: Zone) -> None:
        """Create a drone standing in the given zone."""
        self.drone_id = drone_id
        self.zone = zone
        self.flying_to: Zone | None = None
        self.delivered = False


class Simulation:
    """Move all drones from the start to the end zone, one turn at a time."""

    def __init__(self, network: Network) -> None:
        """occupancy counts the drones in each zone, including the drones that
        are still flying to a restricted zone (their place is reserved).
        """
        self.network = network
        self.distances = Pathfinder(network).distance_to_goal()
        self.drones = [Drone(i, network.start)
                       for i in range(1, network.nb_drones + 1)]
        self.occupancy: dict[str, int] = {name: 0 for name in network.zones}
        self.occupancy[network.start.name] = network.nb_drones

    def finished(self) -> bool:
        """Return True when every drone has been delivered."""
        return all(drone.delivered for drone in self.drones)

    def step(self) -> str:
        """Play one turn and return its output line.
        Raises:
            RunTimeError: If no drone can move.
        """
        moves = self._play_turn()
        if not moves:
            raise RuntimeError("drones cannot move")
        return " ".join(moves)

    def run(self) -> list[str]:
        """Play every turn until all drones are delivered."""
        lines: list[str] = []
        while not self.finished():
            lines.append(self.step())
        return lines

    def _play_turn(self) -> list[str]:
        """Move the drones for one turn.
        First, drones flying to a restricted zone land. Then the drones
        on the ground move, closest to the end first, so a zone emptied
        this turn can be used by the next drone in the same turn.
        Returns:
            The moves of this turn, like 'D1-roof1'.
        """
        moves: list[str] = []
        link_used: dict[frozenset[str], int] = {}
        landed: set[int] = set()
        for drone in self.drones:
            if drone.flying_to is not None:
                drone.zone = drone.flying_to
                drone.flying_to = None
                landed.add(drone.drone_id)
                moves.append(f"D{drone.drone_id}-{drone.zone.name}")
                if drone.zone is self.network.end:
                    drone.delivered = True
        ground = [d for d in self.drones
                  if not d.delivered and d.flying_to is None
                  and d.drone_id not in landed]
        ground.sort(key=lambda d: (self.distances[d.zone.name], d.drone_id))
        for drone in ground:
            choice = self._choose_next(drone, link_used)
            if choice is None:
                continue
            target, link = choice
            self.occupancy[drone.zone.name] -= 1
            self.occupancy[target.name] += 1
            key = frozenset({link.a.name, link.b.name})
            link_used[key] = link_used.get(key, 0) + 1

            if target.zone_type == ZoneType.RESTRICTED:
                drone.flying_to = target
                moves.append(f"D{drone.drone_id}-{link.a.name}-{link.b.name}")
            else:
                drone.zone = target
                moves.append(f"D{drone.drone_id}-{target.name}")
                if target is self.network.end:
                    drone.delivered = True
        return moves

    def _choose_next(self, drone: Drone,
                     link_used: dict[frozenset[str], int]
                     ) -> tuple[Zone, Connection] | None:
        """Pick the best free neighbor closer to the end, or None to wait.
        Neighbors are sorted by turns to the end, then priority zones
        first, then by name. A neighbor is skipped if its link or the
        zone itself is full.
        Args:
            drone: The drone that wants to move.
            link_used: How many drones already use each link this turn.
        Returns:
            The zone to move to move to and the link to use, or None.
        """
        here = self.distances[drone.zone.name]
        options: list[tuple[int, int, str, Zone, Connection]] = []
        for link in self.network.connecteds[drone.zone.name]:
            neighbor = link.other_side(drone.zone)
            if neighbor.zone_type == ZoneType.BLOCKED:
                continue
            if neighbor.name not in self.distances:
                continue
            if self.distances[neighbor.name] >= here:
                continue
            total = neighbor.move_cost() + self.distances[neighbor.name]
            not_priority = 0 if neighbor.zone_type == ZoneType.PRIORITY else 1
            options.append((total, not_priority, neighbor.name,
                            neighbor, link))

        for _, _, _, neighbor, link in sorted(options):
            key = frozenset({link.a.name, link.b.name})
            if link_used.get(key, 0) >= link.max_link_capacity:
                continue
            if neighbor.zone_type == ZoneType.RESTRICTED:
                if not self._has_room_on_landing(neighbor):
                    continue
            elif not self._has_room(neighbor):
                continue
            return neighbor, link
        return None

    def _has_room(self, zone: Zone) -> bool:
        """Return True if zone can take one more drone now"""
        if zone is self.network.start or zone is self.network.end:
            return True
        return self.occupancy[zone.name] < zone.max_drones

    def _has_room_on_landing(self, zone: Zone) -> bool:
        """Return True if a drone leaving now can land in zone next turn."""
        if zone is self.network.end:
            return True
        taken = self.occupancy[zone.name] - self._sure_to_leave(zone)
        return taken < zone.max_drones

    def _sure_to_leave(self, zone: Zone) -> int:
        """Count the drones in zone that reach the end next turn"""
        for link in self.network.connecteds[zone.name]:
            if link.other_side(zone) is self.network.end:
                inside = 0
                for drone in self.drones:
                    if (not drone.delivered and drone.flying_to is None
                            and drone.zone is zone):
                        inside += 1
                return min(inside, link.max_link_capacity)
        return 0
