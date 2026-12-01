"""
Mini-Courier Planner
Design & Analysis of Algorithms (ETCCDA302)
Student: Ayush Kumar Thakur | Roll No.: 2501410066

Algorithms:
1. Merge Sort: parcel priority/deadline ordering
2. 0/1 Knapsack (Dynamic Programming): parcel selection under capacity
3. Dijkstra: shortest paths between delivery locations
4. Nearest Neighbor TSP approximation: delivery stop ordering
5. Performance analysis: runtime measurements and chart generation
"""

from __future__ import annotations
import csv
import heapq
import math
import random
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def load_parcels(path: Path) -> List[dict]:
    """Read parcel records from a CSV file."""
    parcels = []
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            parcels.append({
                "parcel_id": row["parcel_id"],
                "destination": row["destination"],
                "weight": int(row["weight"]),
                "value": int(row["value"]),
                "priority": int(row["priority"]),
                "deadline": int(row["deadline"]),
            })
    return parcels


def load_locations(path: Path) -> Dict[str, Tuple[float, float]]:
    """Read named delivery points and their (x, y) map coordinates."""
    locations = {}
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            locations[row["location"]] = (float(row["x"]), float(row["y"]))
    return locations


def merge_sort_parcels(parcels: List[dict]) -> List[dict]:
    """
    Stable Merge Sort.
    Higher priority comes first; for equal priority, earlier deadline comes first.
    Time: O(n log n); auxiliary space: O(n).
    """
    if len(parcels) <= 1:
        return parcels[:]
    middle = len(parcels) // 2
    left = merge_sort_parcels(parcels[:middle])
    right = merge_sort_parcels(parcels[middle:])
    merged, i, j = [], 0, 0

    def key(parcel):
        return (-parcel["priority"], parcel["deadline"], parcel["parcel_id"])

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def knapsack_select(parcels: List[dict], capacity: int) -> Tuple[List[dict], int, List[List[int]]]:
    """
    0/1 Knapsack using a 2D DP table.
    Maximizes total parcel value without exceeding vehicle capacity.
    Each parcel is either selected once or not selected.
    Time: O(nW); space: O(nW), where W is capacity.
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        weight, value = parcels[i - 1]["weight"], parcels[i - 1]["value"]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if weight <= w:
                dp[i][w] = max(dp[i][w], value + dp[i - 1][w - weight])

    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]
    chosen.reverse()
    return chosen, dp[n][capacity], dp


def build_graph(locations: Dict[str, Tuple[float, float]]) -> Dict[str, List[Tuple[str, float]]]:
    """
    Build an undirected weighted graph.
    In this demonstration, straight-line distance between coordinates is used
    as the edge weight. A real road network can replace these edges.
    """
    graph = {name: [] for name in locations}
    names = list(locations)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            ax, ay = locations[a]; bx, by = locations[b]
            distance = math.hypot(ax - bx, ay - by)
            graph[a].append((b, distance))
            graph[b].append((a, distance))
    return graph


def dijkstra(graph: Dict[str, List[Tuple[str, float]]], source: str):
    """
    Dijkstra's shortest-path algorithm using a min-priority queue.
    Returns distance and predecessor dictionaries.
    Time: O((V + E) log V) with an adjacency list and binary heap.
    """
    if source not in graph:
        raise ValueError(f"Unknown source location: {source}")
    distances = {node: math.inf for node in graph}
    previous = {node: None for node in graph}
    distances[source] = 0.0
    queue = [(0.0, source)]
    while queue:
        current_distance, node = heapq.heappop(queue)
        if current_distance != distances[node]:
            continue
        for neighbor, weight in graph[node]:
            candidate = current_distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = node
                heapq.heappush(queue, (candidate, neighbor))
    return distances, previous


def reconstruct_path(previous: dict, source: str, target: str) -> List[str]:
    if source == target:
        return [source]
    path, node = [], target
    while node is not None:
        path.append(node)
        if node == source:
            break
        node = previous[node]
    if not path or path[-1] != source:
        return []
    return list(reversed(path))


def shortest_path_matrix(graph, nodes):
    """Run Dijkstra from each requested node to get pairwise shortest paths."""
    distances, paths = {}, {}
    for source in nodes:
        dist, prev = dijkstra(graph, source)
        for target in nodes:
            distances[(source, target)] = dist[target]
            paths[(source, target)] = reconstruct_path(prev, source, target)
    return distances, paths


def nearest_neighbor_tsp(start: str, stops: List[str], distance_matrix: dict):
    """
    Nearest Neighbor TSP approximation over the selected delivery stops.
    Greedily visits the closest unvisited stop, then returns to the depot.
    Time: O(k^2), where k is the number of stops.
    """
    unvisited = set(stops)
    unvisited.discard(start)
    route, current, total = [start], start, 0.0
    while unvisited:
        next_stop = min(unvisited, key=lambda node: distance_matrix[(current, node)])
        total += distance_matrix[(current, next_stop)]
        route.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop
    if current != start:
        total += distance_matrix[(current, start)]
        route.append(start)
    return route, total


def run_planner(capacity: int = 25, depot: str = "Depot", show_output: bool = True):
    parcels = load_parcels(DATA / "parcels.csv")
    locations = load_locations(DATA / "locations.csv")
    ordered = merge_sort_parcels(parcels)
    selected, total_value, dp = knapsack_select(ordered, capacity)

    graph = build_graph(locations)
    delivery_stops = sorted({p["destination"] for p in selected})
    if depot not in locations:
        raise ValueError(f"Depot '{depot}' is not present in locations.csv")
    if any(stop not in locations for stop in delivery_stops):
        raise ValueError("A parcel destination is missing from locations.csv")

    stops = [depot] + [s for s in delivery_stops if s != depot]
    distance_matrix, paths = shortest_path_matrix(graph, stops)
    route, route_distance = nearest_neighbor_tsp(depot, delivery_stops, distance_matrix)

    result = {
        "ordered_parcels": ordered,
        "selected_parcels": selected,
        "total_weight": sum(p["weight"] for p in selected),
        "total_value": total_value,
        "route": route,
        "route_distance": route_distance,
        "distance_matrix": distance_matrix,
        "paths": paths,
        "graph": graph,
        "dp": dp,
    }
    if show_output:
        print("\n========== MINI-COURIER PLANNER ==========")
        print(f"Vehicle capacity: {capacity} kg")
        print("\n1) PARCEL PRIORITIZATION (Merge Sort)")
        for p in ordered:
            print(f"  {p['parcel_id']}: priority={p['priority']}, deadline={p['deadline']}, "
                  f"weight={p['weight']} kg, value={p['value']}, destination={p['destination']}")
        print("\n2) OPTIMAL PACKING (0/1 Knapsack DP)")
        for p in selected:
            print(f"  SELECT {p['parcel_id']} -> {p['destination']} ({p['weight']} kg, value {p['value']})")
        print(f"Total packed weight: {result['total_weight']} / {capacity} kg")
        print(f"Maximum total value: {total_value}")
        print("\n3) SHORTEST PATHS (Dijkstra)")
        for a in stops:
            for b in stops:
                if a < b:
                    print(f"  {a} -> {b}: {distance_matrix[(a,b)]:.2f} distance units")
        print("\n4) DELIVERY TOUR (Nearest Neighbor TSP Approximation)")
        print("  Route: " + " -> ".join(route))
        print(f"  Total tour length (including return to depot): {route_distance:.2f} distance units")
        print("\nNote: Coordinates and straight-line distances are illustrative, not live road distances.")
    return result


def benchmark():
    """Benchmark the main algorithmic components on increasing input sizes."""
    random.seed(7)
    sizes = [20, 50, 100, 200, 400]
    records = []
    for n in sizes:
        parcels = [{
            "parcel_id": f"P{i:04d}", "destination": "D",
            "weight": random.randint(1, 10), "value": random.randint(10, 100),
            "priority": random.randint(1, 5), "deadline": random.randint(1, 30)
        } for i in range(n)]
        t0 = time.perf_counter()
        merge_sort_parcels(parcels)
        sort_time = time.perf_counter() - t0

        # Keep capacity moderate to make DP measurements reproducible and practical.
        capacity = 100
        t0 = time.perf_counter()
        knapsack_select(parcels, capacity)
        dp_time = time.perf_counter() - t0

        records.append((n, sort_time, dp_time))

    benchmark_path = OUTPUTS / "runtime_benchmark.csv"
    with benchmark_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["number_of_parcels", "merge_sort_seconds", "knapsack_dp_seconds"])
        writer.writerows(records)

    try:
        import matplotlib.pyplot as plt
        plt.figure()
        plt.plot([r[0] for r in records], [r[1] for r in records], marker="o", label="Merge Sort")
        plt.plot([r[0] for r in records], [r[2] for r in records], marker="s", label="Knapsack DP (W=100)")
        plt.xlabel("Number of parcels (n)")
        plt.ylabel("Runtime (seconds)")
        plt.title("Mini-Courier Planner: Runtime Comparison")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(OUTPUTS / "runtime_comparison.png", dpi=160)
        plt.close()
    except ImportError:
        print("matplotlib is not installed; CSV benchmark was saved, chart skipped.")
    print(f"Benchmark data saved to: {benchmark_path}")
    print(f"Runtime chart saved to: {OUTPUTS / 'runtime_comparison.png'}")


if __name__ == "__main__":
    run_planner(capacity=25)
    print("\nRunning performance benchmark...")
    benchmark()
