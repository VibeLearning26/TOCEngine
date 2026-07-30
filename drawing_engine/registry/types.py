"""
Visualization type registry and renderer registry
"""
from __future__ import annotations

from typing import Any
from dataclasses import dataclass, field
from enum import Enum
from drawing_engine.renderers.base import ExportFormat


class VisualizationCategory(str, Enum):
    GRAPHS = "graphs"
    TREES = "trees"
    FLOWCHARTS = "flowcharts"
    UML = "uml"
    ARCHITECTURE = "architecture"
    NETWORK = "network"
    DATA_VISUALIZATION = "data_visualization"
    GEOMETRIC = "geometric"
    TIMELINE = "timeline"
    MINDMAP = "mindmap"
    ER_DIAGRAM = "er_diagram"
    STATE_MACHINE = "state_machine"
    CIRCUIT = "circuit"
    CHEMICAL = "chemical"
    MATH = "math"


@dataclass
class VisualizationType:
    category: VisualizationCategory
    name: str
    description: str
    subtypes: list[str] = field(default_factory=list)
    default_layout: str = "force_directed"
    supported_layouts: list[str] = field(default_factory=list)
    default_renderer: str = "svgwrite"
    supported_renderers: list[str] = field(default_factory=list)
    supported_formats: list[ExportFormat] = field(default_factory=lambda: [ExportFormat.SVG, ExportFormat.PNG, ExportFormat.PDF])
    config_schema: dict[str, Any] = field(default_factory=dict)


