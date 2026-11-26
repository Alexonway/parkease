"""
Dijkstra's Shortest Path Algorithm for Multi-Level Smart Parking Navigation.
Models the in-garage physical layout as a Directed Weighted Graph G = (V, E)
and executes Dijkstra's Algorithm using a Min-Heap Priority Queue.
Complexity: O((V + E) log V) time, O(V + E) space.
"""

import heapq
from decimal import Decimal


class GarageGraph:
    """
    Weighted Directed Graph representing an in-garage parking facility layout:
    - Vertices (V): Entrance barriers, aisle junctions, ramps, elevator lobbies, and parking bays.
    - Edges (E): Driveway lanes and multi-deck ramps connecting vertices.
    - Weights (w): Physical driving distance in meters (or time cost with congestion factor).
    """

    def __init__(self):
        self.adjacency_list = {}
        self.node_metadata = {}

    def add_node(self, node_id, label, node_type="junction", floor=1, x=0, y=0):
        """Registers a node with visual coordinates and floor metadata."""
        if node_id not in self.adjacency_list:
            self.adjacency_list[node_id] = []
        self.node_metadata[node_id] = {
            "id": node_id,
            "label": label,
            "type": node_type,  # 'gate', 'junction', 'ramp', 'slot', 'ev', 'elevator', 'exit'
            "floor": floor,
            "x": x,
            "y": y,
        }

    def add_edge(self, u, v, weight, direction="two_way", lane_name=""):
        """Adds a weighted directed edge between u and v."""
        if u not in self.adjacency_list:
            self.adjacency_list[u] = []
        if v not in self.adjacency_list:
            self.adjacency_list[v] = []

        self.adjacency_list[u].append({
            "target": v,
            "weight": weight,
            "lane_name": lane_name,
        })

        if direction == "two_way":
            self.adjacency_list[v].append({
                "target": u,
                "weight": weight,
                "lane_name": lane_name,
            })


