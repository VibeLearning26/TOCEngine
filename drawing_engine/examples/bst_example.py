"""
Example: Binary Search Tree visualization
"""
from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest
from drawing_engine.core.uvs import (
    UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size
)


def create_bst_example():
    values = [50, 30, 70, 20, 40, 60, 80]

    nodes = []
    for v in values:
        nodes.append(UVSNode(
            id=f"n{v}",
            label=str(v),
            type=NodeType.DEFAULT,
            shape=ShapeType.CIRCLE,
            size=Size(width=50, height=50),
            style=Style(fill="#dbeafe", stroke="#1d4ed8", stroke_width=2, font_size=14, font_weight="bold")
        ))

    edges = [
        UVSEdge(id="e1", source="n50", target="n30", type=EdgeType.UNDIRECTED, style=Style(stroke="#64748b", stroke_width=1.5)),
        UVSEdge(id="e2", source="n50", target="n70", type=EdgeType.UNDIRECTED, style=Style(stroke="#64748b", stroke_width=1.5)),
        UVSEdge(id="e3", source="n30", target="n20", type=EdgeType.UNDIRECTED, style=Style(stroke="#64748b", stroke_width=1.5)),
        UVSEdge(id="e4", source="n30", target="n40", type=EdgeType.UNDIRECTED, style=Style(stroke="#64748b", stroke_width=1.5)),
        UVSEdge(id="e5", source="n70", target="n60", type=EdgeType.UNDIRECTED, style=Style(stroke="#64748b", stroke_width=1.5)),
        UVSEdge(id="e6", source="n70", target="n80", type=EdgeType.UNDIRECTED, style=Style(stroke="#64748b", stroke_width=1.5)),
    ]

    schema = {
        "metadata": {"title": "Binary Search Tree"},
        "layout": {"algorithm": "tree"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    return schema


if __name__ == "__main__":
    engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
    schema = create_bst_example()
    request = RenderRequest(schema=schema, export_format="svg", width=800, height=600)
    response = engine.render(request)

    if response.success:
        with open("drawing_engine/examples/bst_output.svg", "wb") as f:
            f.write(response.data)
        print(f"BST rendered successfully ({len(response.data)} bytes)")
    else:
        print(f"Error: {response.error}")