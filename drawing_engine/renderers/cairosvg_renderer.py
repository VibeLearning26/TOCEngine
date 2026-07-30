"""
CairoSVG renderer - converts SVG to PNG/PDF
"""
from __future__ import annotations

from typing import Any
import io
import cairosvg

from drawing_engine.renderers.base import Renderer, RenderOptions, RenderResult, ExportFormat
from drawing_engine.layout.engine import UVSElements
from drawing_engine.renderers.svgwrite_renderer import SVGWriteRenderer


class CairoSVGRenderer(Renderer):
    def __init__(self):
        self._svg_renderer = SVGWriteRenderer()

    @property
    def name(self) -> str:
        return "cairosvg"

    @property
    def supported_formats(self) -> list[ExportFormat]:
        return [ExportFormat.PNG, ExportFormat.PDF]

    def render(self, elements: UVSElements, options: RenderOptions) -> RenderResult:
        svg_options = RenderOptions(
            width=options.width,
            height=options.height,
            dpi=options.dpi,
            background=options.background,
            margin=options.margin,
            format=ExportFormat.SVG,
            theme=options.theme,
            scale=options.scale,
            antialias=options.antialias,
            transparent=options.transparent
        )

        svg_result = self._svg_renderer.render(elements, svg_options)
        svg_data = svg_result.data

        if options.format == ExportFormat.PNG:
            png_data = cairosvg.svg2png(
                bytestring=svg_data,
                output_width=int(options.width * options.scale),
                output_height=int(options.height * options.scale),
                dpi=options.dpi,
                background_color=options.background if not options.transparent else None
            )
            return RenderResult(
                data=png_data,
                format=ExportFormat.PNG,
                width=options.width * options.scale,
                height=options.height * options.scale,
                metadata={"renderer": "cairosvg", "converted_from": "svg"}
            )
        elif options.format == ExportFormat.PDF:
            pdf_data = cairosvg.svg2pdf(
                bytestring=svg_data,
                output_width=int(options.width * options.scale),
                output_height=int(options.height * options.scale),
                dpi=options.dpi
            )
            return RenderResult(
                data=pdf_data,
                format=ExportFormat.PDF,
                width=options.width * options.scale,
                height=options.height * options.scale,
                metadata={"renderer": "cairosvg", "converted_from": "svg"}
            )

        raise ValueError(f"Unsupported format: {options.format}")