class VisualizationRegistry:
    def __init__(self):
        self._types: dict[str, VisualizationType] = {}
        self._register_defaults()

    def _register_defaults(self):
        types = [
            VisualizationType(
                category=VisualizationCategory.GRAPHS,
                name="directed",
                description="Directed graph with arrows",
                subtypes=["weighted", "dag", "multigraph"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "force_directed", "circular", "radial"],
                default_renderer="graphviz-dot",
                supported_renderers=["graphviz-dot", "graphviz-neato", "svgwrite"],
            ),
            VisualizationType(
                category=VisualizationCategory.GRAPHS,
                name="undirected",
                description="Undirected graph",
                subtypes=["weighted", "bipartite"],
                default_layout="force_directed",
                supported_layouts=["force_directed", "circular", "radial"],
                default_renderer="graphviz-neato",
                supported_renderers=["graphviz-neato", "graphviz-fdp", "svgwrite"],
            ),
            VisualizationType(
                category=VisualizationCategory.GRAPHS,
                name="weighted",
                description="Graph with edge weights",
                default_layout="force_directed",
                supported_layouts=["force_directed", "hierarchical"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.TREES,
                name="binary",
                description="Binary tree",
                subtypes=["bst", "avl", "heap"],
                default_layout="tree",
                supported_layouts=["tree", "radial", "reingold_tilford"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.TREES,
                name="n_ary",
                description="N-ary tree",
                default_layout="tree",
                supported_layouts=["tree", "radial"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.TREES,
                name="trie",
                description="Trie/Prefix tree",
                default_layout="tree",
                supported_layouts=["tree", "radial"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.FLOWCHARTS,
                name="process",
                description="Process flowchart",
                subtypes=["swimlane", "workflow", "bpmn", "data_flow"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "orthogonal"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "mermaid"],
            ),
            VisualizationType(
                category=VisualizationCategory.UML,
                name="class",
                description="UML Class Diagram",
                subtypes=["package", "component"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "orthogonal"],
                default_renderer="plantuml",
                supported_renderers=["plantuml", "svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.UML,
                name="sequence",
                description="UML Sequence Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical"],
                default_renderer="plantuml",
                supported_renderers=["plantuml", "mermaid", "svgwrite"],
            ),
            VisualizationType(
                category=VisualizationCategory.UML,
                name="state",
                description="UML State Machine Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "force_directed"],
                default_renderer="plantuml",
                supported_renderers=["plantuml", "svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.UML,
                name="activity",
                description="UML Activity Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "orthogonal"],
                default_renderer="plantuml",
                supported_renderers=["plantuml", "svgwrite"],
            ),
            VisualizationType(
                category=VisualizationCategory.UML,
                name="component",
                description="UML Component Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "orthogonal"],
                default_renderer="plantuml",
                supported_renderers=["plantuml", "svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.UML,
                name="deployment",
                description="UML Deployment Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical"],
                default_renderer="plantuml",
                supported_renderers=["plantuml", "svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.ARCHITECTURE,
                name="system_context",
                description="C4 System Context Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "force_directed"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "c4"],
            ),
            VisualizationType(
                category=VisualizationCategory.ARCHITECTURE,
                name="container",
                description="C4 Container Diagram",
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "force_directed"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "c4"],
            ),
            VisualizationType(
                category=VisualizationCategory.ARCHITECTURE,
                name="infrastructure",
                description="Infrastructure Diagram",
                subtypes=["aws", "azure", "gcp", "kubernetes", "serverless"],
                default_layout="force_directed",
                supported_layouts=["force_directed", "hierarchical", "orthogonal"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.NETWORK,
                name="topology",
                description="Network Topology",
                subtypes=["star", "mesh", "ring", "bus", "tree", "hybrid", "peer_to_peer"],
                default_layout="force_directed",
                supported_layouts=["force_directed", "circular", "hierarchical", "geographic"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "graphviz-neato"],
            ),
            VisualizationType(
                category=VisualizationCategory.NETWORK,
                name="protocol_stack",
                description="Protocol Stack Diagram",
                subtypes=["osi", "tcp_ip"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite"],
            ),
            VisualizationType(
                category=VisualizationCategory.DATA_VISUALIZATION,
                name="chart",
                description="Statistical Charts",
                subtypes=["bar", "line", "area", "pie", "scatter", "heatmap", "treemap", "sankey", "chord"],
                default_layout="cartesian",
                supported_layouts=["cartesian", "polar", "hierarchical"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "matplotlib", "plotly"],
            ),
            VisualizationType(
                category=VisualizationCategory.GEOMETRIC,
                name="shapes",
                description="Geometric Shapes",
                subtypes=["polygons", "bezier_curves", "splines", "voronoi", "fractals"],
                default_layout="canvas",
                supported_layouts=["canvas", "coordinate"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "cairosvg"],
            ),
            VisualizationType(
                category=VisualizationCategory.TIMELINE,
                name="linear",
                description="Linear Timeline",
                subtypes=["milestone", "roadmap", "history", "project", "gantt"],
                default_layout="linear",
                supported_layouts=["linear", "swimlane", "radial"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "mermaid", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.MINDMAP,
                name="radial",
                description="Radial Mind Map",
                subtypes=["organic", "fishbone", "tree"],
                default_layout="radial",
                supported_layouts=["radial", "force_directed", "tree"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "markmap"],
            ),
            VisualizationType(
                category=VisualizationCategory.ER_DIAGRAM,
                name="chen",
                description="Chen ER Diagram",
                subtypes=["crow_foot", "idef1x", "barker"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "orthogonal"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "mermaid"],
            ),
            VisualizationType(
                category=VisualizationCategory.STATE_MACHINE,
                name="dfa",
                description="Deterministic Finite Automaton",
                subtypes=["nfa", "pda", "tm", "hierarchical", "concurrent"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "force_directed"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot", "plantuml"],
            ),
            VisualizationType(
                category=VisualizationCategory.CIRCUIT,
                name="logic_gate",
                description="Logic Gate Circuit",
                subtypes=["analog", "digital", "pcb", "schematic"],
                default_layout="hierarchical",
                supported_layouts=["hierarchical", "orthogonal", "grid"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.CHEMICAL,
                name="molecular",
                description="Molecular Structure",
                subtypes=["reaction", "pathway", "protein", "dna"],
                default_layout="force_directed",
                supported_layouts=["force_directed", "hierarchical", "circular"],
                default_renderer="svgwrite",
                supported_renderers=["svgwrite", "rdkit", "graphviz-dot"],
            ),
            VisualizationType(
                category=VisualizationCategory.MATH,
                name="function_plot",
                description="Mathematical Function Plot",
                subtypes=["parametric", "polar", "3d_surface", "vector_field", "complex_domain"],
                default_layout="cartesian",
                supported_layouts=["cartesian", "polar", "3d"],
                default_renderer="matplotlib",
                supported_renderers=["matplotlib", "plotly", "svgwrite", "manim"],
            ),
        ]

        for vtype in types:
            self.register(vtype)

    def register(self, vtype: VisualizationType):
        key = f"{vtype.category.value}.{vtype.name}"
        self._types[key] = vtype

    def get(self, category: VisualizationCategory, name: str) -> VisualizationType | None:
        return self._types.get(f"{category.value}.{name}")

    def get_by_name(self, full_name: str) -> VisualizationType | None:
        return self._types.get(full_name)

    def list_categories(self) -> list[VisualizationCategory]:
        return list(VisualizationCategory)

    def list_types(self, category: VisualizationCategory | None = None) -> list[VisualizationType]:
        if category:
            return [t for k, t in self._types.items() if k.startswith(category.value + ".")]
        return list(self._types.values())

    def find_by_keywords(self, keywords: list[str]) -> list[VisualizationType]:
        results = []
        for vtype in self._types.values():
            score = 0
            for kw in keywords:
                kw_lower = kw.lower()
                if kw_lower in vtype.name.lower():
                    score += 3
                if kw_lower in vtype.description.lower():
                    score += 2
                if any(kw_lower in s.lower() for s in vtype.subtypes):
                    score += 1
            if score > 0:
                results.append((score, vtype))

        results.sort(key=lambda x: -x[0])
        return [vtype for _, vtype in results]


class RendererRegistry:
    def __init__(self):
        self._renderers: dict[str, Any] = {}
        self._format_map: dict[ExportFormat, list[str]] = {}

    def register(self, name: str, renderer: Any, formats: list[ExportFormat]):
        self._renderers[name] = renderer
        for fmt in formats:
            if fmt not in self._format_map:
                self._format_map[fmt] = []
            if name not in self._format_map[fmt]:
                self._format_map[fmt].append(name)

    def get(self, name: str) -> Any:
        return self._renderers.get(name)

    def get_for_format(self, fmt: ExportFormat) -> list[Any]:
        names = self._format_map.get(fmt, [])
        return [self._renderers[n] for n in names if n in self._renderers]

    def list_all(self) -> dict[str, list[str]]:
        return {name: [f.value for f in self._get_formats(name)] for name in self._renderers}

    def _get_formats(self, name: str) -> list[ExportFormat]:
        for fmt, names in self._format_map.items():
            if name in names:
                return [fmt]
        return []