import json
from dataclasses import dataclass
from typing import List, Dict

from graph_loader import load_graph_from_json
from pathlib import Path
import heapq
from random import randint

# ==============================
# Data structures
# ==============================

@dataclass
class Student:
    id: int
    start: int
    goal: List[int]  # 生徒の目的地


# ==============================
# Loading students.json
# ==============================

def load_students(path: str) -> List[Student]:
    """
    Load students from a JSON file.

    Expected students.json structure:
    {
      "students": [
        {
          "id": 1,
          "start: 1, 
          "goal": [34, 35],
        },
        ...
      ]
    }
    """
    import os

    # Resolve path relative to this file
    base_dir = os.path.dirname(os.path.abspath(__file__))
    abs_path = os.path.join(base_dir, "..", "data", path)

    print("Using students file:", abs_path)
    with open(abs_path, 'r', encoding='utf-8') as f:
        data = json.load(f)


    students: List[Student] = []
    for s in data:
        students.append(
        Student(
            id=s["id"],
            start=s["start"],
            goal=s["goal"]
        )
    )
    return students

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

# ==============================
# マルチゴール選択 
# ==============================

def choose_best_goal(dist: Dict[int, float], goals: List[int]) -> int | None:
    reachable = [g for g in goals if dist.get(g, float('inf')) < float('inf')]
    if not reachable:
        return None
    return min(reachable, key=lambda g: dist[g])

# ==============================
# 経路復元
# ==============================

def reconstruct_path(prev, start: int, goal: int):
    path = []
    cur = goal
    while True:
        path.append(cur)
        if cur == start:
            break
        info = prev[cur]
        if info is None:
            return None
        cur, _ = info
    return list(reversed(path))

# ==============================
# 混雑モデル
# ==============================
def edge_speed(edge, n_people, v0=1.4, rho_max=4.0):
    area = edge.length * edge.width
    rho = n_people / area
    rho = min(rho, rho_max * 0.999)  # 発散防止
    return v0 * (1 - rho / rho_max)

# ==============================
# u,vからlength
# ==============================
def get_edge_id(graph, u, v):
    for eid in graph.adj[u]:
        e = graph.edges[eid]
        if (e.u == u and e.v == v) or (e.u == v and e.v == u):
            return eid
    raise ValueError(f"No edge between {u} and {v}")

# ==============================
# シミュレーション
# ==============================
from collections import defaultdict

def simulate_with_congestion(
    graph,
    paths: Dict[int, List[int]],
    dt: float = 0.5
):
    """
    Returns:
      total_time: 全員が到達するまでの時間 [s]
      avg_density: 全 edge・全時間の平均密度 [人/m^2]
    """

    # ------------------------------
    # 生徒状態
    # ------------------------------
    state = {}
    for sid, path in paths.items():
        state[sid] = {
            "path": path,
            "edge_pos": 0,      # 今いる edge index
            "progress": 0.0,    # edge 上の進捗 [m]
            "finished": False
        }

    t = 0.0

    # 密度記録
    density_sum = 0.0
    density_count = 0

    while True:
        active = [s for s in state.values() if not s["finished"]]
        if not active:
            break

        # ------------------------------
        # edge ごとの人数集計
        # ------------------------------
        edge_people = defaultdict(int)

        for s in active:
            u = s["path"][s["edge_pos"]]
            v = s["path"][s["edge_pos"] + 1]
            eid = get_edge_id(graph, u, v)
            edge_people[eid] += 40 #1クラス分の人数

        # ------------------------------
        # 密度の記録
        # ------------------------------
        for eid, n in edge_people.items():
            e = graph.edges[eid]
            area = e.length * e.width
            rho = n / area
            density_sum += rho
            density_count += 1

        # ------------------------------
        # 状態更新
        # ------------------------------
        for s in active:
            u = s["path"][s["edge_pos"]]
            v = s["path"][s["edge_pos"] + 1]
            eid = get_edge_id(graph, u, v)
            edge = graph.edges[eid]

            n = edge_people[eid]
            speed = edge_speed(edge, n)

            s["progress"] += speed * dt

            if s["progress"] >= edge.length:
                s["edge_pos"] += 1
                s["progress"] = 0.0

                if s["edge_pos"] >= len(s["path"]) - 1:
                    s["finished"] = True

        t += dt

    avg_density = density_sum / density_count if density_count > 0 else 0.0
    return t, avg_density

