"""Shortest distances from every zone to the end zone (Dijkstra)."""
from models import Network, ZoneType
import heapq


class Pathfinder:
    """Compute how many turns each zone is away from the end zone."""

    def __init__(self, network: Network) -> None:
        """Store the network to search in."""
        self.network = network

    def distance_to_goal(self) -> dict[str, int]:
        """Run Dijkstra backwards, starting from the end zone.
        The cost of a step is the move cost of the zone being entered,
        so restricted zones count as 2 turns and blocked zones are
        skipped. Zones that cannot reach the end are left out.
        Returns:
            The minimum number of turns to the end, keyed by the zone name.
        """
        end = self.network.end

        best_cost: dict[str, int] = {end.name: 0}
        queue: list[tuple[int, str]] = [(0, end.name)]

        while queue:
            cost, name = heapq.heappop(queue)
            if cost > best_cost[name]:
                continue

            zone = self.network.zones[name]
            for con in self.network.connecteds[name]:
                neighbor = con.other_side(zone)

                if neighbor.zone_type == ZoneType.BLOCKED:
                    continue

                new_cost = cost + zone.move_cost()
                old_cost = best_cost.get(neighbor.name)

                if old_cost is None or new_cost < old_cost:
                    best_cost[neighbor.name] = new_cost
                    heapq.heappush(queue, (new_cost, neighbor.name))

        return best_cost
