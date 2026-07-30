"""
Graphviz renderer implementation
"""
from __future__ import annotations

from typing import Any
import graphviz
import io

from drawing_engine.renderers.base import Renderer, RenderOptions, RenderResult, ExportFormat
from drawing_engine.core.uvs import (
    UVSElements, UVSNode, UVSEdge, ShapeType, NodeType, EdgeType,
    LayoutDirection, UVSTheme
)


class GraphvizRenderer(Renderer):
    def __init__(self, engine: str = "dot"):
        self._engine = engine

    @property
    def name(self) -> str:
        return f"graphviz-{self._engine}"

    @property
    def supported_formats(self) -> list[ExportFormat]:
        return [ExportFormat.SVG, ExportFormat.PNG, ExportFormat.PDF]

    def render(self, elements: UVSElements, options: RenderOptions) -> RenderResult:
        dot = graphviz.Digraph(
            engine=self._engine,
            format=options.format.value,
            graph_attr={
                "dpi": str(options.dpi),
                "bgcolor": options.background,
                "margin": f"{options.margin / 72:.2f},{options.margin / 72:.2f}",
                "rankdir": self._get_rankdir(elements.layout.direction),
                "nodesep": f"{elements.layout.nodesep / 72:.2f}",
                "ranksep": f"{elements.layout.ranksep / 72:.2f}",
                "fontname": elements.theme.font_family,
                "fontsize": str(elements.theme.font_size),
                "splines": "ortho" if self._engine == "dot" else "true",
            }
        )

        node_attrs = {
            "fontname": elements.theme.font_family,
            "fontsize": str(elements.theme.font_size),
            "style": "filled,rounded",
        }
        dot.node_attr.update(node_attrs)

        edge_attrs = {
            "fontname": elements.theme.font_family,
            "fontsize": str(elements.theme.font_size - 2),
        }
        dot.edge_attr.update(edge_attrs)

        for node in elements.nodes:
            if not node.visible:
                continue
            attrs = self._node_to_graphviz(node, elements.theme)
            dot.node(node.id, **attrs)

        for edge in elements.edges:
            if not edge.visible:
                continue
            attrs = self._edge_to_graphviz(edge, elements.theme)
            dot.edge(edge.source, edge.target, **attrs)

        for group in elements.groups:
            if group.collapsed:
                continue
            with dot.subgraph(name=f"cluster_{group.id}") as sub:
                sub.attr(label=group.label, style="rounded,dashed", color="#94a3b8")
                for node_id in group.nodes:
                    sub.node(node_id)

        data = dot.pipe(format=options.format.value)

        return RenderResult(
            data=data,
            format=options.format,
            width=options.width,
            height=options.height,
            metadata={"engine": self._engine, "nodes": len(elements.nodes), "edges": len(elements.edges)}
        )

    def _node_to_graphviz(self, node: UVSNode, theme: UVSTheme) -> dict[str, str]:
        shape_map = {
            ShapeType.ELLIPSE: "ellipse",
            ShapeType.RECTANGLE: "box",
            ShapeType.ROUNDED_RECT: "box",
            ShapeType.DIAMOND: "diamond",
            ShapeType.HEXAGON: "hexagon",
            ShapeType.OCTAGON: "octagon",
            ShapeType.TRIANGLE: "triangle",
            ShapeType.INV_TRIANGLE: "invtriangle",
            ShapeType.PARALLELOGRAM: "parallelogram",
            ShapeType.TRAPEZOID: "trapezium",
            ShapeType.INV_TRAPEZOID: "invtrapezium",
            ShapeType.HOUSE: "house",
            ShapeType.PENTAGON: "pentagon",
            ShapeType.CIRCLE: "circle",
            ShapeType.DOUBLE_CIRCLE: "doublecircle",
            ShapeType.DOUBLE_OCTAGON: "doubleoctagon",
            ShapeType.TRIPLE_OCTAGON: "tripleoctagon",
            ShapeType.SQUARE: "square",
            ShapeType.STAR: "star",
            ShapeType.CLOUD: "cloud",
            ShapeType.CYLINDER: "cylinder",
            ShapeType.FOLDER: "folder",
            ShapeType.NOTE: "note",
            ShapeType.COMPONENT: "component",
            ShapeType.DATABASE: "cylinder",
            ShapeType.ACTOR: "actor",
            ShapeType.USECASE: "ellipse",
            ShapeType.STATE: "box",
            ShapeType.INITIAL: "circle",
            ShapeType.FINAL: "doublecircle",
        }

        node_type_shapes = {
            NodeType.START: "ellipse",
            NodeType.END: "doublecircle",
            NodeType.PROCESS: "box",
            NodeType.DECISION: "diamond",
            NodeType.INPUT: "parallelogram",
            NodeType.OUTPUT: "parallelogram",
            NodeType.DOCUMENT: "note",
            NodeType.DATABASE: "cylinder",
            NodeType.SUBROUTINE: "box",
            NodeType.PREPARATION: "hexagon",
            NodeType.CONNECTOR: "circle",
            NodeType.CLASS: "box",
            NodeType.INTERFACE: "box",
            NodeType.ACTOR: "actor",
            NodeType.USE_CASE: "ellipse",
            NodeType.STATE: "box",
            NodeType.INITIAL: "circle",
            NodeType.FINAL: "doublecircle",
            NodeType.CHOICE: "diamond",
            NodeType.FORK: "point",
            NodeType.JOIN: "point",
            NodeType.COMPONENT: "component",
            NodeType.NODE: "box",
            NodeType.ARTIFACT: "note",
            NodeType.DEVICE: "box",
            NodeType.ENTITY: "ellipse",
            NodeType.ATTRIBUTE: "ellipse",
            NodeType.RELATIONSHIP: "diamond",
            NodeType.GATEWAY: "diamond",
            NodeType.EVENT: "circle",
            NodeType.ACTIVITY: "box",
            NodeType.POOL: "box",
            NodeType.LANE: "box",
            NodeType.MESSAGE: "parallelogram",
            NodeType.DATA_STORE: "cylinder",
            NodeType.SERVICE: "box",
            NodeType.FUNCTION: "box",
            NodeType.PROCESS_STEP: "box",
            NodeType.MILESTONE: "diamond",
            NodeType.TASK: "box",
            NodeType.PHASE: "box",
            NodeType.TOPIC: "ellipse",
            NodeType.SUBTOPIC: "ellipse",
            NodeType.CENTRAL_IDEA: "circle",
            NodeType.BRANCH: "box",
            NodeType.LEAF: "ellipse",
            NodeType.GATE: "diamond",
            NodeType.WIRE: "box",
            NodeType.COMPONENT_PIN: "point",
            NodeType.POWER: "triangle",
            NodeType.GROUND: "invtriangle",
            NodeType.SIGNAL: "box",
            NodeType.ATOM: "circle",
            NodeType.BOND: "box",
            NodeType.MOLECULE: "ellipse",
            NodeType.REACTION: "diamond",
            NodeType.ENZYME: "hexagon",
            NodeType.PATHWAY: "box",
        }

        shape = shape_map.get(node.shape, "box")
        if node.type in node_type_shapes:
            shape = node_type_shapes[node.type]

        style = ["filled"]
        if node.style.stroke_dasharray:
            style.append("dashed")

        fill = node.style.fill
        stroke = node.style.stroke

        if node.type == NodeType.START:
            fill = "#22c55e"
        elif node.type == NodeType.END:
            fill = "#ef4444"
        elif node.type == NodeType.DECISION:
            fill = "#f59e0b"
        elif node.type in (NodeType.INITIAL, NodeType.FINAL):
            fill = "#000000"

        return {
            "label": node.label or node.id,
            "shape": shape,
            "style": ",".join(style),
            "fillcolor": fill,
            "color": stroke,
            "penwidth": str(node.style.stroke_width),
            "fontname": node.style.font_family,
            "fontsize": str(node.style.font_size),
            "fontcolor": "#1e293b",
            "width": str(node.size.width / 72),
            "height": str(node.size.height / 72),
            "fixedsize": "true",
            "tooltip": node.tooltip,
        }

    def _edge_to_graphviz(self, edge: UVSEdge, theme: UVSTheme) -> dict[str, str]:
        arrow_map = {
            EdgeType.DIRECTED: "normal",
            EdgeType.UNDIRECTED: "none",
            EdgeType.BIDIRECTIONAL: "both",
            EdgeType.DASHED: "normal",
            EdgeType.DOTTED: "normal",
            EdgeType.BOLD: "normal",
            EdgeType.TAPERED: "normal",
            EdgeType.ASSOCIATION: "normal",
            EdgeType.AGGREGATION: "diamond",
            EdgeType.COMPOSITION: "diamond",
            EdgeType.INHERITANCE: "empty",
            EdgeType.DEPENDENCY: "open",
            EdgeType.REALIZATION: "empty",
            EdgeType.GENERALIZATION: "empty",
            EdgeType.CONTAINMENT: "diamond",
            EdgeType.MESSAGE: "normal",
            EdgeType.CALL: "normal",
            EdgeType.RETURN: "open",
            EdgeType.ASYNC: "open",
            EdgeType.SYNC: "normal",
            EdgeType.SEQUENCE: "normal",
            EdgeType.FLOW: "normal",
            EdgeType.CONTROL: "normal",
            EdgeType.DATA: "normal",
            EdgeType.WIRE: "none",
            EdgeType.BUS: "none",
            EdgeType.SIGNAL: "normal",
            EdgeType.POWER: "normal",
            EdgeType.BOND: "none",
            EdgeType.REACTION_ARROW: "normal",
            EdgeType.CATALYSIS: "normal",
            EdgeType.CURVE: "normal",
            EdgeType.BEZIER: "normal",
            EdgeType.ORTHOGONAL: "normal",
            EdgeType.STRAIGHT: "normal",
        }

        style_map = {
            EdgeType.DASHED: "dashed",
            EdgeType.DOTTED: "dotted",
            EdgeType.BOLD: "bold",
        }

        style = style_map.get(edge.type, "solid")
        if edge.style.stroke_dasharray:
            style = "dashed"

        arrowhead = arrow_map.get(edge.type, "normal")

        return {
            "label": edge.label,
            "style": style,
            "color": edge.style.stroke,
            "penwidth": str(edge.style.stroke_width),
            "fontname": edge.style.font_family,
            "fontsize": str(edge.style.font_size),
            "fontcolor": "#475569",
            "arrowhead": arrowhead,
            "arrowtail": "none",
            "dir": "forward" if edge.type != EdgeType.UNDIRECTED else "none",
            "constraint": "true",
            "minlen": "1",
        }

    def _get_rankdir(self, direction) -> str:
        dir_map = {
            LayoutDirection.TB: "TB",
            LayoutDirection.LR: "LR",
            LayoutDirection.RL: "RL",
            LayoutDirection.BT: "BT",
        }
        return dir_map.get(str(direction), "TB")