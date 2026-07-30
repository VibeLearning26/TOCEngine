"""
Tests for the Universal Drawing Engine
"""
import pytest
import json
from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest
from drawing_engine.core.uvs import (
    UniversalVisualSchema, UVSNode, UVSEdge, NodeType, EdgeType,
    ShapeType, Style, Size, Position
)
from drawing_engine.schemas.converters import DOTConverter, MermaidConverter, PlantUMLConverter
from drawing_engine.layout.engine import (
    ForceDirectedLayout, HierarchicalLayout, CircularLayout,
    TreeLayout, GridLayout, get_layout_engine
)
from drawing_engine.security.sandbox import InputValidator, SecurityConfig
from drawing_engine.cache.manager import MemoryCache, CacheEntry
from drawing_engine.registry.types import VisualizationRegistry, VisualizationCategory


class TestUVS:
    def test_create_node(self):
        node = UVSNode(id="n1", label="Test Node", type=NodeType.PROCESS)
        assert node.id == "n1"
        assert node.label == "Test Node"
        assert node.type == NodeType.PROCESS
        assert node.visible is True

    def test_create_edge(self):
        edge = UVSEdge(id="e1", source="n1", target="n2", label="connects")
        assert edge.source == "n1"
        assert edge.target == "n2"
        assert edge.label == "connects"

    def test_schema_serialization(self):
        schema = UniversalVisualSchema()
        schema.elements.nodes.append(UVSNode(id="n1", label="A"))
        schema.elements.nodes.append(UVSNode(id="n2", label="B"))
        schema.elements.edges.append(UVSEdge(id="e1", source="n1", target="n2"))

        json_str = schema.to_json()
        restored = UniversalVisualSchema.from_json(json_str)

        assert len(restored.elements.nodes) == 2
        assert len(restored.elements.edges) == 1
        assert restored.elements.nodes[0].id == "n1"

    def test_schema_from_dict(self):
        data = {
            "metadata": {"title": "Test"},
            "elements": {
                "nodes": [
                    {"id": "a", "label": "Node A", "type": "process"},
                    {"id": "b", "label": "Node B", "type": "decision"}
                ],
                "edges": [
                    {"id": "e1", "source": "a", "target": "b", "label": "yes"}
                ]
            }
        }
        schema = UniversalVisualSchema.from_dict(data)
        assert len(schema.elements.nodes) == 2
        assert len(schema.elements.edges) == 1


class TestLayoutEngines:
    def _make_elements(self):
        from drawing_engine.layout.engine import UVSElements
        nodes = [
            UVSNode(id="a", label="A", position=Position(0, 0)),
            UVSNode(id="b", label="B", position=Position(0, 0)),
            UVSNode(id="c", label="C", position=Position(0, 0)),
        ]
        edges = [
            UVSEdge(id="e1", source="a", target="b"),
            UVSEdge(id="e2", source="b", target="c"),
        ]
        return UVSElements(nodes=nodes, edges=edges)

    def test_force_directed(self):
        from drawing_engine.core.uvs import UVSLayout
        elements = self._make_elements()
        layout = ForceDirectedLayout()
        result = layout.compute_layout(elements, UVSLayout(), 800, 600)
        assert result.nodes[0].position.x != 0 or result.nodes[0].position.y != 0

    def test_hierarchical(self):
        from drawing_engine.core.uvs import UVSLayout
        elements = self._make_elements()
        layout = HierarchicalLayout()
        result = layout.compute_layout(elements, UVSLayout(), 800, 600)
        assert result.nodes[0].position.y <= result.nodes[1].position.y

    def test_circular(self):
        from drawing_engine.core.uvs import UVSLayout
        elements = self._make_elements()
        layout = CircularLayout()
        result = layout.compute_layout(elements, UVSLayout(), 800, 600)
        positions = [(n.position.x, n.position.y) for n in result.nodes]
        assert len(set(positions)) == 3

    def test_grid(self):
        from drawing_engine.core.uvs import UVSLayout
        elements = self._make_elements()
        layout = GridLayout()
        result = layout.compute_layout(elements, UVSLayout(), 800, 600)
        assert result.nodes[0].position.x > 0
        assert result.nodes[0].position.y > 0

    def test_get_layout_engine(self):
        from drawing_engine.core.uvs import LayoutAlgorithm
        engine = get_layout_engine(LayoutAlgorithm.FORCE_DIRECTED)
        assert isinstance(engine, ForceDirectedLayout)
        engine = get_layout_engine(LayoutAlgorithm.CIRCULAR)
        assert isinstance(engine, CircularLayout)


class TestConverters:
    def test_dot_converter(self):
        dot = '''
        digraph G {
            A [label="Start", shape=ellipse];
            B [label="Process", shape=box];
            C [label="End", shape=doublecircle];
            A -> B [label="go"];
            B -> C;
        }
        '''
        converter = DOTConverter()
        uvs = converter.to_uvs(dot)
        assert len(uvs.elements.nodes) >= 3
        assert len(uvs.elements.edges) >= 2

    def test_mermaid_flowchart(self):
        mermaid = '''
        flowchart TD
            A[Start] --> B{Decision}
            B -->|Yes| C[Process]
            B -->|No| D[End]
        '''
        converter = MermaidConverter()
        uvs = converter.to_uvs(mermaid)
        assert len(uvs.elements.nodes) >= 3
        assert len(uvs.elements.edges) >= 2

    def test_mermaid_sequence(self):
        mermaid = '''
        sequenceDiagram
            participant Alice
            participant Bob
            Alice->>Bob: Hello
            Bob->>Alice: Hi
        '''
        converter = MermaidConverter()
        uvs = converter.to_uvs(mermaid)
        assert len(uvs.elements.nodes) >= 2
        assert len(uvs.elements.edges) >= 2

    def test_plantuml_converter(self):
        plantuml = '''
        @startuml
        class Animal {
            +name: String
            +eat(): void
        }
        class Dog
        Animal <|-- Dog
        @enduml
        '''
        converter = PlantUMLConverter()
        uvs = converter.to_uvs(plantuml)
        assert len(uvs.elements.nodes) >= 2


