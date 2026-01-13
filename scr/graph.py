#校舎グラフの基本構造

from dataclasses import dataclass
from typing import Dict, List

@dataclass
class Node:
    id: int
    floor: int

@dataclass
class Edge:
    u: int
    v: int
    length: float #単位m
    width: float #単位m
    direction: str  # 'both', 'u_to_v', 'v_to_u'
    enabled: bool = True
    base_length: float = None  # 初期距離保存用
    time: float = None         # 現在の移動時間

class Graph:
    def __init__(self):
        self.nodes: Dict[int, Node] = {}
        self.edges: List[Edge] = []
        self.adj: Dict[int, List[int]] = {}

    def add_node(self, node: Node):
        self.nodes[node.id] = node
        self.adj[node.id] = []

    def add_edge(self, edge: Edge):
        idx = len(self.edges)
        self.edges.append(edge)
        self.adj[edge.u].append(idx)
        self.adj[edge.v].append(idx)

    def disable_edge(self, edge_id: int):
        self.edges[edge_id].enabled = False

    def enable_edge(self, edge_id: int):
        self.edges[edge_id].enabled = True

    def copy(self):
        import copy
        return copy.deepcopy(self)

