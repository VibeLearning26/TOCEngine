"""
Example: Microservices Architecture Diagram
"""
from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest
from drawing_engine.core.uvs import (
    UVSNode, UVSEdge, UVSGroup, NodeType, EdgeType, ShapeType, Style, Size
)


def create_architecture_example():
    nodes = [
        UVSNode(id="client", label="Web Client\n(React)", type=NodeType.COMPONENT,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=70),
                style=Style(fill="#f0fdf4", stroke="#16a34a", stroke_width=2)),
        UVSNode(id="gateway", label="API Gateway\n(Kong)", type=NodeType.GATEWAY,
                shape=ShapeType.HEXAGON, size=Size(width=140, height=70),
                style=Style(fill="#fff7ed", stroke="#ea580c", stroke_width=2)),
        UVSNode(id="auth", label="Auth Service\n(JWT)", type=NodeType.SERVICE,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=70),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="users", label="User Service\n(Node.js)", type=NodeType.SERVICE,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=70),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="orders", label="Order Service\n(Python)", type=NodeType.SERVICE,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=70),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="payments", label="Payment Service\n(Go)", type=NodeType.SERVICE,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=70),
                style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=2)),
        UVSNode(id="userdb", label="User DB\n(PostgreSQL)", type=NodeType.DATABASE,
                shape=ShapeType.CYLINDER, size=Size(width=120, height=70),
                style=Style(fill="#fce7f3", stroke="#db2777", stroke_width=2)),
        UVSNode(id="orderdb", label="Order DB\n(MongoDB)", type=NodeType.DATABASE,
                shape=ShapeType.CYLINDER, size=Size(width=120, height=70),
                style=Style(fill="#fce7f3", stroke="#db2777", stroke_width=2)),
        UVSNode(id="queue", label="Message Queue\n(RabbitMQ)", type=NodeType.DEFAULT,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=140, height=70),
                style=Style(fill="#f3e8ff", stroke="#9333ea", stroke_width=2)),
        UVSNode(id="cache", label="Cache\n(Redis)", type=NodeType.DEFAULT,
                shape=ShapeType.ROUNDED_RECT, size=Size(width=120, height=60),
                style=Style(fill="#ecfeff", stroke="#0891b2", stroke_width=2)),
    ]

    edges = [
        UVSEdge(id="e1", source="client", target="gateway", label="HTTPS", type=EdgeType.DIRECTED),
        UVSEdge(id="e2", source="gateway", target="auth", label="verify", type=EdgeType.DIRECTED),
        UVSEdge(id="e3", source="gateway", target="users", label="REST", type=EdgeType.DIRECTED),
        UVSEdge(id="e4", source="gateway", target="orders", label="REST", type=EdgeType.DIRECTED),
        UVSEdge(id="e5", source="orders", target="payments", label="gRPC", type=EdgeType.DIRECTED),
        UVSEdge(id="e6", source="users", target="userdb", label="SQL", type=EdgeType.DIRECTED),
        UVSEdge(id="e7", source="orders", target="orderdb", label="query", type=EdgeType.DIRECTED),
        UVSEdge(id="e8", source="orders", target="queue", label="publish", type=EdgeType.DIRECTED),
        UVSEdge(id="e9", source="queue", target="payments", label="consume", type=EdgeType.DIRECTED),
        UVSEdge(id="e10", source="auth", target="cache", label="session", type=EdgeType.DIRECTED),
    ]

    groups = [
        UVSGroup(id="backend", label="Backend Services",
                 nodes=["auth", "users", "orders", "payments"],
                 style=Style(stroke="#94a3b8", stroke_dasharray="5,5")),
        UVSGroup(id="data", label="Data Layer",
                 nodes=["userdb", "orderdb", "cache", "queue"],
                 style=Style(stroke="#94a3b8", stroke_dasharray="5,5")),
    ]

    schema = {
        "metadata": {"title": "E-Commerce Microservices Architecture"},
        "layout": {"algorithm": "hierarchical", "direction": "TB"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges],
            "groups": [g.__dict__ for g in groups]
        }
    }

    return schema


if __name__ == "__main__":
    engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
    schema = create_architecture_example()
    request = RenderRequest(schema=schema, export_format="svg", width=1400, height=900)
    response = engine.render(request)

    if response.success:
        with open("drawing_engine/examples/architecture_output.svg", "wb") as f:
            f.write(response.data)
        print(f"Architecture rendered successfully ({len(response.data)} bytes)")
    else:
        print(f"Error: {response.error}")