"""
Example: DFA (Deterministic Finite Automaton)
Accepts strings over {0, 1} that end with "01"
"""
from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest
from drawing_engine.core.uvs import (
    UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size
)


def create_dfa_example():
    nodes = [
        UVSNode(
            id="q0",
            label="q0",
            type=NodeType.START,
            shape=ShapeType.CIRCLE,
            size=Size(width=60, height=60),
            style=Style(fill="#ffffff", stroke="#1e293b", stroke_width=2, font_size=16)
        ),
        UVSNode(
            id="q1",
            label="q1",
            type=NodeType.STATE,
            shape=ShapeType.CIRCLE,
            size=Size(width=60, height=60),
            style=Style(fill="#ffffff", stroke="#1e293b", stroke_width=2, font_size=16)
        ),
        UVSNode(
            id="q2",
            label="q2",
            type=NodeType.FINAL,
            shape=ShapeType.DOUBLE_CIRCLE,
            size=Size(width=60, height=60),
            style=Style(fill="#ffffff", stroke="#1e293b", stroke_width=2, font_size=16)
        ),
    ]

    edges = [
        UVSEdge(id="e1", source="q0", target="q0", label="1", type=EdgeType.DIRECTED,
                style=Style(stroke="#475569", font_size=14)),
        UVSEdge(id="e2", source="q0", target="q1", label="0", type=EdgeType.DIRECTED,
                style=Style(stroke="#475569", font_size=14)),
        UVSEdge(id="e3", source="q1", target="q1", label="0", type=EdgeType.DIRECTED,
                style=Style(stroke="#475569", font_size=14)),
        UVSEdge(id="e4", source="q1", target="q2", label="1", type=EdgeType.DIRECTED,
                style=Style(stroke="#475569", font_size=14)),
        UVSEdge(id="e5", source="q2", target="q0", label="0", type=EdgeType.DIRECTED,
                style=Style(stroke="#475569", font_size=14)),
        UVSEdge(id="e6", source="q2", target="q1", label="1", type=EdgeType.DIRECTED,
                style=Style(stroke="#475569", font_size=14)),
    ]

    schema = {
        "metadata": {"title": "DFA: Strings ending with 01"},
        "layout": {"algorithm": "force_directed"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    return schema


if __name__ == "__main__":
    engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
    schema = create_dfa_example()
    request = RenderRequest(schema=schema, export_format="svg", renderer="graphviz-neato", width=800, height=500)
    response = engine.render(request)

    if response.success:
        with open("drawing_engine/examples/dfa_output.svg", "wb") as f:
            f.write(response.data)
        print(f"DFA rendered successfully ({len(response.data)} bytes)")
    else:
        print(f"Error: {response.error}")