def build_facility_graph(facility=None):
    """
    Constructs a rich, realistic multi-deck garage graph for pathfinding.
    If a facility instance is provided, dynamically aligns slots with real database bays.
    """
    g = GarageGraph()

    # --- LEVEL 1: GROUND DECK (P1) ---
    # Entry Barriers & Gate Nodes
    g.add_node("GATE_1", "Main Entry Gate 1 (Barrier A)", "gate", floor=1, x=50, y=280)
    g.add_node("GATE_2", "VIP & EV Express Gate 2", "gate", floor=1, x=50, y=140)

    # Key Intersections on Ground Floor
    g.add_node("JUNC_A", "Junction A (Main Concourse)", "junction", floor=1, x=180, y=280)
    g.add_node("JUNC_B", "Junction B (EV & Fast Lane)", "junction", floor=1, x=180, y=140)
    g.add_node("JUNC_CENTRAL", "Central Crossway Hub", "junction", floor=1, x=340, y=210)
    g.add_node("ELEVATOR_P1", "Ground Elevator & Lobby", "elevator", floor=1, x=340, y=80)

    # Level 1 Multi-Deck Ramps
    g.add_node("RAMP_P1_P2", "Up-Ramp to Level P2 (Upper Deck)", "ramp", floor=1, x=500, y=140)

    # Level 1 Ground Parking Bays
    g.add_node("A-01", "Bay A-01 (Standard Sedan)", "slot", floor=1, x=220, y=360)
    g.add_node("A-02", "Bay A-02 (Standard Sedan)", "slot", floor=1, x=300, y=360)
    g.add_node("A-03", "Bay A-03 (Standard Sedan)", "slot", floor=1, x=380, y=360)
    g.add_node("A-04", "Bay A-04 (Accessible Bay)", "slot", floor=1, x=460, y=360)
    g.add_node("EV_HUB_1", "Bay A-05 (60kW CCS2 Fast EV Charger)", "ev", floor=1, x=220, y=60)
    g.add_node("EV_HUB_2", "Bay A-06 (22kW Type-2 AC EV)", "ev", floor=1, x=300, y=60)
    g.add_node("A-07", "Bay A-07 (SUV Family Stall)", "slot", floor=1, x=460, y=60)
    g.add_node("A-08", "Bay A-08 (Premium Covered)", "slot", floor=1, x=540, y=60)

    # Level 1 Ground Exits
    g.add_node("EXIT_GATE_1", "Exit Barrier Gate East", "exit", floor=1, x=650, y=280)

    # --- LEVEL 2: UPPER DECK (P2) ---
    g.add_node("RAMP_LANDING_P2", "Ramp Landing Level P2", "ramp", floor=2, x=500, y=210)
    g.add_node("JUNC_P2_WEST", "Junction P2 West Aisle", "junction", floor=2, x=340, y=210)
    g.add_node("JUNC_P2_NORTH", "Junction P2 North Aisle", "junction", floor=2, x=340, y=100)
    g.add_node("ELEVATOR_P2", "Level P2 Elevator Tower", "elevator", floor=2, x=200, y=100)

    # Level 2 Parking Bays
    g.add_node("B-01", "Bay B-01 (Executive Stall)", "slot", floor=2, x=420, y=280)
    g.add_node("B-02", "Bay B-02 (Standard Sedan)", "slot", floor=2, x=340, y=280)
    g.add_node("B-03", "Bay B-03 (Compact / Sedan)", "slot", floor=2, x=260, y=280)
    g.add_node("B-04", "Bay B-04 (Overnight Deck Bay)", "slot", floor=2, x=180, y=280)
    g.add_node("B-05", "Bay B-05 (EV Dedicated Stall)", "ev", floor=2, x=420, y=40)
    g.add_node("B-06", "Bay B-06 (Standard Sedan)", "slot", floor=2, x=260, y=40)
    g.add_node("B-07", "Bay B-07 (SUV Bay)", "slot", floor=2, x=180, y=40)
    g.add_node("B-08", "Bay B-08 (Corner Stall)", "slot", floor=2, x=100, y=40)

    # --- EDGES & PHYSICAL WEIGHTS (Meters & Driving Cost) ---
    # Entrance Gate 1 Connections
    g.add_edge("GATE_1", "JUNC_A", 25, "one_way", "Entry Concourse Lane 1")
    g.add_edge("GATE_2", "JUNC_B", 20, "one_way", "Express EV Aisle 2")

    # Inter-Junction Connectors
    g.add_edge("JUNC_A", "JUNC_B", 15, "two_way", "Crossway Lane AB")
    g.add_edge("JUNC_A", "JUNC_CENTRAL", 28, "two_way", "Central Avenue South")
    g.add_edge("JUNC_B", "JUNC_CENTRAL", 24, "two_way", "Central Avenue North")
    g.add_edge("JUNC_CENTRAL", "ELEVATOR_P1", 18, "two_way", "Lobby Walkway")
    g.add_edge("JUNC_CENTRAL", "RAMP_P1_P2", 30, "one_way", "Approach to Deck Ramp")
    g.add_edge("JUNC_A", "EXIT_GATE_1", 65, "one_way", "Direct Bypass Exit Lane")
    g.add_edge("JUNC_CENTRAL", "EXIT_GATE_1", 45, "one_way", "Main Exit Concourse")

    # Bays Connections (Ground Floor)
    g.add_edge("JUNC_A", "A-01", 12, "two_way", "South Stall Row 1")
    g.add_edge("A-01", "A-02", 8, "two_way", "Aisle A Driveway")
    g.add_edge("A-02", "A-03", 8, "two_way", "Aisle A Driveway")
    g.add_edge("A-03", "A-04", 8, "two_way", "Aisle A Driveway")
    g.add_edge("A-04", "EXIT_GATE_1", 22, "one_way", "South Row to Exit")

    g.add_edge("JUNC_B", "EV_HUB_1", 10, "two_way", "EV Fast Charging Spur")
    g.add_edge("EV_HUB_1", "EV_HUB_2", 8, "two_way", "EV Bay Connector")
    g.add_edge("EV_HUB_2", "A-07", 14, "two_way", "North Lane Extension")
    g.add_edge("A-07", "A-08", 8, "two_way", "North Lane Extension")
    g.add_edge("A-08", "RAMP_P1_P2", 15, "two_way", "Upper Access Link")

    # Ramp Inter-Floor Connection (Physical Elevation & Transition Penalty)
    g.add_edge("RAMP_P1_P2", "RAMP_LANDING_P2", 35, "one_way", "Helical Up-Ramp P1->P2")

    # Level 2 Connections
    g.add_edge("RAMP_LANDING_P2", "JUNC_P2_WEST", 22, "two_way", "P2 Distributor Concourse")
    g.add_edge("JUNC_P2_WEST", "JUNC_P2_NORTH", 18, "two_way", "P2 North-South Aisle")
    g.add_edge("JUNC_P2_NORTH", "ELEVATOR_P2", 20, "two_way", "P2 Elevator Link")

    # Level 2 Bay Connections
    g.add_edge("RAMP_LANDING_P2", "B-01", 12, "two_way", "P2 South Row")
    g.add_edge("B-01", "B-02", 8, "two_way", "P2 South Row")
    g.add_edge("B-02", "B-03", 8, "two_way", "P2 South Row")
    g.add_edge("B-03", "B-04", 8, "two_way", "P2 South Row")

    g.add_edge("JUNC_P2_NORTH", "B-05", 10, "two_way", "P2 North Row")
    g.add_edge("B-05", "B-06", 8, "two_way", "P2 North Row")
    g.add_edge("B-06", "B-07", 8, "two_way", "P2 North Row")
    g.add_edge("B-07", "B-08", 8, "two_way", "P2 North Row")

    return g


