"""
Schema converters - convert DOT, Mermaid, PlantUML to Universal Visual Schema
"""
from __future__ import annotations

import re
import json
from typing import Any

from drawing_engine.core.uvs import (
    UniversalVisualSchema, UVSNode, UVSEdge, UVSGroup,
    NodeType, EdgeType, ShapeType, Position, Size, Style,
    UVSLayout, UVSTheme, UVSCanvas, UVSElements, LayoutAlgorithm, LayoutDirection
)


class DOTConverter:
    def to_uvs(self, dot_source: str) -> UniversalVisualSchema:
        schema = UniversalVisualSchema()
        schema.metadata = {"title": "DOT Import", "source_format": "dot"}

        is_directed = "digraph" in dot_source.lower()

        node_pattern = re.compile(
            r'(\w+)\s*\[([^\]]*)\]', re.MULTILINE
        )
        edge_pattern = re.compile(
            r'(\w+)\s*->?\s*(\w+)\s*(?:\[([^\]]*)\])?', re.MULTILINE
        )

        for match in node_pattern.finditer(dot_source):
            node_id = match.group(1)
            attrs_str = match.group(2)
            attrs = self._parse_attrs(attrs_str)

            node = UVSNode(
                id=node_id,
                label=attrs.get("label", node_id),
                shape=self._map_shape(attrs.get("shape", "box")),
                style=Style(
                    fill=attrs.get("fillcolor", attrs.get("color", "#ffffff")),
                    stroke=attrs.get("color", "#333333"),
                    font_size=float(attrs.get("fontsize", 14)),
                    font_family=attrs.get("fontname", "system-ui, sans-serif")
                )
            )
            schema.elements.nodes.append(node)

        for match in edge_pattern.finditer(dot_source):
            source = match.group(1)
            target = match.group(2)
            attrs_str = match.group(3) or ""
            attrs = self._parse_attrs(attrs_str)

            edge = UVSEdge(
                id=f"edge_{source}_{target}",
                source=source,
                target=target,
                label=attrs.get("label", ""),
                type=EdgeType.DIRECTED if is_directed else EdgeType.UNDIRECTED,
                style=Style(
                    stroke=attrs.get("color", "#333333"),
                    stroke_width=float(attrs.get("penwidth", 1)),
                    font_size=float(attrs.get("fontsize", 12))
                )
            )
            schema.elements.edges.append(edge)

        existing_ids = {n.id for n in schema.elements.nodes}
        for edge in schema.elements.edges:
            if edge.source not in existing_ids:
                schema.elements.nodes.append(UVSNode(id=edge.source, label=edge.source))
                existing_ids.add(edge.source)
            if edge.target not in existing_ids:
                schema.elements.nodes.append(UVSNode(id=edge.target, label=edge.target))
                existing_ids.add(edge.target)

        rankdir = self._extract_graph_attr(dot_source, "rankdir")
        if rankdir:
            schema.layout.direction = LayoutDirection(rankdir)

        return schema

    def _parse_attrs(self, attrs_str: str) -> dict[str, str]:
        attrs = {}
        pattern = re.compile(r'(\w+)\s*=\s*"([^"]*)"|(\w+)\s*=\s*(\S+)')
        for match in pattern.finditer(attrs_str):
            if match.group(1):
                attrs[match.group(1)] = match.group(2)
            else:
                attrs[match.group(3)] = match.group(4).rstrip(",")
        return attrs

    def _map_shape(self, shape: str) -> ShapeType:
        shape_map = {
            "box": ShapeType.RECTANGLE,
            "ellipse": ShapeType.ELLIPSE,
            "circle": ShapeType.CIRCLE,
            "diamond": ShapeType.DIAMOND,
            "hexagon": ShapeType.HEXAGON,
            "octagon": ShapeType.OCTAGON,
            "triangle": ShapeType.TRIANGLE,
            "invtriangle": ShapeType.INV_TRIANGLE,
            "parallelogram": ShapeType.PARALLELOGRAM,
            "trapezium": ShapeType.TRAPEZOID,
            "house": ShapeType.HOUSE,
            "pentagon": ShapeType.PENTAGON,
            "doublecircle": ShapeType.DOUBLE_CIRCLE,
            "doubleoctagon": ShapeType.DOUBLE_OCTAGON,
            "tripleoctagon": ShapeType.TRIPLE_OCTAGON,
            "square": ShapeType.SQUARE,
            "star": ShapeType.STAR,
            "cloud": ShapeType.CLOUD,
            "cylinder": ShapeType.CYLINDER,
            "folder": ShapeType.FOLDER,
            "note": ShapeType.NOTE,
            "component": ShapeType.COMPONENT,
            "point": ShapeType.CIRCLE,
        }
        return shape_map.get(shape.lower(), ShapeType.ROUNDED_RECT)

    def _extract_graph_attr(self, dot_source: str, attr_name: str) -> str | None:
        pattern = re.compile(rf'{attr_name}\s*=\s*"?(\w+)"?')
        match = pattern.search(dot_source)
        return match.group(1) if match else None


