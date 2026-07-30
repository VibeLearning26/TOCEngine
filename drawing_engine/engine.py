"""
Universal Drawing Engine - Main orchestrator
"""
from __future__ import annotations

import json
import time
from typing import Any
from dataclasses import dataclass

from drawing_engine.core.uvs import (
    UniversalVisualSchema, UVSNode, UVSEdge, UVSGroup,
    NodeType, EdgeType, ShapeType, Position, Size, Style,
    UVSLayout, UVSTheme, UVSCanvas, UVSElements,
    LayoutAlgorithm, LayoutDirection
)
from drawing_engine.layout.engine import get_layout_engine, UVSElements as LayoutElements
from drawing_engine.renderers.base import RenderOptions, RenderResult, ExportFormat
from drawing_engine.export.manager import ExportManager
from drawing_engine.cache.manager import RenderCache
from drawing_engine.security.sandbox import SecurityConfig, InputValidator, Sandbox, ExecutionTimeout
from drawing_engine.registry.types import VisualizationRegistry, VisualizationCategory
from drawing_engine.schemas.converters import SchemaConverterFactory


@dataclass
class EngineConfig:
    security: SecurityConfig = None
    cache_enabled: bool = True
    cache_backend: str = "disk"
    cache_max_size_mb: int = 500
    default_renderer: str = "graphviz-dot"
    default_format: str = "svg"
    default_dpi: int = 150
    default_width: float = 600
    default_height: float = 350

    def __post_init__(self):
        if self.security is None:
            self.security = SecurityConfig()


@dataclass
class RenderRequest:
    schema: dict[str, Any] = None
    source: str = None
    source_format: str = None
    visualization_type: str = None
    export_format: str = "svg"
    renderer: str = None
    width: float = 1200
    height: float = 800
    dpi: int = 150
    theme: str = "light"
    layout_algorithm: str = None
    options: dict[str, Any] = None


@dataclass
class RenderResponse:
    success: bool
    data: bytes = None
    format: str = None
    width: float = 0
    height: float = 0
    metadata: dict[str, Any] = None
    error: str = None
    render_time_ms: float = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "format": self.format,
            "width": self.width,
            "height": self.height,
            "metadata": self.metadata or {},
            "error": self.error,
            "render_time_ms": round(self.render_time_ms, 2),
            "data_size_bytes": len(self.data) if self.data else 0
        }


