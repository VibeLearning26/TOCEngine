"""
Base renderer interface and core types
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional
import io


class ExportFormat(str, Enum):
    SVG = "svg"
    PNG = "png"
    PDF = "pdf"
    JSON = "json"
    WEBP = "webp"
    EPS = "eps"


@dataclass
class RenderOptions:
    width: float = 800
    height: float = 600
    dpi: int = 150
    background: str = "#ffffff"
    margin: float = 50
    format: ExportFormat = ExportFormat.SVG
    theme: str = "light"
    scale: float = 1.0
    antialias: bool = True
    transparent: bool = False


@dataclass
class RenderResult:
    data: bytes
    format: ExportFormat
    width: float
    height: float
    metadata: dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class Renderer(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def supported_formats(self) -> list[ExportFormat]:
        pass

    @abstractmethod
    def render(self, elements: "UVSElements", options: RenderOptions) -> RenderResult:
        pass

    def validate_elements(self, elements: "UVSElements") -> list[str]:
        errors = []
        if not elements.nodes:
            errors.append("No nodes to render")
        node_ids = {n.id for n in elements.nodes}
        for edge in elements.edges:
            if edge.source not in node_ids:
                errors.append(f"Edge {edge.id}: source node {edge.source} not found")
            if edge.target not in node_ids:
                errors.append(f"Edge {edge.id}: target node {edge.target} not found")
        return errors


class CompositeRenderer(Renderer):
    def __init__(self, primary: Renderer, fallback: Renderer):
        self._primary = primary
        self._fallback = fallback

    @property
    def name(self) -> str:
        return f"{self._primary.name}+{self._fallback.name}"

    @property
    def supported_formats(self) -> list[ExportFormat]:
        return list(set(self._primary.supported_formats) | set(self._fallback.supported_formats))

    def render(self, elements: "UVSElements", options: RenderOptions) -> RenderResult:
        try:
            return self._primary.render(elements, options)
        except Exception:
            return self._fallback.render(elements, options)


from drawing_engine.layout.engine import UVSElements, UVSNode, UVSEdge