class MermaidConverter:
    def to_uvs(self, mermaid_source: str) -> UniversalVisualSchema:
        schema = UniversalVisualSchema()
        schema.metadata = {"title": "Mermaid Import", "source_format": "mermaid"}

        lines = mermaid_source.strip().split("\n")
        diagram_type = lines[0].strip().lower() if lines else ""

        if "flowchart" in diagram_type or "graph" in diagram_type:
            self._parse_flowchart(lines[1:], schema)
        elif "sequencediagram" in diagram_type.replace(" ", ""):
            self._parse_sequence(lines[1:], schema)
        elif "classdiagram" in diagram_type.replace(" ", ""):
            self._parse_class(lines[1:], schema)
        elif "statediagram" in diagram_type.replace(" ", ""):
            self._parse_state(lines[1:], schema)
        elif "erdiagram" in diagram_type.replace(" ", ""):
            self._parse_er(lines[1:], schema)
        elif "mindmap" in diagram_type:
            self._parse_mindmap(lines[1:], schema)

        return schema

    def _parse_flowchart(self, lines: list[str], schema: UniversalVisualSchema):
        direction = "TB"
        for line in lines:
            line = line.strip()
            if not line or line.startswith("%%"):
                continue

            dir_match = re.match(r'^(TD|TB|BT|LR|RL)\s*$', line)
            if dir_match:
                direction = dir_match.group(1)
                continue

            edge_match = re.match(r'(\w+)(?:\[([^\]]*)\]|\(([^\)]*)\)|\{([^\}]*)\})?\s*-->(?:\|([^\|]*)\|)?\s*(\w+)(?:\[([^\]]*)\]|\(([^\)]*)\)|\{([^\}]*)\})?', line)
            if edge_match:
                source_id = edge_match.group(1)
                source_label = edge_match.group(2) or edge_match.group(3) or edge_match.group(4) or source_id
                edge_label = edge_match.group(5) or ""
                target_id = edge_match.group(6)
                target_label = edge_match.group(7) or edge_match.group(8) or edge_match.group(9) or target_id

                self._ensure_node(schema, source_id, source_label)
                self._ensure_node(schema, target_id, target_label)

                edge = UVSEdge(
                    id=f"edge_{source_id}_{target_id}",
                    source=source_id,
                    target=target_id,
                    label=edge_label,
                    type=EdgeType.DIRECTED
                )
                schema.elements.edges.append(edge)
                continue

            node_match = re.match(r'(\w+)\[([^\]]*)\]', line)
            if node_match:
                self._ensure_node(schema, node_match.group(1), node_match.group(2))

        schema.layout.direction = LayoutDirection(direction)

    def _parse_sequence(self, lines: list[str], schema: UniversalVisualSchema):
        actors = []
        for line in lines:
            line = line.strip()
            if not line or line.startswith("%%"):
                continue

            actor_match = re.match(r'participant\s+(\w+)(?:\s+as\s+(.+))?', line)
            if actor_match:
                actor_id = actor_match.group(1)
                actor_label = actor_match.group(2) or actor_id
                if actor_id not in actors:
                    actors.append(actor_id)
                    node = UVSNode(
                        id=actor_id,
                        label=actor_label,
                        type=NodeType.ACTOR,
                        shape=ShapeType.RECTANGLE
                    )
                    schema.elements.nodes.append(node)
                continue

            msg_match = re.match(r'(\w+)\s*->>?\s*(\w+)\s*:\s*(.+)', line)
            if msg_match:
                source = msg_match.group(1)
                target = msg_match.group(2)
                label = msg_match.group(3)

                self._ensure_node(schema, source, source)
                self._ensure_node(schema, target, target)

                edge = UVSEdge(
                    id=f"msg_{source}_{target}_{len(schema.elements.edges)}",
                    source=source,
                    target=target,
                    label=label,
                    type=EdgeType.MESSAGE
                )
                schema.elements.edges.append(edge)

    def _parse_class(self, lines: list[str], schema: UniversalVisualSchema):
        for line in lines:
            line = line.strip()
            if not line or line.startswith("%%"):
                continue

            class_match = re.match(r'class\s+(\w+)', line)
            if class_match:
                self._ensure_node(schema, class_match.group(1), class_match.group(1), NodeType.CLASS)
                continue

            rel_match = re.match(r'(\w+)\s*([<|o*]+)--([<|o*]+)\s*(\w+)', line)
            if rel_match:
                source = rel_match.group(1)
                target = rel_match.group(4)
                self._ensure_node(schema, source, source, NodeType.CLASS)
                self._ensure_node(schema, target, target, NodeType.CLASS)

                edge = UVSEdge(
                    id=f"rel_{source}_{target}",
                    source=source,
                    target=target,
                    type=EdgeType.ASSOCIATION
                )
                schema.elements.edges.append(edge)

    def _parse_state(self, lines: list[str], schema: UniversalVisualSchema):
        for line in lines:
            line = line.strip()
            if not line or line.startswith("%%"):
                continue

            trans_match = re.match(r'(\w+)\s*-->\s*(\w+)\s*(?::\s*(.+))?', line)
            if trans_match:
                source = trans_match.group(1)
                target = trans_match.group(2)
                label = trans_match.group(3) or ""

                self._ensure_node(schema, source, source, NodeType.STATE)
                self._ensure_node(schema, target, target, NodeType.STATE)

                edge = UVSEdge(
                    id=f"trans_{source}_{target}",
                    source=source,
                    target=target,
                    label=label,
                    type=EdgeType.DIRECTED
                )
                schema.elements.edges.append(edge)

    def _parse_er(self, lines: list[str], schema: UniversalVisualSchema):
        for line in lines:
            line = line.strip()
            if not line or line.startswith("%%"):
                continue

            rel_match = re.match(r'(\w+)\s*\|\|--\|\|\s*(\w+)\s*:\s*(.+)', line)
            if rel_match:
                source = rel_match.group(1)
                target = rel_match.group(2)
                label = rel_match.group(3)

                self._ensure_node(schema, source, source, NodeType.ENTITY)
                self._ensure_node(schema, target, target, NodeType.ENTITY)

                edge = UVSEdge(
                    id=f"er_{source}_{target}",
                    source=source,
                    target=target,
                    label=label,
                    type=EdgeType.ASSOCIATION
                )
                schema.elements.edges.append(edge)

    def _parse_mindmap(self, lines: list[str], schema: UniversalVisualSchema):
        root_id = "root"
        for line in lines:
            if not line.strip():
                continue
            indent = len(line) - len(line.lstrip())
            text = line.strip()
            node_id = f"mm_{len(schema.elements.nodes)}"

            if indent == 0:
                root_id = node_id
                node = UVSNode(id=node_id, label=text, type=NodeType.CENTRAL_IDEA, shape=ShapeType.CIRCLE)
            else:
                node = UVSNode(id=node_id, label=text, type=NodeType.TOPIC, shape=ShapeType.ELLIPSE)

            schema.elements.nodes.append(node)

            if node_id != root_id:
                parent_idx = max(0, len(schema.elements.nodes) - 2)
                parent_id = schema.elements.nodes[parent_idx].id if schema.elements.nodes else root_id
                edge = UVSEdge(
                    id=f"mm_edge_{parent_id}_{node_id}",
                    source=parent_id,
                    target=node_id,
                    type=EdgeType.UNDIRECTED
                )
                schema.elements.edges.append(edge)

        schema.layout.algorithm = LayoutAlgorithm.RADIAL_TREE

    def _ensure_node(self, schema: UniversalVisualSchema, node_id: str, label: str, node_type: NodeType = NodeType.DEFAULT):
        existing = [n for n in schema.elements.nodes if n.id == node_id]
        if not existing:
            node = UVSNode(id=node_id, label=label, type=node_type)
            schema.elements.nodes.append(node)