class TestSecurity:
    def test_validate_valid_schema(self):
        config = SecurityConfig()
        validator = InputValidator(config)
        schema = {
            "type": "json",
            "elements": {
                "nodes": [{"id": "a"}, {"id": "b"}],
                "edges": [{"source": "a", "target": "b"}]
            }
        }
        errors = validator.validate_schema(schema)
        assert len(errors) == 0

    def test_validate_too_many_nodes(self):
        config = SecurityConfig(max_nodes=5)
        validator = InputValidator(config)
        schema = {
            "type": "json",
            "elements": {
                "nodes": [{"id": f"n{i}"} for i in range(10)],
                "edges": []
            }
        }
        errors = validator.validate_schema(schema)
        assert any("exceeds maximum" in e for e in errors)

    def test_validate_invalid_edge_reference(self):
        config = SecurityConfig()
        validator = InputValidator(config)
        schema = {
            "type": "json",
            "elements": {
                "nodes": [{"id": "a"}],
                "edges": [{"source": "a", "target": "nonexistent"}]
            }
        }
        errors = validator.validate_schema(schema)
        assert any("non-existent" in e for e in errors)

    def test_validate_duplicate_nodes(self):
        config = SecurityConfig()
        validator = InputValidator(config)
        schema = {
            "type": "json",
            "elements": {
                "nodes": [{"id": "a"}, {"id": "a"}],
                "edges": []
            }
        }
        errors = validator.validate_schema(schema)
        assert any("Duplicate" in e for e in errors)


class TestCache:
    def test_memory_cache_set_get(self):
        cache = MemoryCache(max_size_mb=10)
        entry = CacheEntry(
            key="test_key",
            data=b"<svg>test</svg>",
            format="svg",
            timestamp=1000.0,
            size=15
        )
        cache.set(entry)
        result = cache.get("test_key")
        assert result is not None
        assert result.data == b"<svg>test</svg>"

    def test_memory_cache_miss(self):
        cache = MemoryCache(max_size_mb=10)
        result = cache.get("nonexistent")
        assert result is None

    def test_memory_cache_eviction(self):
        cache = MemoryCache(max_size_mb=1)
        for i in range(100):
            entry = CacheEntry(
                key=f"key_{i}",
                data=b"x" * 20000,
                format="svg",
                timestamp=float(i),
                size=20000
            )
            cache.set(entry)
        assert cache.size() <= 1024 * 1024


class TestRegistry:
    def test_list_categories(self):
        registry = VisualizationRegistry()
        categories = registry.list_categories()
        assert len(categories) > 10
        assert VisualizationCategory.GRAPHS in categories

    def test_get_type(self):
        registry = VisualizationRegistry()
        vtype = registry.get(VisualizationCategory.GRAPHS, "directed")
        assert vtype is not None
        assert vtype.name == "directed"
        assert "hierarchical" in vtype.supported_layouts

    def test_find_by_keywords(self):
        registry = VisualizationRegistry()
        results = registry.find_by_keywords(["binary", "tree"])
        assert len(results) > 0
        assert any("tree" in r.name.lower() or "tree" in r.description.lower() for r in results)


class TestEngine:
    def test_render_simple_graph(self):
        engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
        schema = {
            "metadata": {"title": "Test Graph"},
            "layout": {"algorithm": "hierarchical"},
            "elements": {
                "nodes": [
                    {"id": "a", "label": "Start", "type": "start"},
                    {"id": "b", "label": "Process", "type": "process"},
                    {"id": "c", "label": "End", "type": "end"}
                ],
                "edges": [
                    {"id": "e1", "source": "a", "target": "b"},
                    {"id": "e2", "source": "b", "target": "c"}
                ]
            }
        }
        request = RenderRequest(schema=schema, export_format="svg")
        response = engine.render(request)
        assert response.success is True
        assert response.data is not None
        assert b"<svg" in response.data or b"svg" in response.data

    def test_render_invalid_schema(self):
        engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
        request = RenderRequest(schema={"invalid": True}, export_format="svg")
        response = engine.render(request)
        assert response.success is False

    def test_list_renderers(self):
        engine = UniversalDrawingEngine()
        renderers = engine.list_renderers()
        assert "svgwrite" in renderers
        assert "svg" in renderers["svgwrite"]

    def test_list_visualization_types(self):
        engine = UniversalDrawingEngine()
        types = engine.list_visualization_types()
        assert len(types) > 20

    def test_render_from_dot(self):
        engine = UniversalDrawingEngine(EngineConfig(cache_enabled=False))
        dot_source = "digraph { A -> B -> C }"
        request = RenderRequest(
            source=dot_source,
            source_format="dot",
            export_format="svg"
        )
        response = engine.render(request)
        assert response.success is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])