class UniversalDrawingEngine:
    def __init__(self, config: EngineConfig = None):
        self.config = config or EngineConfig()
        self._export_manager = ExportManager()
        self._cache = RenderCache({
            "enabled": self.config.cache_enabled,
            "backend": self.config.cache_backend,
            "max_size_mb": self.config.cache_max_size_mb
        })
        self._validator = InputValidator(self.config.security)
        self._registry = VisualizationRegistry()

    def render(self, request: RenderRequest) -> RenderResponse:
        start_time = time.time()

        try:
            uvs = self._resolve_schema(request)

            errors = self._validator.validate_schema(uvs.to_dict())
            if errors:
                return RenderResponse(
                    success=False,
                    error="; ".join(errors),
                    render_time_ms=(time.time() - start_time) * 1000
                )

            self._apply_layout(uvs, request)

            cache_key_data = {
                "schema": uvs.to_dict(),
                "format": request.export_format,
                "renderer": request.renderer or self.config.default_renderer,
                "width": request.width,
                "height": request.height,
                "dpi": request.dpi
            }

            cached = self._cache.get(
                cache_key_data,
                {"format": request.export_format},
                request.renderer or self.config.default_renderer
            )
            if cached:
                return RenderResponse(
                    success=True,
                    data=cached,
                    format=request.export_format,
                    width=request.width,
                    height=request.height,
                    metadata={"cached": True},
                    render_time_ms=(time.time() - start_time) * 1000
                )

            options = RenderOptions(
                width=request.width,
                height=request.height,
                dpi=request.dpi,
                background=self._get_background(request.theme),
                format=ExportFormat(request.export_format),
                theme=request.theme
            )

            elements = self._uvs_to_elements(uvs)

            result = self._export_manager.export(
                elements,
                options,
                request.renderer or self.config.default_renderer
            )

            self._cache.set(
                cache_key_data,
                {"format": request.export_format},
                request.renderer or self.config.default_renderer,
                result.data,
                result.metadata
            )

            return RenderResponse(
                success=True,
                data=result.data,
                format=result.format.value,
                width=result.width,
                height=result.height,
                metadata=result.metadata,
                render_time_ms=(time.time() - start_time) * 1000
            )

        except Exception as e:
            return RenderResponse(
                success=False,
                error=str(e),
                render_time_ms=(time.time() - start_time) * 1000
            )

    def render_batch(self, requests: list[RenderRequest]) -> list[RenderResponse]:
        return [self.render(req) for req in requests]

    def _resolve_schema(self, request: RenderRequest) -> UniversalVisualSchema:
        if request.schema:
            return UniversalVisualSchema.from_dict(request.schema)

        if request.source and request.source_format:
            return SchemaConverterFactory.convert(request.source, request.source_format)

        raise ValueError("No schema or source provided")

    def _apply_layout(self, uvs: UniversalVisualSchema, request: RenderRequest):
        if request.layout_algorithm:
            try:
                uvs.layout.algorithm = LayoutAlgorithm(request.layout_algorithm)
            except ValueError:
                pass

        engine = get_layout_engine(uvs.layout.algorithm)
        elements = self._uvs_to_elements(uvs)
        engine.compute_layout(elements, uvs.layout, request.width, request.height)

        for node in uvs.elements.nodes:
            layout_node = next((n for n in elements.nodes if n.id == node.id), None)
            if layout_node:
                node.position = layout_node.position

        for edge in uvs.elements.edges:
            layout_edge = next((e for e in elements.edges if e.id == edge.id), None)
            if layout_edge:
                edge.waypoints = layout_edge.waypoints

    def _uvs_to_elements(self, uvs: UniversalVisualSchema) -> LayoutElements:
        return LayoutElements(
            nodes=uvs.elements.nodes,
            edges=uvs.elements.edges,
            groups=uvs.elements.groups,
            annotations=uvs.elements.annotations,
            layout=uvs.layout,
            theme=uvs.theme
        )

    def _get_background(self, theme: str) -> str:
        backgrounds = {
            "light": "#ffffff",
            "dark": "#1e293b",
            "monochrome": "#f8fafc",
            "colorful": "#fefce8",
            "pastel": "#fdf2f8",
            "corporate": "#f1f5f9",
            "minimal": "#ffffff"
        }
        return backgrounds.get(theme, "#ffffff")

    def list_renderers(self) -> dict[str, list[str]]:
        return self._export_manager.list_renderers()

    def list_visualization_types(self) -> list[dict[str, Any]]:
        types = self._registry.list_types()
        return [
            {
                "category": t.category.value,
                "name": t.name,
                "description": t.description,
                "subtypes": t.subtypes,
                "default_layout": t.default_layout,
                "supported_layouts": t.supported_layouts,
                "default_renderer": t.default_renderer,
                "supported_renderers": t.supported_renderers
            }
            for t in types
        ]

    def find_visualization(self, keywords: list[str]) -> list[dict[str, Any]]:
        results = self._registry.find_by_keywords(keywords)
        return [
            {
                "category": t.category.value,
                "name": t.name,
                "description": t.description,
                "score": i
            }
            for i, t in enumerate(results)
        ]

    def cache_stats(self) -> dict[str, Any]:
        return self._cache.stats()

    def clear_cache(self):
        self._cache.clear()

    def render_from_template(
        self,
        template_name: str,
        title: str,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        groups: list[dict[str, Any]] = None,
        export_format: str = "svg",
        width: float = None,
        height: float = None
    ) -> RenderResponse:
        import graphviz
        import io
        import time
        from drawing_engine.templates.styles import get_template

        start_time = time.time()
        template = get_template(template_name)

        try:
            dot = graphviz.Digraph(
                format=export_format,
                engine=template.get('engine', 'dot').replace('graphviz-', ''),
                graph_attr=dict(template.get('graph_attr', {})),
                node_attr=dict(template.get('node_attr', {})),
                edge_attr=dict(template.get('edge_attr', {}))
            )

            dot.attr(label=title, labelloc='t')

            for node in nodes:
                node_id = node.get('id', '')
                label = node.get('label', node_id)
                node_type = node.get('type', 'normal')

                attrs = {}
                if node_type == 'start':
                    attrs = dict(template.get('start_state', {}))
                elif node_type in ('final', 'accepting'):
                    attrs = dict(template.get('accepting_state', {}))
                else:
                    attrs = dict(template.get('normal_state', {}))

                if 'color' in node:
                    attrs['color'] = node['color']
                if 'fillcolor' in node:
                    attrs['fillcolor'] = node['fillcolor']
                if 'shape' in node:
                    attrs['shape'] = node['shape']
                if 'penwidth' in node:
                    attrs['penwidth'] = str(node['penwidth'])

                attrs['label'] = label
                dot.node(node_id, **attrs)

            auto_start = template_name in ('dfa', 'nfa', 'state_machine')
            has_start_edge = any(e.get('source') == '__start__' for e in edges)

            if auto_start and not has_start_edge:
                start_node = next((n for n in nodes if n.get('type') == 'start'), None)
                if not start_node:
                    first_node = nodes[0]['id'] if nodes else None
                    if first_node:
                        dot.node('__start__', **template.get('start_state', {}))
                        dot.edge('__start__', first_node, **template.get('start_edge', {}))

            for edge in edges:
                source = edge.get('source', edge.get('from', ''))
                target = edge.get('target', edge.get('to', ''))
                label = edge.get('label', '')
                is_self_loop = source == target

                attrs = {}

                if label:
                    edge_type_key = f'transition_{label.lower()}'
                    if edge_type_key in template:
                        attrs.update(template[edge_type_key])

                if is_self_loop:
                    attrs['constraint'] = 'false'

                if label:
                    attrs['label'] = f' {label} '
                attrs['dir'] = 'forward'

                dot.edge(source, target, **attrs)

            data = dot.pipe(format=export_format)

            return RenderResponse(
                success=True,
                data=data,
                format=export_format,
                width=width or 800,
                height=height or 500,
                metadata={'engine': template.get('engine'), 'template': template_name},
                render_time_ms=(time.time() - start_time) * 1000
            )

        except Exception as e:
            return RenderResponse(
                success=False,
                error=str(e),
                render_time_ms=(time.time() - start_time) * 1000
            )

    def _build_dot_from_template(
        self,
        template: dict,
        title: str,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        groups: list[dict[str, Any]] = None
    ) -> str:
        lines = []
        lines.append('digraph {')

        graph_attrs = dict(template.get('graph_attr', {}))
        graph_attrs['label'] = title
        graph_attrs['labelloc'] = 't'
        attr_str = ', '.join(f'{k}="{v}"' for k, v in graph_attrs.items())
        lines.append(f'    graph [{attr_str}]')

        node_attrs = template.get('node_attr', {})
        attr_str = ', '.join(f'{k}="{v}"' for k, v in node_attrs.items())
        lines.append(f'    node [{attr_str}]')

        edge_attrs = template.get('edge_attr', {})
        attr_str = ', '.join(f'{k}="{v}"' for k, v in edge_attrs.items())
        lines.append(f'    edge [{attr_str}]')

        for node in nodes:
            node_id = node.get('id', '')
            label = node.get('label', node_id)
            node_type = node.get('type', 'normal')

            attrs = {}
            if node_type == 'start':
                attrs = dict(template.get('start_state', {}))
            elif node_type in ('final', 'accepting'):
                attrs = dict(template.get('accepting_state', {}))
            else:
                attrs = dict(template.get('normal_state', {}))

            if 'color' in node:
                attrs['color'] = node['color']
            if 'fillcolor' in node:
                attrs['fillcolor'] = node['fillcolor']
            if 'shape' in node:
                attrs['shape'] = node['shape']
            if 'penwidth' in node:
                attrs['penwidth'] = str(node['penwidth'])

            attrs['label'] = label
            attr_str = ', '.join(f'{k}="{v}"' for k, v in attrs.items())
            lines.append(f'    {node_id} [{attr_str}]')

        for edge in edges:
            source = edge.get('source', edge.get('from', ''))
            target = edge.get('target', edge.get('to', ''))
            label = edge.get('label', '')
            edge_type = edge.get('type', '')
            is_self_loop = source == target

            attrs = {}

            if label:
                edge_type_key = f'transition_{label.lower()}'
                if edge_type_key in template:
                    attrs.update(template[edge_type_key])

            if is_self_loop:
                attrs['constraint'] = 'false'

            if label:
                attrs['label'] = f' {label} '
            attrs['dir'] = 'forward'

            attr_str = ', '.join(f'{k}="{v}"' for k, v in attrs.items())
            lines.append(f'    {source} -> {target} [{attr_str}]')

        lines.append('}')
        return '\n'.join(lines)


_engine_instance: UniversalDrawingEngine | None = None


def get_engine(config: EngineConfig = None) -> UniversalDrawingEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = UniversalDrawingEngine(config)
    return _engine_instance