class PlantUMLConverter:
    def to_uvs(self, plantuml_source: str) -> UniversalVisualSchema:
        schema = UniversalVisualSchema()
        schema.metadata = {"title": "PlantUML Import", "source_format": "plantuml"}

        lines = plantuml_source.strip().split("\n")

        for line in lines:
            line = line.strip()
            if not line or line.startswith("'") or line.startswith("@"):
                continue

            if line.startswith("class ") or line.startswith("interface "):
                parts = line.split()
                node_type = NodeType.CLASS if parts[0] == "class" else NodeType.INTERFACE
                self._ensure_node(schema, parts[1], parts[1], node_type)

            elif "-->" in line or "->" in line or "..>" in line or "--|>" in line:
                self._parse_plantuml_relation(line, schema)

            elif line.startswith("state "):
                parts = line.split()
                if len(parts) >= 2:
                    self._ensure_node(schema, parts[1], parts[1], NodeType.STATE)

            elif ":" in line and ("participant" in line or "actor" in line):
                parts = line.split()
                if len(parts) >= 2:
                    node_type = NodeType.ACTOR if "actor" in line else NodeType.ACTOR
                    self._ensure_node(schema, parts[1], parts[1], node_type)

        return schema

    def _parse_plantuml_relation(self, line: str, schema: UniversalVisualSchema):
        patterns = [
            (r'(\w+)\s*--\|>\s*(\w+)', EdgeType.INHERITANCE),
            (r'(\w+)\s*\.\.\|>\s*(\w+)', EdgeType.REALIZATION),
            (r'(\w+)\s*-->\s*(\w+)', EdgeType.DIRECTED),
            (r'(\w+)\s*->\s*(\w+)', EdgeType.DIRECTED),
            (r'(\w+)\s*\.\.>\s*(\w+)', EdgeType.DEPENDENCY),
            (r'(\w+)\s*--\s*(\w+)', EdgeType.ASSOCIATION),
            (r'(\w+)\s*o--\s*(\w+)', EdgeType.AGGREGATION),
            (r'(\w+)\s*\*--\s*(\w+)', EdgeType.COMPOSITION),
        ]

        for pattern, edge_type in patterns:
            match = re.search(pattern, line)
            if match:
                source = match.group(1)
                target = match.group(2)
                self._ensure_node(schema, source, source)
                self._ensure_node(schema, target, target)

                label_match = re.search(r':\s*(.+)$', line)
                label = label_match.group(1).strip() if label_match else ""

                edge = UVSEdge(
                    id=f"puml_{source}_{target}",
                    source=source,
                    target=target,
                    label=label,
                    type=edge_type
                )
                schema.elements.edges.append(edge)
                break

    def _ensure_node(self, schema: UniversalVisualSchema, node_id: str, label: str, node_type: NodeType = NodeType.DEFAULT):
        existing = [n for n in schema.elements.nodes if n.id == node_id]
        if not existing:
            node = UVSNode(id=node_id, label=label, type=node_type)
            schema.elements.nodes.append(node)


class SchemaConverterFactory:
    @staticmethod
    def get_converter(format_type: str):
        converters = {
            "dot": DOTConverter(),
            "graphviz": DOTConverter(),
            "mermaid": MermaidConverter(),
            "plantuml": PlantUMLConverter(),
        }
        converter = converters.get(format_type.lower())
        if not converter:
            raise ValueError(f"No converter available for format: {format_type}")
        return converter

    @staticmethod
    def convert(source: str, format_type: str) -> UniversalVisualSchema:
        converter = SchemaConverterFactory.get_converter(format_type)
        return converter.to_uvs(source)