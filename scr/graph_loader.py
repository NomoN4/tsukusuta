import json
from graph import Graph, Node, Edge

def load_graph_from_json(path: str) -> Graph:
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    g = Graph()

    for n in data["nodes"]:
        g.add_node(Node(
            id=n["id"],
            floor=n["floor"]
        ))

    for e in data["edges"]:
        g.add_edge(Edge(
            u=e["u"],
            v=e["v"],
            length=e["length"],
            width=e["width"],
            direction=e["direction"]
        ))

    return g