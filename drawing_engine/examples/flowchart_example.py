"""
Example: Flowchart - User Authentication Flow
"""
from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest
from drawing_engine.core.uvs import (
    UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size
)


def create_flowchart_example():
    nodes = [
        UVSNode(id="start", label="Start", type=NodeType.START,
                shape=ShapeType.ELLIPSE, size=Size(width=100, height=50),
                style=Style(fill="#22c55e", stroke="#15803d", stroke_width=2)),
        UVSNode(id="input", label="Enter\nCredentials", type=NodeType.INPUT,
                shape=ShapeType.PARALLELOGRAM, size=Size(width=140, height=60),
                style=Style(fill="#e0f2fe", stroke="#0284c7", stroke_width=2)),
        UVSNode(id="validate", label="Valid\nFormat?", type=NodeType.DECISION,
                shape=ShapeType.DIAMOND, size=Size(width=120, height=80),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="auth", label="Authenticate\nUser", type=NodeType.PROCESS,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=60),
                style=Style(fill="#e0f2fe", stroke="#0284c7", stroke_width=2)),
        UVSNode(id="check", label="Credentials\nCorrect?", type=NodeType.DECISION,
                shape=ShapeType.DIAMOND, size=Size(width=120, height=80),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="mfa", label="MFA\nRequired?", type=NodeType.DECISION,
                shape=ShapeType.DIAMOND, size=Size(width=120, height=80),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="verify_mfa", label="Verify\nMFA Code", type=NodeType.PROCESS,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=60),
                style=Style(fill="#e0f2fe", stroke="#0284c7", stroke_width=2)),
        UVSNode(id="token", label="Generate\nJWT Token", type=NodeType.PROCESS,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=60),
                style=Style(fill="#e0f2fe", stroke="#0284c7", stroke_width=2)),
        UVSNode(id="dashboard", label="Redirect to\nDashboard", type=NodeType.OUTPUT,
                shape=ShapeType.PARALLELOGRAM, size=Size(width=140, height=60),
                style=Style(fill="#f0fdf4", stroke="#16a34a", stroke_width=2)),
        UVSNode(id="error", label="Show Error\nMessage", type=NodeType.OUTPUT,
                shape=ShapeType.PARALLELOGRAM, size=Size(width=140, height=60),
                style=Style(fill="#fef2f2", stroke="#dc2626", stroke_width=2)),
        UVSNode(id="end", label="End", type=NodeType.END,
                shape=ShapeType.DOUBLE_CIRCLE, size=Size(width=80, height=50),
                style=Style(fill="#ef4444", stroke="#b91c1c", stroke_width=2)),
    ]

    edges = [
        UVSEdge(id="e1", source="start", target="input", type=EdgeType.DIRECTED),
        UVSEdge(id="e2", source="input", target="validate", type=EdgeType.DIRECTED),
        UVSEdge(id="e3", source="validate", target="auth", label="Yes", type=EdgeType.DIRECTED),
        UVSEdge(id="e4", source="validate", target="error", label="No", type=EdgeType.DIRECTED),
        UVSEdge(id="e5", source="auth", target="check", type=EdgeType.DIRECTED),
        UVSEdge(id="e6", source="check", target="mfa", label="Yes", type=EdgeType.DIRECTED),
        UVSEdge(id="e7", source="check", target="error", label="No", type=EdgeType.DIRECTED),
        UVSEdge(id="e8", source="mfa", target="verify_mfa", label="Yes", type=EdgeType.DIRECTED),
        UVSEdge(id="e9", source="mfa", target="token", label="No", type=EdgeType.DIRECTED),
        UVSEdge(id="e10", source="verify_mfa", target="token", type=EdgeType.DIRECTED),
        UVSEdge(id="e11", source="token", target="dashboard", type=EdgeType.DIRECTED),
        UVSEdge(id="e12", source="dashboard", target="end", type=EdgeType.DIRECTED),
        UVSEdge(id="e13", source="error", target="end", type=EdgeType.DIRECTED),
    ]

    schema = {
        "metadata": {"title": "User Authentication Flow"},
        "layout": {"algorithm": "hierarchical", "direction": "TB"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    return schema


if __name__ == "__main__":
    engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
    schema = create_flowchart_example()
    request = RenderRequest(schema=schema, export_format="svg", width=1000, height=1200)
    response = engine.render(request)

    if response.success:
        with open("drawing_engine/examples/flowchart_output.svg", "wb") as f:
            f.write(response.data)
        print(f"Flowchart rendered successfully ({len(response.data)} bytes)")
    else:
        print(f"Error: {response.error}")