# Mini-Courier Planner
**Course:** Design & Analysis of Algorithms (ETCCDA302)  
**Student:** Ayush Kumar Thakur  
**Roll Number:** 2501410066

## 1. Project overview
Mini-Courier Planner is a prototype that prioritizes parcels, selects a high-value set that fits a vehicle's weight capacity, computes shortest paths between delivery points, and builds an approximate delivery tour.

## 2. Algorithms used
| Requirement | Algorithm | Purpose | Complexity |
|---|---|---|---|
| Parcel prioritization | Merge Sort | Descending priority, then earliest deadline | O(n log n) time, O(n) auxiliary space |
| Packing | 0/1 Knapsack DP | Maximize total parcel value under capacity W | O(nW) time and O(nW) space |
| Shortest paths | Dijkstra + binary heap | Shortest paths from a source | O((V+E) log V) |
| Delivery tour | Nearest Neighbor TSP | Greedy approximate tour visiting all selected destinations | O(k^2) after pairwise distances are known |
| Testing | `time.perf_counter()` | Measure sorting and DP runtime | Depends on tested algorithm |

## 3. Design and assumptions
- Each parcel has an ID, destination, weight, value, priority (larger number means higher priority), and deadline (smaller number means earlier deadline).
- Vehicle capacity is specified in kilograms.
- The DP objective is to maximize total parcel value while respecting capacity. Priority/deadline sorting is reported separately and determines the stable input order.
- The demonstration graph is an undirected, complete weighted graph built from the supplied 2D coordinates. Edge weights are Euclidean (straight-line) distances. This is a transparent stand-in for road-network distances; a real deployment should replace it with road edges and travel costs.
- Selected parcels with the same destination require only one delivery stop.
- The TSP tour starts and ends at `Depot`. Nearest Neighbor is an approximation and is not guaranteed to find the optimal tour.
- If no parcel is selected, the route consists of the depot only and has zero length.

## 4. Project structure
```
Mini_Courier_Planner/
├── mini_courier_planner.py
├── data/
│   ├── parcels.csv
│   └── locations.csv
├── outputs/
│   ├── runtime_benchmark.csv
│   └── runtime_comparison.png
└── README.md
```

## 5. How to run
Requirements: Python 3.9+ and Matplotlib (only needed for the chart).
1. Extract the ZIP file.
2. Open a terminal in the `Mini_Courier_Planner` folder.
3. Run:
   ```bash
   python mini_courier_planner.py
   ```
4. The program prints parcel sorting, selected parcels, shortest distances, and the final delivery route.
5. It then runs benchmarks and saves the CSV and PNG in `outputs/`.

Install Matplotlib if needed:
```bash
python -m pip install matplotlib
```
The planner itself uses only the Python standard library; Matplotlib is optional for chart generation.

## 6. Testing and performance analysis
The benchmark uses parcel counts 20, 50, 100, 200, and 400. Knapsack capacity is held at 100 to isolate the effect of increasing parcel count. Runtime is machine-dependent, so actual values are recorded by running the program rather than hard-coded into the report. The generated chart compares Merge Sort and Knapsack DP.

Expected growth:
- Merge Sort: approximately n log n.
- Knapsack DP: nW; with W fixed at 100, runtime grows approximately linearly with n.
- Dijkstra: efficient for sparse or moderate graphs with a priority queue.
- Nearest Neighbor: quadratic in the number of delivery stops once pairwise shortest distances are available.

## 7. Limitations and future improvements
- Use real road-network data, one-way streets, traffic and time-dependent travel costs.
- Add multiple vehicles, driver shifts, delivery time windows and parcel-size constraints.
- Compare Nearest Neighbor with 2-opt or other TSP heuristics.
- Reduce DP memory with a one-dimensional DP array when the full table is not required for demonstration.
- Add input validation, route maps, and a graphical interface.

## 8. Viva preparation
**Why Merge Sort?** It guarantees O(n log n) time and is stable, which is useful when records have multiple ordering fields.  
**Why Knapsack DP?** It checks include/exclude choices systematically and finds the maximum total value for the given capacity.  
**Why Dijkstra?** All graph edge weights are non-negative, which is the condition required by Dijkstra.  
**Is Nearest Neighbor optimal?** No. It is a greedy approximation that is fast and simple but can produce a non-optimal tour.  
**What does the route length represent?** The sum of shortest-path distances between consecutive stops, including the return to the depot.  
**Why benchmark different input sizes?** To observe how runtime changes as the problem size increases.
