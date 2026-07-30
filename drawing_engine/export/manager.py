"""
Export manager - handles all export formats
"""
from __future__ import annotations

from typing import Any
import io

from drawing_engine.renderers.base import Renderer, RenderOptions, RenderResult, ExportFormat
from drawing_engine.renderers.graphviz_renderer import GraphvizRenderer
from drawing_engine.renderers.svgwrite_renderer import SVGWriteRenderer
from drawing_engine.core.uvs import UVSElements

try:
    from drawing_engine.renderers.cairosvg_renderer import CairoSVGRenderer
    _HAS_CAIROSVG = True
except (ImportError, OSError):
    CairoSVGRenderer = None
    _HAS_CAIROSVG = False


class ExportManager:
    def __init__(self):
        self._renderers: dict[str, Renderer] = {}
        self._format_to_renderer: dict[ExportFormat, list[Renderer]] = {}

        self._register_default_renderers()

    def _register_default_renderers(self):
        renderers = [
            SVGWriteRenderer(),
            GraphvizRenderer("dot"),
            GraphvizRenderer("neato"),
            GraphvizRenderer("fdp"),
            GraphvizRenderer("circo"),
            GraphvizRenderer("twopi"),
        ]

        if _HAS_CAIROSVG:
            renderers.append(CairoSVGRenderer())

        for renderer in renderers:
            self.register(renderer)

    def register(self, renderer: Renderer):
        self._renderers[renderer.name] = renderer
        for fmt in renderer.supported_formats:
            if fmt not in self._format_to_renderer:
                self._format_to_renderer[fmt] = []
            self._format_to_renderer[fmt].append(renderer)

    def get_renderer(self, name: str) -> Renderer | None:
        return self._renderers.get(name)

    def get_renderers_for_format(self, fmt: ExportFormat) -> list[Renderer]:
        return self._format_to_renderer.get(fmt, [])

    def export(self, elements: UVSElements, options: RenderOptions, renderer_name: str | None = None) -> RenderResult:
        if renderer_name:
            renderer = self.get_renderer(renderer_name)
            if not renderer:
                raise ValueError(f"Renderer not found: {renderer_name}")
            if options.format not in renderer.supported_formats:
                raise ValueError(f"Renderer {renderer_name} does not support format {options.format}")
            try:
                return renderer.render(elements, options)
            except Exception:
                fallback = self._get_fallback_renderer(options.format, renderer_name)
                if fallback:
                    return fallback.render(elements, options)
                raise

        renderers = self.get_renderers_for_format(options.format)
        if not renderers:
            raise ValueError(f"No renderer available for format: {options.format}")

        for renderer in renderers:
            try:
                return renderer.render(elements, options)
            except Exception:
                continue

        raise RuntimeError(f"All renderers failed for format {options.format}")

    def _get_fallback_renderer(self, fmt: ExportFormat, exclude: str) -> Renderer | None:
        renderers = self.get_renderers_for_format(fmt)
        for r in renderers:
            if r.name != exclude:
                return r
        return None

    def list_renderers(self) -> dict[str, list[str]]:
        return {name: [f.value for f in r.supported_formats] for name, r in self._renderers.items()}


class BatchExporter:
    def __init__(self, export_manager: ExportManager):
        self._export_manager = export_manager

    def export_multiple(
        self,
        elements_list: list[UVSElements],
        options: RenderOptions,
        renderer_name: str | None = None
    ) -> list[RenderResult]:
        results = []
        for elements in elements_list:
            try:
                result = self._export_manager.export(elements, options, renderer_name)
                results.append(result)
            except Exception as e:
                results.append(None)
        return results

    def export_all_formats(
        self,
        elements: UVSElements,
        base_options: RenderOptions,
        formats: list[ExportFormat] | None = None
    ) -> dict[ExportFormat, RenderResult]:
        if formats is None:
            formats = [ExportFormat.SVG, ExportFormat.PNG, ExportFormat.PDF]

        results = {}
        for fmt in formats:
            options = RenderOptions(
                width=base_options.width,
                height=base_options.height,
                dpi=base_options.dpi,
                background=base_options.background,
                margin=base_options.margin,
                format=fmt,
                theme=base_options.theme,
                scale=base_options.scale,
                antialias=base_options.antialias,
                transparent=base_options.transparent
            )
            try:
                results[fmt] = self._export_manager.export(elements, options)
            except Exception:
                results[fmt] = None
        return results