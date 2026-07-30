"""
Universal Visual Schema (UVS) - Core unified representation
All renderers convert to/from this format
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Optional
import uuid
import json


class NodeType(str, Enum):
    DEFAULT = "default"
    START = "start"
    END = "end"
    PROCESS = "process"
    DECISION = "decision"
    INPUT = "input"
    OUTPUT = "output"
    DOCUMENT = "document"
    DATABASE = "database"
    SUBROUTINE = "subroutine"
    PREPARATION = "preparation"
    CONNECTOR = "connector"
    CLASS = "class"
    INTERFACE = "interface"
    ACTOR = "actor"
    USE_CASE = "use_case"
    STATE = "state"
    INITIAL = "initial"
    FINAL = "final"
    CHOICE = "choice"
    FORK = "fork"
    JOIN = "join"
    COMPONENT = "component"
    NODE = "node"
    ARTIFACT = "artifact"
    DEVICE = "device"
    ENTITY = "entity"
    ATTRIBUTE = "attribute"
    RELATIONSHIP = "relationship"
    WEAK_ENTITY = "weak_entity"
    ASSOCIATIVE = "associative"
    GATEWAY = "gateway"
    EVENT = "event"
    ACTIVITY = "activity"
    POOL = "pool"
    LANE = "lane"
    MESSAGE = "message"
    DATA_STORE = "data_store"
    SERVICE = "service"
    FUNCTION = "function"
    PROCESS_STEP = "process_step"
    MILESTONE = "milestone"
    TASK = "task"
    PHASE = "phase"
    TOPIC = "topic"
    SUBTOPIC = "subtopic"
    CENTRAL_IDEA = "central_idea"
    BRANCH = "branch"
    LEAF = "leaf"
    GATE = "gate"
    WIRE = "wire"
    COMPONENT_PIN = "component_pin"
    POWER = "power"
    GROUND = "ground"
    SIGNAL = "signal"
    ATOM = "atom"
    BOND = "bond"
    MOLECULE = "molecule"
    REACTION = "reaction"
    ENZYME = "enzyme"
    PATHWAY = "pathway"
    POINT = "point"
    LINE = "line"
    CURVE = "curve"
    POLYGON = "polygon"
    CIRCLE = "circle"
    ELLIPSE = "ellipse"
    RECT = "rect"
    PATH = "path"
    TEXT = "text"
    IMAGE = "image"
    GROUP = "group"


class EdgeType(str, Enum):
    DEFAULT = "default"
    DIRECTED = "directed"
    UNDIRECTED = "undirected"
    BIDIRECTIONAL = "bidirectional"
    DASHED = "dashed"
    DOTTED = "dotted"
    BOLD = "bold"
    TAPERED = "tapered"
    ASSOCIATION = "association"
    AGGREGATION = "aggregation"
    COMPOSITION = "composition"
    INHERITANCE = "inheritance"
    DEPENDENCY = "dependency"
    REALIZATION = "realization"
    GENERALIZATION = "generalization"
    CONTAINMENT = "containment"
    MESSAGE = "message"
    CALL = "call"
    RETURN = "return"
    ASYNC = "async"
    SYNC = "sync"
    SEQUENCE = "sequence"
    FLOW = "flow"
    CONTROL = "control"
    DATA = "data"
    WIRE = "wire"
    BUS = "bus"
    SIGNAL = "signal"
    POWER = "power"
    BOND = "bond"
    REACTION_ARROW = "reaction_arrow"
    CATALYSIS = "catalysis"
    CURVE = "curve"
    BEZIER = "bezier"
    ORTHOGONAL = "orthogonal"
    STRAIGHT = "straight"


class ShapeType(str, Enum):
    ELLIPSE = "ellipse"
    RECTANGLE = "rectangle"
    ROUNDED_RECT = "rounded_rect"
    DIAMOND = "diamond"
    HEXAGON = "hexagon"
    OCTAGON = "octagon"
    TRIANGLE = "triangle"
    INV_TRIANGLE = "inv_triangle"
    PARALLELOGRAM = "parallelogram"
    TRAPEZOID = "trapezoid"
    INV_TRAPEZOID = "inv_trapezoid"
    HOUSE = "house"
    PENTAGON = "pentagon"
    CIRCLE = "circle"
    DOUBLE_CIRCLE = "double_circle"
    DOUBLE_OCTAGON = "double_octagon"
    TRIPLE_OCTAGON = "triple_octagon"
    SQUARE = "square"
    STAR = "star"
    CLOUD = "cloud"
    CYLINDER = "cylinder"
    FOLDER = "folder"
    NOTE = "note"
    COMPONENT = "component"
    DATABASE = "database"
    ACTOR = "actor"
    USECASE = "usecase"
    STATE = "state"
    INITIAL = "initial"
    FINAL = "final"


class LayoutDirection(str, Enum):
    TB = "TB"
    LR = "LR"
    RL = "RL"
    BT = "BT"
    RADIAL = "radial"


class LayoutAlgorithm(str, Enum):
    DOT = "dot"
    NEATO = "neato"
    FDP = "fdp"
    SFDP = "sfdp"
    CIRCO = "circo"
    TWOPI = "twopi"
    OSAGE = "osage"
    PATCHWORK = "patchwork"
    FORCE_DIRECTED = "force_directed"
    HIERARCHICAL = "hierarchical"
    CIRCULAR = "circular"
    GRID = "grid"
    TREE = "tree"
    RADIAL_TREE = "radial_tree"


@dataclass
class Position:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


@dataclass
class Size:
    width: float = 100.0
    height: float = 60.0


@dataclass
class Style:
    fill: str = "#ffffff"
    stroke: str = "#333333"
    stroke_width: float = 1.0
    stroke_dasharray: str = ""
    opacity: float = 1.0
    font_family: str = "system-ui, -apple-system, sans-serif"
    font_size: float = 14.0
    font_weight: str = "normal"
    font_style: str = "normal"
    text_align: str = "center"
    text_anchor: str = "middle"
    cursor: str = "default"
    filter: str = ""
    transform: str = ""
    marker_start: str = ""
    marker_end: str = ""
    marker_mid: str = ""

    def to_svg_attrs(self) -> dict[str, str]:
        attrs = {}
        if self.fill and self.fill != "none":
            attrs["fill"] = self.fill
        if self.stroke and self.stroke != "none":
            attrs["stroke"] = self.stroke
        if self.stroke_width > 0:
            attrs["stroke-width"] = str(self.stroke_width)
        if self.stroke_dasharray:
            attrs["stroke-dasharray"] = self.stroke_dasharray
        if self.opacity < 1.0:
            attrs["opacity"] = str(self.opacity)
        return attrs


@dataclass
class Port:
    id: str
    label: str = ""
    position: str = "center"
    type: str = "bidirectional"


@dataclass
class UVSNode:
    id: str
    type: NodeType = NodeType.DEFAULT
    label: str = ""
    tooltip: str = ""
    position: Position = field(default_factory=Position)
    size: Size = field(default_factory=Size)
    shape: ShapeType = ShapeType.ROUNDED_RECT
    style: Style = field(default_factory=Style)
    ports: list[Port] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    z_index: int = 0
    visible: bool = True
    locked: bool = False

    def __post_init__(self):
        if not self.id:
            self.id = f"node_{uuid.uuid4().hex[:8]}"


@dataclass
class UVSEdge:
    id: str
    source: str
    target: str
    source_port: str = ""
    target_port: str = ""
    type: EdgeType = EdgeType.DEFAULT
    label: str = ""
    label_position: float = 0.5
    style: Style = field(default_factory=Style)
    waypoints: list[Position] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    z_index: int = -1
    visible: bool = True

    def __post_init__(self):
        if not self.id:
            self.id = f"edge_{uuid.uuid4().hex[:8]}"


@dataclass
class UVSGroup:
    id: str
    label: str = ""
    nodes: list[str] = field(default_factory=list)
    style: Style = field(default_factory=Style)
    collapsible: bool = False
    collapsed: bool = False


@dataclass
class UVSAnnotation:
    id: str
    type: str
    position: Position
    content: str
    style: Style = field(default_factory=Style)
    attached_to: str = ""


@dataclass
class UVSLayout:
    algorithm: LayoutAlgorithm = LayoutAlgorithm.DOT
    direction: LayoutDirection = LayoutDirection.TB
    rankdir: LayoutDirection = LayoutDirection.TB
    node_spacing: float = 100.0
    edge_spacing: float = 50.0
    ranksep: float = 100.0
    nodesep: float = 50.0


@dataclass
class UVSTheme:
    name: str = "light"
    background: str = "#ffffff"
    primary_color: str = "#2563eb"
    secondary_color: str = "#64748b"
    accent_color: str = "#f59e0b"
    font_family: str = "system-ui, -apple-system, sans-serif"
    font_size: float = 14.0
    border_radius: float = 4.0
    shadow: bool = False


@dataclass
class UVSCanvas:
    width: float = 1200.0
    height: float = 800.0
    margin: float = 50.0
    viewbox: Optional[list[float]] = None


@dataclass
class UVSAnimationStep:
    target: str
    property: str
    from_value: Any
    to_value: Any
    delay: float = 0.0
    duration: float = 500.0
    easing: str = "ease"


@dataclass
class UVSAnimation:
    enabled: bool = False
    duration: float = 500.0
    easing: str = "ease"
    stagger: float = 50.0
    sequence: list[UVSAnimationStep] = field(default_factory=list)


@dataclass
class UVSInteractions:
    clickable: bool = False
    hoverable: bool = False
    draggable: bool = False
    zoomable: bool = False
    selectable: bool = False
    tooltips: bool = False
    callbacks: dict[str, str] = field(default_factory=dict)


@dataclass
class UVSElements:
    nodes: list[UVSNode] = field(default_factory=list)
    edges: list[UVSEdge] = field(default_factory=list)
    groups: list[UVSGroup] = field(default_factory=list)
    annotations: list[UVSAnnotation] = field(default_factory=list)
    layout: "UVSLayout" = field(default_factory=lambda: UVSLayout())
    theme: "UVSTheme" = field(default_factory=lambda: UVSTheme())


@dataclass
class UVSStyles:
    global_style: Style = field(default_factory=Style)
    node_styles: dict[str, Style] = field(default_factory=dict)
    edge_styles: dict[str, Style] = field(default_factory=dict)
    group_styles: dict[str, Style] = field(default_factory=dict)


@dataclass
class UniversalVisualSchema:
    metadata: dict[str, Any] = field(default_factory=dict)
    layout: UVSLayout = field(default_factory=UVSLayout)
    theme: UVSTheme = field(default_factory=UVSTheme)
    canvas: UVSCanvas = field(default_factory=UVSCanvas)
    elements: UVSElements = field(default_factory=UVSElements)
    styles: UVSStyles = field(default_factory=UVSStyles)
    interactions: UVSInteractions = field(default_factory=UVSInteractions)
    animation: UVSAnimation = field(default_factory=UVSAnimation)

    def to_dict(self) -> dict[str, Any]:
        return {
            "metadata": self.metadata,
            "layout": asdict(self.layout),
            "theme": asdict(self.theme),
            "canvas": asdict(self.canvas),
            "elements": {
                "nodes": [asdict(n) for n in self.elements.nodes],
                "edges": [asdict(e) for e in self.elements.edges],
                "groups": [asdict(g) for g in self.elements.groups],
                "annotations": [asdict(a) for a in self.elements.annotations]
            },
            "styles": {
                "global": asdict(self.styles.global_style),
                "nodes": {k: asdict(v) for k, v in self.styles.node_styles.items()},
                "edges": {k: asdict(v) for k, v in self.styles.edge_styles.items()},
                "groups": {k: asdict(v) for k, v in self.styles.group_styles.items()}
            },
            "interactions": asdict(self.interactions),
            "animation": asdict(self.animation)
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UniversalVisualSchema":
        schema = cls()
        schema.metadata = data.get("metadata", {})

        layout_data = data.get("layout", {})
        schema.layout = UVSLayout(**layout_data)

        theme_data = data.get("theme", {})
        schema.theme = UVSTheme(**theme_data)

        canvas_data = data.get("canvas", {})
        schema.canvas = UVSCanvas(**canvas_data)

        elements_data = data.get("elements", {})
        schema.elements.nodes = [cls._parse_node(n) for n in elements_data.get("nodes", [])]
        schema.elements.edges = [cls._parse_edge(e) for e in elements_data.get("edges", [])]
        schema.elements.groups = [cls._parse_group(g) for g in elements_data.get("groups", [])]
        schema.elements.annotations = [cls._parse_annotation(a) for a in elements_data.get("annotations", [])]

        styles_data = data.get("styles", {})
        schema.styles.global_style = Style(**styles_data.get("global", {}))
        schema.styles.node_styles = {k: Style(**v) for k, v in styles_data.get("nodes", {}).items()}
        schema.styles.edge_styles = {k: Style(**v) for k, v in styles_data.get("edges", {}).items()}
        schema.styles.group_styles = {k: Style(**v) for k, v in styles_data.get("groups", {}).items()}

        schema.interactions = UVSInteractions(**data.get("interactions", {}))

        anim_data = data.get("animation", {})
        schema.animation.enabled = anim_data.get("enabled", False)
        schema.animation.duration = anim_data.get("duration", 500)
        schema.animation.easing = anim_data.get("easing", "ease")
        schema.animation.stagger = anim_data.get("stagger", 50)
        schema.animation.sequence = [UVSAnimationStep(**s) for s in anim_data.get("sequence", [])]

        return schema

    @classmethod
    def from_json(cls, json_str: str) -> "UniversalVisualSchema":
        return cls.from_dict(json.loads(json_str))

    @staticmethod
    def _parse_style(data: Any) -> Style:
        if isinstance(data, Style):
            return data
        if isinstance(data, dict):
            return Style(**{k: v for k, v in data.items() if k in Style.__dataclass_fields__})
        return Style()

    @staticmethod
    def _parse_position(data: Any) -> Position:
        if isinstance(data, Position):
            return data
        if isinstance(data, dict):
            return Position(**{k: v for k, v in data.items() if k in Position.__dataclass_fields__})
        return Position()

    @staticmethod
    def _parse_size(data: Any) -> Size:
        if isinstance(data, Size):
            return data
        if isinstance(data, dict):
            return Size(**{k: v for k, v in data.items() if k in Size.__dataclass_fields__})
        return Size()

    @classmethod
    def _parse_node(cls, data: dict) -> UVSNode:
        d = dict(data)
        if "position" in d:
            d["position"] = cls._parse_position(d["position"])
        if "size" in d:
            d["size"] = cls._parse_size(d["size"])
        if "style" in d:
            d["style"] = cls._parse_style(d["style"])
        if "ports" in d:
            d["ports"] = [Port(**p) if isinstance(p, dict) else p for p in d["ports"]]
        if "type" in d and isinstance(d["type"], str):
            try:
                d["type"] = NodeType(d["type"])
            except ValueError:
                d["type"] = NodeType.DEFAULT
        if "shape" in d and isinstance(d["shape"], str):
            try:
                d["shape"] = ShapeType(d["shape"])
            except ValueError:
                d["shape"] = ShapeType.ROUNDED_RECT
        valid_keys = set(UVSNode.__dataclass_fields__.keys())
        return UVSNode(**{k: v for k, v in d.items() if k in valid_keys})

    @classmethod
    def _parse_edge(cls, data: dict) -> UVSEdge:
        d = dict(data)
        if "style" in d:
            d["style"] = cls._parse_style(d["style"])
        if "waypoints" in d:
            d["waypoints"] = [cls._parse_position(w) for w in d["waypoints"]]
        if "type" in d and isinstance(d["type"], str):
            try:
                d["type"] = EdgeType(d["type"])
            except ValueError:
                d["type"] = EdgeType.DEFAULT
        valid_keys = set(UVSEdge.__dataclass_fields__.keys())
        return UVSEdge(**{k: v for k, v in d.items() if k in valid_keys})

    @classmethod
    def _parse_group(cls, data: dict) -> UVSGroup:
        d = dict(data)
        if "style" in d:
            d["style"] = cls._parse_style(d["style"])
        valid_keys = set(UVSGroup.__dataclass_fields__.keys())
        return UVSGroup(**{k: v for k, v in d.items() if k in valid_keys})

    @classmethod
    def _parse_annotation(cls, data: dict) -> UVSAnnotation:
        d = dict(data)
        if "position" in d:
            d["position"] = cls._parse_position(d["position"])
        if "style" in d:
            d["style"] = cls._parse_style(d["style"])
        valid_keys = set(UVSAnnotation.__dataclass_fields__.keys())
        return UVSAnnotation(**{k: v for k, v in d.items() if k in valid_keys})