def dijkstra_shortest_path(graph, start_node, target_node, congestion_multiplier=1.0):
    """
    Executes Dijkstra's Algorithm using a Min-Heap Priority Queue.
    Returns:
    - shortest_path: list of node IDs in optimal sequence
    - total_distance: float (total path distance in meters)
    - estimated_time_seconds: int (estimated transit time)
    - steps_log: list of step-by-step edge relaxations for DSA verification & teaching
    - turn_by_turn: human-readable driving directions
    """
    if start_node not in graph.adjacency_list or target_node not in graph.adjacency_list:
        return {
            "success": False,
            "error": f"Invalid start node '{start_node}' or destination '{target_node}'",
        }

    # Data Structures: Distances, Predecessors, and Min-Heap
    distances = {node: float("inf") for node in graph.adjacency_list}
    predecessors = {node: None for node in graph.adjacency_list}
    edge_used = {}  # (u, v) -> edge metadata

    distances[start_node] = 0.0

    # Min-Heap stores tuples: (current_distance, node_id)
    pq = [(0.0, start_node)]
    visited = set()
    relaxation_log = []
    step_counter = 0

    while pq:
        curr_dist, u = heapq.heappop(pq)

        if u in visited:
            continue
        visited.add(u)

        # Early exit if we reached our target destination
        if u == target_node:
            break

        # Edge Relaxation: for each neighbor v of u
        for edge in graph.adjacency_list.get(u, []):
            v = edge["target"]
            # Apply congestion multiplier if driving lane has dynamic traffic
            effective_weight = edge["weight"] * congestion_multiplier
            new_dist = curr_dist + effective_weight

            if new_dist < distances[v]:
                step_counter += 1
                old_val = distances[v]
                distances[v] = new_dist
                predecessors[v] = u
                edge_used[v] = edge

                heapq.heappush(pq, (new_dist, v))

                relaxation_log.append({
                    "step": step_counter,
                    "extracted_node": u,
                    "neighbor": v,
                    "edge_weight": round(effective_weight, 1),
                    "old_distance": "INF" if old_val == float("inf") else round(old_val, 1),
                    "new_distance": round(new_dist, 1),
                    "relaxed": True,
                })

    if distances[target_node] == float("inf"):
        return {
            "success": False,
            "error": f"No driving path exists between {start_node} and {target_node}",
        }

    # Reconstruct Shortest Path from Target back to Start
    path = []
    curr = target_node
    while curr is not None:
        path.append(curr)
        curr = predecessors[curr]
    path.reverse()

    # Generate Turn-by-Turn Human Readable Instructions
    turn_by_turn = []
    accumulated_meters = 0.0

    for i in range(len(path) - 1):
        u = path[i]
        v = path[i + 1]
        u_meta = graph.node_metadata.get(u, {})
        v_meta = graph.node_metadata.get(v, {})

        # Find edge metadata
        edge_info = next((e for e in graph.adjacency_list.get(u, []) if e["target"] == v), None)
        edge_meters = edge_info["weight"] if edge_info else 10
        lane = edge_info.get("lane_name", "Concourse Lane") if edge_info else "Lane"
        accumulated_meters += edge_meters

        action = "Proceed straight"
        icon = "straight"

        if v_meta.get("type") == "ramp":
            action = f"Take ramp up to {v_meta.get('label')}"
            icon = "ramp"
        elif v_meta.get("type") in ["slot", "ev"]:
            action = f"Arrive at destination: {v_meta.get('label')}"
            icon = "dest"
        elif u_meta.get("floor") != v_meta.get("floor"):
            action = f"Ascend to Level P{v_meta.get('floor')}"
            icon = "ramp"
        elif "JUNC" in v or "CROSS" in v:
            action = f"Navigate through {v_meta.get('label')}"
            icon = "turn"

        turn_by_turn.append({
            "instruction": f"{action} along {lane} ({edge_meters} meters)",
            "from_node": u_meta.get("label", u),
            "to_node": v_meta.get("label", v),
            "distance_meters": edge_meters,
            "cumulative_distance": round(accumulated_meters, 1),
            "icon": icon,
            "target_floor": v_meta.get("floor", 1),
        })

    # Calculations: Average speed in multi-deck garage ~ 12 km/h (~ 3.3 m/s)
    total_meters = round(distances[target_node], 1)
    estimated_seconds = int(total_meters / 3.33) + (len(path) * 2)  # plus 2s per junction

    return {
        "success": True,
        "start_node": start_node,
        "target_node": target_node,
        "shortest_path": path,
        "total_distance_meters": total_meters,
        "estimated_time_seconds": max(15, estimated_seconds),
        "steps_count": len(path),
        "relaxation_steps": relaxation_log[:15],  # top steps for visual table
        "turn_by_turn": turn_by_turn,
        "dsa_analysis": {
            "time_complexity": "O((V + E) log V)",
            "space_complexity": "O(V + E)",
            "total_vertices": len(graph.adjacency_list),
            "total_edges": sum(len(edges) for edges in graph.adjacency_list.values()),
            "algorithm": "Dijkstra with Binary Min-Heap Priority Queue",
            "optimality_guarantee": "Global minimum guaranteed for non-negative edge weights (w ≥ 0)",
        }
    }
