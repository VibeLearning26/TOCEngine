"""
Example: ER Diagram - E-Commerce Database
"""
from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest
from drawing_engine.core.uvs import (
    UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size
)


def create_er_example():
    nodes = [
        UVSNode(id="customer", label="CUSTOMER\n─────────────\nPK customer_id: INT\n   name: VARCHAR\n   email: VARCHAR\n   phone: VARCHAR",
                type=NodeType.ENTITY, shape=ShapeType.RECTANGLE, size=Size(width=200, height=120),
                style=Style(fill="#eff6ff", stroke="#1d4ed8", stroke_width=2, font_size=11)),
        UVSNode(id="order", label="ORDER\n─────────────\nPK order_id: INT\nFK customer_id: INT\n   order_date: DATE\n   total: DECIMAL\n   status: ENUM",
                type=NodeType.ENTITY, shape=ShapeType.RECTANGLE, size=Size(width=200, height=130),
                style=Style(fill="#eff6ff", stroke="#1d4ed8", stroke_width=2, font_size=11)),
        UVSNode(id="product", label="PRODUCT\n─────────────\nPK product_id: INT\n   name: VARCHAR\n   price: DECIMAL\n   stock: INT\n   category: VARCHAR",
                type=NodeType.ENTITY, shape=ShapeType.RECTANGLE, size=Size(width=200, height=130),
                style=Style(fill="#eff6ff", stroke="#1d4ed8", stroke_width=2, font_size=11)),
        UVSNode(id="order_item", label="ORDER_ITEM\n─────────────\nPK item_id: INT\nFK order_id: INT\nFK product_id: INT\n   quantity: INT\n   unit_price: DECIMAL",
                type=NodeType.ENTITY, shape=ShapeType.RECTANGLE, size=Size(width=200, height=130),
                style=Style(fill="#fefce8", stroke="#ca8a04", stroke_width=2, font_size=11)),
        UVSNode(id="payment", label="PAYMENT\n─────────────\nPK payment_id: INT\nFK order_id: INT\n   amount: DECIMAL\n   method: ENUM\n   status: ENUM",
                type=NodeType.ENTITY, shape=ShapeType.RECTANGLE, size=Size(width=200, height=130),
                style=Style(fill="#eff6ff", stroke="#1d4ed8", stroke_width=2, font_size=11)),
    ]

    edges = [
        UVSEdge(id="e1", source="customer", target="order", label="places [1:N]", type=EdgeType.ASSOCIATION,
                style=Style(stroke="#475569", stroke_width=1.5)),
        UVSEdge(id="e2", source="order", target="order_item", label="contains [1:N]", type=EdgeType.ASSOCIATION,
                style=Style(stroke="#475569", stroke_width=1.5)),
        UVSEdge(id="e3", source="product", target="order_item", label="included in [1:N]", type=EdgeType.ASSOCIATION,
                style=Style(stroke="#475569", stroke_width=1.5)),
        UVSEdge(id="e4", source="order", target="payment", label="paid by [1:1]", type=EdgeType.ASSOCIATION,
                style=Style(stroke="#475569", stroke_width=1.5)),
    ]

    schema = {
        "metadata": {"title": "E-Commerce Database ER Diagram"},
        "layout": {"algorithm": "hierarchical", "direction": "LR"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    return schema


if __name__ == "__main__":
    engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
    schema = create_er_example()
    request = RenderRequest(schema=schema, export_format="svg", width=1400, height=800)
    response = engine.render(request)

    if response.success:
        with open("drawing_engine/examples/er_output.svg", "wb") as f:
            f.write(response.data)
        print(f"ER Diagram rendered successfully ({len(response.data)} bytes)")
    else:
        print(f"Error: {response.error}")