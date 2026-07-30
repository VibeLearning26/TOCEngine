"""
SVGWrite renderer implementation - native SVG generation
"""
from __future__ import annotations

from typing import Any
import svgwrite
import math

from drawing_engine.renderers.base import Renderer, RenderOptions, RenderResult, ExportFormat
from drawing_engine.core.uvs import (
    UVSElements, UVSNode, UVSEdge, UVSGroup, UVSAnnotation,
    ShapeType, Position, Size
)


class SVGWriteRenderer(Renderer):
    @property
    def name(self) -> str:
        return "svgwrite"

    @property
    def supported_formats(self) -> list[ExportFormat]:
        return [ExportFormat.SVG]

    def render(self, elements: UVSElements, options: RenderOptions) -> RenderResult:
        dwg = svgwrite.Drawing(
            size=(f"{options.width}px", f"{options.height}px"),
            viewBox=f"0 0 {options.width} {options.height}",
            profile="full"
        )

        if options.background != "transparent" and not options.transparent:
            dwg.add(dwg.rect(
                insert=(0, 0),
                size=(options.width, options.height),
                fill=options.background
            ))

        self._add_defs(dwg)

        for group in elements.groups:
            if group.collapsed:
                continue
            self._render_group(dwg, group, elements)

        for edge in elements.edges:
            if edge.visible:
                self._render_edge(dwg, edge, elements)

        for node in elements.nodes:
            if node.visible:
                self._render_node(dwg, node)

        for annotation in elements.annotations:
            self._render_annotation(dwg, annotation)

        svg_string = dwg.tostring()
        data = svg_string.encode("utf-8")

        return RenderResult(
            data=data,
            format=ExportFormat.SVG,
            width=options.width,
            height=options.height,
            metadata={"renderer": "svgwrite", "nodes": len(elements.nodes), "edges": len(elements.edges)}
        )

    def _add_defs(self, dwg: svgwrite.Drawing):
        defs = dwg.defs

        marker = dwg.marker(
            id="arrowhead",
            insert=(0, 3),
            size=(6, 6),
            orient="auto",
            markerUnits="strokeWidth"
        )
        marker.add(dwg.path(
            d="M0,0 L0,6 L9,3 Z",
            fill="#333333"
        ))
        defs.add(marker)

        marker_start = dwg.marker(
            id="arrowtail",
            insert=(9, 3),
            size=(6, 6),
            orient="auto",
            markerUnits="strokeWidth"
        )
        marker_start.add(dwg.path(
            d="M9,0 L9,6 L0,3 Z",
            fill="#333333"
        ))
        defs.add(marker_start)

        diamond = dwg.marker(
            id="diamond",
            insert=(5, 5),
            size=(10, 10),
            orient="auto",
            markerUnits="strokeWidth"
        )
        diamond.add(dwg.polygon(
            points=[(5, 0), (10, 5), (5, 10), (0, 5)],
            fill="#333333"
        ))
        defs.add(diamond)

        empty = dwg.marker(
            id="empty",
            insert=(5, 5),
            size=(10, 10),
            orient="auto",
            markerUnits="strokeWidth"
        )
        empty.add(dwg.polygon(
            points=[(5, 0), (10, 5), (5, 10), (0, 5)],
            fill="none",
            stroke="#333333",
            stroke_width=1.5
        ))
        defs.add(empty)

    def _render_node(self, dwg: svgwrite.Drawing, node: UVSNode):
        x = node.position.x - node.size.width / 2
        y = node.position.y - node.size.height / 2

        shape = self._create_shape(dwg, node, x, y)

        if node.style.fill and node.style.fill != "none":
            shape.fill(node.style.fill)
        if node.style.stroke and node.style.stroke != "none":
            shape.stroke(node.style.stroke, width=node.style.stroke_width)

        if node.style.stroke_dasharray:
            shape.dasharray(node.style.stroke_dasharray.split(","))

        if node.style.opacity < 1.0:
            shape.opacity(node.style.opacity)

        dwg.add(shape)

        if node.label:
            text = dwg.text(
                node.label,
                insert=(node.position.x, node.position.y + node.style.font_size / 3),
                text_anchor=node.style.text_anchor,
                font_family=node.style.font_family,
                font_size=f"{node.style.font_size}px",
                font_weight=node.style.font_weight,
                font_style=node.style.font_style,
                fill="#1e293b"
            )
            if node.style.opacity < 1.0:
                text.opacity(node.style.opacity)
            dwg.add(text)

        if node.tooltip:
            title = dwg.title(node.tooltip)
            shape.add(title)

    def _create_shape(self, dwg: svgwrite.Drawing, node: UVSNode, x: float, y: float):
        w, h = node.size.width, node.size.height
        r = min(w, h) * 0.2

        shape_map = {
            ShapeType.ELLIPSE: lambda: dwg.ellipse(
                center=(node.position.x, node.position.y),
                r=(w / 2, h / 2)
            ),
            ShapeType.RECTANGLE: lambda: dwg.rect(
                insert=(x, y), size=(w, h)
            ),
            ShapeType.ROUNDED_RECT: lambda: dwg.rect(
                insert=(x, y), size=(w, h), rx=r, ry=r
            ),
            ShapeType.DIAMOND: lambda: dwg.polygon(
                points=[
                    (node.position.x, y),
                    (x + w, node.position.y),
                    (node.position.x, y + h),
                    (x, node.position.y)
                ]
            ),
            ShapeType.HEXAGON: lambda: dwg.polygon(
                points=self._hexagon_points(node.position.x, node.position.y, w / 2)
            ),
            ShapeType.OCTAGON: lambda: dwg.polygon(
                points=self._octagon_points(node.position.x, node.position.y, w / 2)
            ),
            ShapeType.TRIANGLE: lambda: dwg.polygon(
                points=[
                    (node.position.x, y),
                    (x + w, y + h),
                    (x, y + h)
                ]
            ),
            ShapeType.INV_TRIANGLE: lambda: dwg.polygon(
                points=[
                    (node.position.x, y + h),
                    (x, y),
                    (x + w, y)
                ]
            ),
            ShapeType.PARALLELOGRAM: lambda: dwg.polygon(
                points=[
                    (x + w * 0.2, y),
                    (x + w, y),
                    (x + w * 0.8, y + h),
                    (x, y + h)
                ]
            ),
            ShapeType.TRAPEZOID: lambda: dwg.polygon(
                points=[
                    (x + w * 0.2, y),
                    (x + w * 0.8, y),
                    (x + w, y + h),
                    (x, y + h)
                ]
            ),
            ShapeType.CIRCLE: lambda: dwg.circle(
                center=(node.position.x, node.position.y),
                r=min(w, h) / 2
            ),
            ShapeType.SQUARE: lambda: dwg.rect(
                insert=(x, y), size=(w, w)
            ),
            ShapeType.CLOUD: lambda: dwg.path(
                d=self._cloud_path(node.position.x, node.position.y, w, h)
            ),
            ShapeType.CYLINDER: lambda: dwg.path(
                d=self._cylinder_path(x, y, w, h)
            ),
            ShapeType.FOLDER: lambda: dwg.path(
                d=self._folder_path(x, y, w, h)
            ),
            ShapeType.NOTE: lambda: dwg.path(
                d=self._note_path(x, y, w, h)
            ),
            ShapeType.DOUBLE_CIRCLE: lambda: dwg.g(
                id=f"double_circle_{node.id}"
            ),
        }

        creator = shape_map.get(node.shape, lambda: dwg.rect(insert=(x, y), size=(w, h), rx=r, ry=r))
        return creator()

    def _hexagon_points(self, cx: float, cy: float, r: float):
        points = []
        for i in range(6):
            angle = math.pi / 3 * i
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        return points

    def _octagon_points(self, cx: float, cy: float, r: float):
        points = []
        for i in range(8):
            angle = math.pi / 4 * i
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        return points

    def _cloud_path(self, cx: float, cy: float, w: float, h: float):
        r = min(w, h) / 6
        return (
            f"M {cx - w/2} {cy} "
            f"Q {cx - w/2} {cy - h/3} {cx - w/4} {cy - h/2} "
            f"Q {cx} {cy - h/2} {cx + w/4} {cy - h/2} "
            f"Q {cx + w/2} {cy - h/3} {cx + w/2} {cy} "
            f"Q {cx + w/2} {cy + h/3} {cx + w/4} {cy + h/2} "
            f"Q {cx} {cy + h/2} {cx - w/4} {cy + h/2} "
            f"Q {cx - w/2} {cy + h/3} {cx - w/2} {cy} Z"
        )

    def _cylinder_path(self, x: float, y: float, w: float, h: float):
        r = w / 2
        cx = x + r
        return (
            f"M {x} {y} "
            f"Q {cx} {y - h * 0.1} {x + w} {y} "
            f"L {x + w} {y + h} "
            f"Q {cx} {y + h + h * 0.1} {x} {y + h} "
            f"Q {cx} {y - h * 0.1} {x} {y} Z"
        )

    def _folder_path(self, x: float, y: float, w: float, h: float):
        tab_w = w * 0.3
        tab_h = h * 0.15
        return (
            f"M {x} {y + tab_h} "
            f"L {x + w * 0.2} {y + tab_h} "
            f"L {x + w * 0.2 + tab_w} {y} "
            f"L {x + w} {y} "
            f"L {x + w} {y + h} "
            f"L {x} {y + h} Z"
        )

    def _note_path(self, x: float, y: float, w: float, h: float):
        fold = w * 0.2
        return (
            f"M {x} {y} "
            f"L {x + w - fold} {y} "
            f"L {x + w} {y + fold} "
            f"L {x + w} {y + h} "
            f"L {x} {y + h} Z"
        )

    def _render_edge(self, dwg: svgwrite.Drawing, edge: UVSEdge, elements: UVSElements):
        source = next((n for n in elements.nodes if n.id == edge.source), None)
        target = next((n for n in elements.nodes if n.id == edge.target), None)

        if not source or not target:
            return

        if edge.waypoints:
            points = [(p.x, p.y) for p in edge.waypoints]
        else:
            sx, sy = self._get_connection_point(source, edge.source_port, target.position)
            tx, ty = self._get_connection_point(target, edge.target_port, source.position, reverse=True)
            points = [(sx, sy), (tx, ty)]

        if edge.type in ["orthogonal", "ortho"] and len(points) == 2:
            mid_x = (points[0][0] + points[1][0]) / 2
            points = [
                points[0],
                (mid_x, points[0][1]),
                (mid_x, points[1][1]),
                points[1]
            ]

        path_data = "M " + " L ".join(f"{x},{y}" for x, y in points)

        path = dwg.path(
            d=path_data,
            fill="none",
            stroke=edge.style.stroke or "#333333",
            stroke_width=edge.style.stroke_width,
            opacity=edge.style.opacity
        )

        if edge.style.stroke_dasharray:
            path["stroke-dasharray"] = edge.style.stroke_dasharray

        if edge.type in ["directed", "flow", "control", "data", "call", "message", "signal", "wire", "reaction_arrow"]:
            path["marker-end"] = "url(#arrowhead)"
        elif edge.type == "bidirectional":
            path["marker-start"] = "url(#arrowtail)"
            path["marker-end"] = "url(#arrowhead)"
        elif edge.type in ["aggregation", "composition"]:
            path["marker-end"] = "url(#diamond)"
        elif edge.type in ["inheritance", "generalization", "realization"]:
            path["marker-end"] = "url(#empty)"

        dwg.add(path)

        if edge.label:
            mid_idx = int(len(points) * edge.label_position)
            if mid_idx >= len(points):
                mid_idx = len(points) - 1
            if mid_idx < 0:
                mid_idx = 0
            mx, my = points[mid_idx]
            text = dwg.text(
                edge.label,
                insert=(mx, my - 5),
                text_anchor="middle",
                font_family=edge.style.font_family,
                font_size=f"{edge.style.font_size}px",
                fill="#475569"
            )
            dwg.add(text)

    def _get_connection_point(self, node: UVSNode, port: str, target_pos: Position, reverse: bool = False):
        cx, cy = node.position.x, node.position.y
        w, h = node.size.width, node.size.height

        if port:
            port_map = {
                "n": (cx, cy - h / 2), "s": (cx, cy + h / 2),
                "e": (cx + w / 2, cy), "w": (cx - w / 2, cy),
                "ne": (cx + w / 2, cy - h / 2), "nw": (cx - w / 2, cy - h / 2),
                "se": (cx + w / 2, cy + h / 2), "sw": (cx - w / 2, cy + h / 2),
                "center": (cx, cy)
            }
            return port_map.get(port, (cx, cy))

        dx = target_pos.x - cx
        dy = target_pos.y - cy

        if abs(dx) * h > abs(dy) * w:
            return (cx + (w / 2 if dx > 0 else -w / 2), cy)
        else:
            return (cx, cy + (h / 2 if dy > 0 else -h / 2))

    def _render_group(self, dwg: svgwrite.Drawing, group: UVSGroup, elements: UVSElements):
        nodes_in_group = [n for n in elements.nodes if n.id in group.nodes]
        if not nodes_in_group:
            return

        min_x = min(n.position.x - n.size.width / 2 for n in nodes_in_group)
        max_x = max(n.position.x + n.size.width / 2 for n in nodes_in_group)
        min_y = min(n.position.y - n.size.height / 2 for n in nodes_in_group)
        max_y = max(n.position.y + n.size.height / 2 for n in nodes_in_group)

        padding = 20
        rect = dwg.rect(
            insert=(min_x - padding, min_y - padding),
            size=(max_x - min_x + 2 * padding, max_y - min_y + 2 * padding),
            rx=8, ry=8,
            fill="none",
            stroke=group.style.stroke or "#94a3b8",
            stroke_width=group.style.stroke_width,
            stroke_dasharray="5,5",
            opacity=group.style.opacity
        )
        dwg.add(rect)

        if group.label:
            text = dwg.text(
                group.label,
                insert=(min_x, min_y - padding - 5),
                font_family=group.style.font_family,
                font_size=f"{group.style.font_size}px",
                fill=group.style.stroke or "#94a3b8"
            )
            dwg.add(text)

    def _render_annotation(self, dwg: svgwrite.Drawing, annotation: UVSAnnotation):
        if annotation.type == "text":
            text = dwg.text(
                annotation.content,
                insert=(annotation.position.x, annotation.position.y),
                font_family=annotation.style.font_family,
                font_size=f"{annotation.style.font_size}px",
                fill=annotation.style.stroke or "#333333"
            )
            dwg.add(text)
        elif annotation.type == "callout":
            box = dwg.rect(
                insert=(annotation.position.x, annotation.position.y),
                size=(200, 60),
                rx=4, ry=4,
                fill=annotation.style.fill or "#fef3c7",
                stroke=annotation.style.stroke or "#f59e0b",
                stroke_width=annotation.style.stroke_width
            )
            dwg.add(box)
            text = dwg.text(
                annotation.content,
                insert=(annotation.position.x + 10, annotation.position.y + 25),
                font_family=annotation.style.font_family,
                font_size=f"{annotation.style.font_size}px",
                fill="#1e293b"
            )
            dwg.add(text)


import io