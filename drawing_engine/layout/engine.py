"""
Layout Engine - Automatic layout computation for all diagram types
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
import math
import random
from collections import defaultdict, deque

from drawing_engine.core.uvs import (
    UVSLayout, UVSNode, UVSEdge, UVSGroup, UVSElements,
    LayoutAlgorithm, LayoutDirection, Position, Size
)


class LayoutEngine(ABC):
    @abstractmethod
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        pass


class ForceDirectedLayout(LayoutEngine):
    def __init__(self):
        self.iterations = 500
        self.repulsion = 10000
        self.attraction = 0.1
        self.damping = 0.9
        self.min_distance = 10
        self.max_distance = 500
        self.gravity = 0.01

    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        node_map = {n.id: n for n in elements.nodes}
        edges = [(e.source, e.target) for e in elements.edges if e.source in node_map and e.target in node_map]

        for node in elements.nodes:
            if node.position.x == 0 and node.position.y == 0:
                node.position.x = random.uniform(100, canvas_width - 100)
                node.position.y = random.uniform(100, canvas_height - 100)

        for _ in range(self.iterations):
            forces = {n.id: Position() for n in elements.nodes}

            for node in elements.nodes:
                if node.locked:
                    continue
                for other in elements.nodes:
                    if node.id == other.id:
                        continue
                    dx = node.position.x - other.position.x
                    dy = node.position.y - other.position.y
                    dist = math.sqrt(dx * dx + dy * dy) or 0.01
                    force = self.repulsion / (dist * dist)
                    forces[node.id].x += (dx / dist) * force
                    forces[node.id].y += (dy / dist) * force

            for source_id, target_id in edges:
                source = node_map[source_id]
                target = node_map[target_id]
                if source.locked and target.locked:
                    continue
                dx = target.position.x - source.position.x
                dy = target.position.y - source.position.y
                dist = math.sqrt(dx * dx + dy * dy) or 0.01
                force = self.attraction * dist
                fx = (dx / dist) * force
                fy = (dy / dist) * force
                if not source.locked:
                    forces[source.id].x += fx
                    forces[source.id].y += fy
                if not target.locked:
                    forces[target.id].x -= fx
                    forces[target.id].y -= fy

            for node in elements.nodes:
                if node.locked:
                    continue
                fx = -node.position.x * self.gravity
                fy = -node.position.y * self.gravity
                forces[node.id].x += fx
                forces[node.id].y += fy

            max_disp = 0
            for node in elements.nodes:
                if node.locked:
                    continue
                disp_x = forces[node.id].x * self.damping
                disp_y = forces[node.id].y * self.damping
                node.position.x += disp_x
                node.position.y += disp_y
                node.position.x = max(50, min(canvas_width - 50, node.position.x))
                node.position.y = max(50, min(canvas_height - 50, node.position.y))
                max_disp = max(max_disp, math.sqrt(disp_x * disp_x + disp_y * disp_y))

            if max_disp < 0.1:
                break

        return elements


class HierarchicalLayout(LayoutEngine):
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        node_map = {n.id: n for n in elements.nodes}
        adj = defaultdict(list)
        reverse_adj = defaultdict(list)
        indegree = defaultdict(int)

        for edge in elements.edges:
            if edge.source in node_map and edge.target in node_map:
                adj[edge.source].append(edge.target)
                reverse_adj[edge.target].append(edge.source)
                indegree[edge.target] += 1

        levels = self._assign_levels(node_map, adj, indegree)
        self._position_nodes(node_map, levels, layout, canvas_width, canvas_height)
        self._route_edges(elements, node_map, layout)

        return elements

    def _assign_levels(
        self,
        node_map: dict[str, UVSNode],
        adj: dict[str, list[str]],
        indegree: dict[str, int]
    ) -> dict[int, list[str]]:
        levels = defaultdict(list)
        queue = deque([nid for nid in node_map if indegree[nid] == 0])

        for nid in queue:
            levels[0].append(nid)

        while queue:
            current = queue.popleft()
            current_level = next(lvl for lvl, nodes in levels.items() if current in nodes)
            for neighbor in adj[current]:
                indegree[neighbor] -= 1
                if indegree[neighbor] == 0:
                    levels[current_level + 1].append(neighbor)
                    queue.append(neighbor)

        for nid in node_map:
            if not any(nid in nodes for nodes in levels.values()):
                levels[0].append(nid)

        return levels

    def _position_nodes(
        self,
        node_map: dict[str, UVSNode],
        levels: dict[int, list[str]],
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ):
        num_levels = len(levels)
        if num_levels == 0:
            return

        level_height = (canvas_height - 100) / max(1, num_levels - 1) if num_levels > 1 else canvas_height / 2

        for level_idx, node_ids in levels.items():
            y = 50 + level_idx * level_height
            num_nodes = len(node_ids)
            if num_nodes == 0:
                continue

            total_width = sum(node_map[nid].size.width for nid in node_ids)
            spacing = (canvas_width - 100 - total_width) / (num_nodes + 1) if num_nodes > 1 else 0

            x = 50 + spacing
            for nid in node_ids:
                node = node_map[nid]
                if not node.locked:
                    node.position.x = x + node.size.width / 2
                    node.position.y = y
                x += node.size.width + spacing

    def _route_edges(
        self,
        elements: UVSElements,
        node_map: dict[str, UVSNode],
        layout: UVSLayout
    ):
        for edge in elements.edges:
            if edge.source not in node_map or edge.target not in node_map:
                continue
            source = node_map[edge.source]
            target = node_map[edge.target]

            if source.position.y < target.position.y:
                edge.waypoints = [
                    Position(source.position.x, source.position.y + source.size.height / 2),
                    Position(source.position.x, (source.position.y + target.position.y) / 2),
                    Position(target.position.x, (source.position.y + target.position.y) / 2),
                    Position(target.position.x, target.position.y - target.size.height / 2)
                ]
            else:
                edge.waypoints = [
                    Position(source.position.x, source.position.y - source.size.height / 2),
                    Position(target.position.x, target.position.y + target.size.height / 2)
                ]


class CircularLayout(LayoutEngine):
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        center_x = canvas_width / 2
        center_y = canvas_height / 2
        radius = min(canvas_width, canvas_height) * 0.4
        n = len(elements.nodes)

        for i, node in enumerate(elements.nodes):
            if node.locked:
                continue
            angle = (2 * math.pi * i) / n
            node.position.x = center_x + radius * math.cos(angle)
            node.position.y = center_y + radius * math.sin(angle)

        return elements


class TreeLayout(LayoutEngine):
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        node_map = {n.id: n for n in elements.nodes}
        children = defaultdict(list)
        parents = {}

        for edge in elements.edges:
            if edge.source in node_map and edge.target in node_map:
                children[edge.source].append(edge.target)
                parents[edge.target] = edge.source

        roots = [nid for nid in node_map if nid not in parents]
        if not roots:
            roots = list(node_map.keys())[:1]

        self._layout_tree(node_map, children, roots[0], 0, canvas_width, 50, canvas_height)

        return elements

    def _layout_tree(
        self,
        node_map: dict[str, UVSNode],
        children: dict[str, list[str]],
        root_id: str,
        depth: int,
        x_start: float,
        y: float,
        canvas_height: float
    ):
        if root_id not in node_map:
            return

        node = node_map[root_id]
        if node.locked:
            return

        child_list = children.get(root_id, [])
        if not child_list:
            node.position.x = x_start
            node.position.y = y
            return node.size.width

        child_widths = []
        for child_id in child_list:
            w = self._layout_tree(node_map, children, child_id, depth + 1, 0, y + 150, canvas_height)
            child_widths.append(w)

        total_width = sum(child_widths) + (len(child_list) - 1) * 50
        node.position.x = x_start + total_width / 2
        node.position.y = y

        x = x_start
        for i, child_id in enumerate(child_list):
            self._layout_tree(node_map, children, child_id, depth + 1, x, y + 150, canvas_height)
            x += child_widths[i] + 50

        return max(node.size.width, total_width)


class RadialLayout(LayoutEngine):
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        node_map = {n.id: n for n in elements.nodes}
        children = defaultdict(list)
        parents = {}

        for edge in elements.edges:
            if edge.source in node_map and edge.target in node_map:
                children[edge.source].append(edge.target)
                parents[edge.target] = edge.source

        roots = [nid for nid in node_map if nid not in parents]
        if not roots:
            roots = list(node_map.keys())[:1]

        center_x = canvas_width / 2
        center_y = canvas_height / 2

        self._layout_radial(node_map, children, roots[0], 0, center_x, center_y, 0, canvas_width / 3)

        return elements

    def _layout_radial(
        self,
        node_map: dict[str, UVSNode],
        children: dict[str, list[str]],
        node_id: str,
        depth: int,
        cx: float,
        cy: float,
        start_angle: float,
        radius: float
    ):
        if node_id not in node_map:
            return

        node = node_map[node_id]
        if node.locked:
            return

        child_list = children.get(node_id, [])

        if depth == 0:
            node.position.x = cx
            node.position.y = cy
        else:
            angle = start_angle
            node.position.x = cx + radius * depth * math.cos(angle)
            node.position.y = cy + radius * depth * math.sin(angle)

        if child_list:
            angle_step = 2 * math.pi / len(child_list)
            for i, child_id in enumerate(child_list):
                child_angle = start_angle + i * angle_step
                self._layout_radial(node_map, children, child_id, depth + 1, cx, cy, child_angle, radius)


class GridLayout(LayoutEngine):
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        n = len(elements.nodes)
        cols = int(math.ceil(math.sqrt(n)))
        rows = int(math.ceil(n / cols))

        cell_width = (canvas_width - 100) / cols
        cell_height = (canvas_height - 100) / rows

        for i, node in enumerate(elements.nodes):
            if node.locked:
                continue
            col = i % cols
            row = i // cols
            node.position.x = 50 + col * cell_width + cell_width / 2
            node.position.y = 50 + row * cell_height + cell_height / 2

        return elements


class OrthogonalLayout(LayoutEngine):
    def compute_layout(
        self,
        elements: UVSElements,
        layout: UVSLayout,
        canvas_width: float,
        canvas_height: float
    ) -> UVSElements:
        if not elements.nodes:
            return elements

        node_map = {n.id: n for n in elements.nodes}
        adj = defaultdict(list)

        for edge in elements.edges:
            if edge.source in node_map and edge.target in node_map:
                adj[edge.source].append(edge.target)

        visited = set()
        order = []

        def dfs(node_id):
            if node_id in visited:
                return
            visited.add(node_id)
            for neighbor in adj[node_id]:
                dfs(neighbor)
            order.append(node_id)

        for node_id in node_map:
            dfs(node_id)

        x = 50
        y = 50
        max_y = 0
        spacing = 150

        for node_id in reversed(order):
            node = node_map[node_id]
            if node.locked:
                continue
            node.position.x = x
            node.position.y = y
            y += spacing
            if y > canvas_height - 100:
                y = 50
                x += spacing
            max_y = max(max_y, node.position.y)

        self._route_orthogonal_edges(elements, node_map)

        return elements

    def _route_orthogonal_edges(
        self,
        elements: UVSElements,
        node_map: dict[str, UVSNode]
    ):
        for edge in elements.edges:
            if edge.source not in node_map or edge.target not in node_map:
                continue
            source = node_map[edge.source]
            target = node_map[edge.target]

            sx, sy = source.position.x, source.position.y
            tx, ty = target.position.x, target.position.y

            mid_x = (sx + tx) / 2
            edge.waypoints = [
                Position(sx, sy),
                Position(mid_x, sy),
                Position(mid_x, ty),
                Position(tx, ty)
            ]


def get_layout_engine(algorithm: LayoutAlgorithm) -> LayoutEngine:
    engines = {
        LayoutAlgorithm.FORCE_DIRECTED: ForceDirectedLayout(),
        LayoutAlgorithm.HIERARCHICAL: HierarchicalLayout(),
        LayoutAlgorithm.CIRCULAR: CircularLayout(),
        LayoutAlgorithm.TREE: TreeLayout(),
        LayoutAlgorithm.RADIAL_TREE: RadialLayout(),
        LayoutAlgorithm.GRID: GridLayout(),
        LayoutAlgorithm.DOT: HierarchicalLayout(),
        LayoutAlgorithm.NEATO: ForceDirectedLayout(),
        LayoutAlgorithm.FDP: ForceDirectedLayout(),
        LayoutAlgorithm.SFDP: ForceDirectedLayout(),
        LayoutAlgorithm.CIRCO: CircularLayout(),
        LayoutAlgorithm.TWOPI: RadialLayout(),
    }
    return engines.get(algorithm, ForceDirectedLayout())