# ==============================
# Entry point (temporary)
# ==============================
def simulation1():
    base_dir = Path(__file__).resolve().parent
    graph_path = base_dir / ".." / "data" / "map.json"

    g = load_graph_from_json(graph_path)

    print("Graph loaded successfully")
    print(f"Nodes: {len(g.nodes)}")
    print(f"Edges: {len(g.edges)}")

    
    

    # ------------------------------
    # Test run
    # ------------------------------
    START_NODE = [1,2,17]
    dist_prev = defaultdict(list)
    for i in START_NODE:
        dist, prev = dijkstra(g, i)
        dist_prev[i] = [dist, prev]    

    

    # ---- students.json を用いた経路テスト ----
    from pathlib import Path
    from simulation import load_students  # 同一ファイル内でも可読性優先

    students = load_students("students.json")

    paths = defaultdict(list)

    print("Students-based path check")
    for s in students:
        best_goal = choose_best_goal(dist_prev[s.start][0], s.goal)

        print(f"Student {s.id}")
        print(f"goals = {s.goal}")

        if best_goal is None:
            print("unreachable")
            continue

        path = reconstruct_path(dist_prev[s.start][1], s.start, best_goal)
        paths[s.id] = path

        print(f"  chosen goal = {best_goal}")
        print(f"  distance = {dist[best_goal]:.2f}")
        print(f"  path = {path}")

        total_time, avg_density = simulate_with_congestion(g, paths)

    print(f"Total evacuation time: {total_time:.1f} s")
    print(f"Average density: {avg_density:.3f} persons/m^2")


def simulation2():
    base_dir = Path(__file__).resolve().parent
    graph_path = base_dir / ".." / "data" / "map.json"

    g = load_graph_from_json(graph_path)

    print("Graph loaded successfully")
    print(f"Nodes: {len(g.nodes)}")
    print(f"Edges: {len(g.edges)}")

    
    

    # ------------------------------
    # Test run
    # ------------------------------
    START_NODE = [1,2,17]
    dist_prev = defaultdict(list)
    for i in START_NODE:
        dist, prev = dijkstra(g, i)
        dist_prev[i] = [dist, prev]    

    

    # ---- students.json を用いた経路テスト ----
    from pathlib import Path
    from simulation import load_students  # 同一ファイル内でも可読性優先

    students = load_students("students.json")

    min_ave_time = 10 ** 9
    min_ave_den = 10 ** 9
    ans = []

    for bi in range(2 ** 18):

        paths = defaultdict(list)
        g17 = []

        for i in range(18):
            s = students[i]
            if bi >> i & 1:
                st = 17
                g17.append(s.id)
            else:
                st =  randint(1,2)

            best_goal = choose_best_goal(dist_prev[st][0], s.goal)

            print(f"Student {s.id}")
            print(f"goals = {s.goal}")

            if best_goal is None:
                print("unreachable")
                continue

            path = reconstruct_path(dist_prev[st][1], st, best_goal)
            paths[s.id] = path

            print(f"  chosen goal = {best_goal}")
            print(f"  distance = {dist[best_goal]:.2f}")
            print(f"  path = {path}")

            total_time, avg_density = simulate_with_congestion(g, paths)
            if min_ave_den > avg_density:
                min_ave_den = avg_density
                min_ave_time = total_time
                ans = g17

        print(f"Total evacuation time: {min_ave_time:.1f} s")
        print(f"Average density: {min_ave_den:.3f} persons/m^2")
        print(ans)

if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    graph_path = base_dir / ".." / "data" / "map.json"

    g = load_graph_from_json(graph_path)

    print("Graph loaded successfully")
    print(f"Nodes: {len(g.nodes)}")
    print(f"Edges: {len(g.edges)}")

    
    

    # ------------------------------
    # Test run
    # ------------------------------
    START_NODE = [1,2,17]
    dist_prev = defaultdict(list)
    for i in START_NODE:
        dist, prev = dijkstra(g, i)
        dist_prev[i] = [dist, prev]    

    

    # ---- students.json を用いた経路テスト ----
    from pathlib import Path
    from simulation import load_students  # 同一ファイル内でも可読性優先

    students = load_students("students.json")

    from random import randint
    from collections import defaultdict

    min_ave_time = 1e18
    min_ave_den = 1e18
    ans = []

    for bi in range(2 ** 18):

        paths = {}
        g17 = []

        for i in range(18):
            s = students[i]

            if (bi >> i) & 1:
                st = 17
                g17.append(s.id)
            else:
                st = randint(1, 2)

            dist, prev = dist_prev[st]
            best_goal = choose_best_goal(dist, s.goal)

            if best_goal is None:
                break  # この割当は不成立

            path = reconstruct_path(prev, st, best_goal)
            paths[s.id] = path

        else:
            # ★ 全生徒分の path が揃った後で1回だけ評価
            total_time, avg_density = simulate_with_congestion(g, paths)

            if avg_density < min_ave_den:
                min_ave_den = avg_density
                min_ave_time = total_time
                ans = g17.copy()

    print(f"Best total evacuation time: {min_ave_time:.1f} s")
    print(f"Best average density: {min_ave_den:.3f} persons/m^2")
    print("Assigned to node 17:", ans)
