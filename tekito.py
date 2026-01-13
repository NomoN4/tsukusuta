import json
from dataclasses import dataclass
from typing import List, Dict

# ==============================
# Data structures
# ==============================

@dataclass
class Student:
    id: int
    destination: int   # node id where the student is heading
    count: int = 1     # number of students represented by this record     # number of students represented by this record


# ==============================
# Loading students.json
# ==============================

def load_students(path: str) -> List[Student]:
    """
    Load students from a JSON file.

    The path is interpreted relative to the project root.
    """
    import os

            # Resolve path: tsukusuta/data/students.json only
    base_dir = os.path.dirname(os.path.abspath(__file__))
    abs_path = os.path.join(base_dir, "..", "data", path)

    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"students.json not found at {abs_path}")

    with open(abs_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # data is expected to be a list of student records
    if not isinstance(data, list):
        raise ValueError("students.json must be a list of objects")

    for s in data:
        students.append(
            Student(
                id=s["id"],
                destination=s["destination"],
                count=s.get("count", 1)
            )
        )
    return students


# ==============================
# Entry point (temporary)
# ==============================

if __name__ == "__main__":
    from graph_loader import load_graph_from_json
    from pathlib import Path
    import heapq

    # ------------------------------
    # Load graph
    # ------------------------------
    base_dir = Path(__file__).resolve().parent
    graph_path = base_dir / ".." / "data" / "graph.json"
    g = load_graph_from_json(graph_path)

    print("Graph loaded successfully")
    print(f"Nodes: {len(g.nodes)}")
    print(f"Edges: {len(g.edges)}")

    # ------------------------------
    # Dijkstra (single-source)
    # ------------------------------
    def dijkstra(graph, start: int):
        INF = float('inf')
        dist = {nid: INF for nid in graph.nodes}
        prev = {nid: None for nid in graph.nodes}

        dist[start] = 0.0
        pq = [(0.0, start)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue

            for eid in graph.adj[u]:
                e = graph.edges[eid]
                if not e.enabled:
                    continue

                # direction check
                if e.direction == 'u_to_v' and u != e.u:
                    continue
                if e.direction == 'v_to_u' and u != e.v:
                    continue

                v = e.v if u == e.u else e.u
                nd = d + e.length

                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = (u, eid)
                    heapq.heappush(pq, (nd, v))

        return dist, prev

    # ------------------------------
    # ------------------------------
    # Test run
    # ------------------------------
    START_NODE = 1  # 仮の集会場所ノード
    dist, prev = dijkstra(g, START_NODE)

    def reconstruct_path(prev, start: int, goal):
        # goal may be int or list[int]
        if isinstance(goal, list):
            return {g: reconstruct_path(prev, start, g) for g in goal}

        path = []
        cur = goal
        while True:
            if not isinstance(cur, int):
                raise TypeError(f"Node id must be int, got {type(cur)}")
            path.append(cur)
            if cur == start:
                break
            info = prev.get(cur)
            if info is None:
                return None  # unreachable
            cur, _ = info
        return list(reversed(path))

    # ---- students.json を用いた経路テスト ----
    from pathlib import Path
    from simulation import load_students  # 同一ファイル内でも可読性優先

    students = load_students("students.json")

    print("Students-based path check")
    for s in students[:3]:  # 最初の数件だけ確認
        dest = s.destination
        path = reconstruct_path(prev, START_NODE, dest)
        print(f"StudentGroup {s.id}: destination={dest}, count={s.count}")
        print(f"  distance={dist[dest]}")
        print(f"  path={path}")
