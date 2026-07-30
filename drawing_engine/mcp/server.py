"""
MCP Server - Universal Drawing Engine exposed through Model Context Protocol
"""
from __future__ import annotations

import asyncio
import json
import base64
import sys
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource

from drawing_engine.engine import UniversalDrawingEngine, EngineConfig, RenderRequest, RenderResponse
from drawing_engine.renderers.base import ExportFormat


app = Server("universal-drawing-engine")
engine = UniversalDrawingEngine(EngineConfig())


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="render_graph",
            description="Render a graph visualization (directed, undirected, weighted, DAG, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "nodes": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string", "enum": ["default", "start", "end", "process", "decision"]},
                                "shape": {"type": "string"}
                            },
                            "required": ["id"]
                        }
                    },
                    "edges": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "source": {"type": "string"},
                                "target": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string"}
                            },
                            "required": ["source", "target"]
                        }
                    },
                    "directed": {"type": "boolean", "default": True},
                    "layout": {"type": "string", "enum": ["hierarchical", "force_directed", "circular", "radial", "tree"], "default": "hierarchical"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800},
                    "theme": {"type": "string", "enum": ["light", "dark", "monochrome", "colorful"], "default": "light"}
                },
                "required": ["nodes"]
            }
        ),
        Tool(
            name="render_flowchart",
            description="Render a flowchart with process steps, decisions, and flow connections",
            inputSchema={
                "type": "object",
                "properties": {
                    "steps": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string", "enum": ["start", "end", "process", "decision", "input", "output", "document", "database", "subroutine", "preparation", "connector"]}
                            },
                            "required": ["id", "label"]
                        }
                    },
                    "connections": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "from": {"type": "string"},
                                "to": {"type": "string"},
                                "label": {"type": "string"},
                                "condition": {"type": "string"}
                            },
                            "required": ["from", "to"]
                        }
                    },
                    "direction": {"type": "string", "enum": ["TB", "LR", "RL", "BT"], "default": "TB"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["steps"]
            }
        ),
        Tool(
            name="render_state_machine",
            description="Render a state machine diagram (DFA, NFA, PDA, Turing Machine, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "states": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string", "enum": ["initial", "normal", "accepting", "final", "start"]},
                                "is_start": {"type": "boolean"},
                                "is_accepting": {"type": "boolean"}
                            },
                            "required": ["id"]
                        }
                    },
                    "transitions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "from": {"type": "string"},
                                "to": {"type": "string"},
                                "symbol": {"type": "string"},
                                "label": {"type": "string"}
                            },
                            "required": ["from", "to"]
                        }
                    },
                    "machine_type": {"type": "string", "enum": ["dfa", "nfa", "pda", "tm", "generic"], "default": "dfa"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1000},
                    "height": {"type": "number", "default": 600}
                },
                "required": ["states"]
            }
        ),
        Tool(
            name="render_tree",
            description="Render a tree structure (binary tree, BST, AVL, heap, trie, B-tree, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "nodes": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "value": {"type": ["string", "number"]},
                                "color": {"type": "string", "enum": ["red", "black", "default"]}
                            },
                            "required": ["id"]
                        }
                    },
                    "edges": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "parent": {"type": "string"},
                                "child": {"type": "string"},
                                "label": {"type": "string"}
                            },
                            "required": ["parent", "child"]
                        }
                    },
                    "tree_type": {"type": "string", "enum": ["binary", "bst", "avl", "red_black", "b_tree", "trie", "heap", "generic"], "default": "binary"},
                    "layout": {"type": "string", "enum": ["tree", "radial", "reingold_tilford"], "default": "tree"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["nodes"]
            }
        ),
        Tool(
            name="render_uml",
            description="Render UML diagrams (class, sequence, activity, state, component, deployment)",
            inputSchema={
                "type": "object",
                "properties": {
                    "diagram_type": {"type": "string", "enum": ["class", "sequence", "activity", "state", "component", "deployment", "use_case"]},
                    "elements": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string"},
                                "attributes": {"type": "array", "items": {"type": "string"}},
                                "methods": {"type": "array", "items": {"type": "string"}},
                                "stereotype": {"type": "string"}
                            },
                            "required": ["id"]
                        }
                    },
                    "relationships": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "from": {"type": "string"},
                                "to": {"type": "string"},
                                "type": {"type": "string", "enum": ["association", "aggregation", "composition", "inheritance", "dependency", "realization", "generalization"]},
                                "label": {"type": "string"},
                                "multiplicity": {"type": "string"}
                            },
                            "required": ["from", "to"]
                        }
                    },
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["diagram_type", "elements"]
            }
        ),
        Tool(
            name="render_architecture",
            description="Render system architecture diagrams (C4, microservices, infrastructure, network topology)",
            inputSchema={
                "type": "object",
                "properties": {
                    "architecture_type": {"type": "string", "enum": ["system_context", "container", "component", "deployment", "infrastructure", "network_topology", "microservices", "serverless", "kubernetes"]},
                    "components": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string", "enum": ["system", "container", "component", "service", "database", "queue", "cache", "gateway", "load_balancer", "cdn", "storage", "external"]},
                                "technology": {"type": "string"},
                                "description": {"type": "string"}
                            },
                            "required": ["id", "label"]
                        }
                    },
                    "connections": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "from": {"type": "string"},
                                "to": {"type": "string"},
                                "label": {"type": "string"},
                                "protocol": {"type": "string"},
                                "type": {"type": "string", "enum": ["sync", "async", "data", "control"]}
                            },
                            "required": ["from", "to"]
                        }
                    },
                    "groups": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "components": {"type": "array", "items": {"type": "string"}}
                            }
                        }
                    },
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1400},
                    "height": {"type": "number", "default": 900}
                },
                "required": ["architecture_type", "components"]
            }
        ),
        Tool(
            name="render_er_diagram",
            description="Render Entity-Relationship diagrams for database design",
            inputSchema={
                "type": "object",
                "properties": {
                    "entities": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "attributes": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "name": {"type": "string"},
                                            "type": {"type": "string"},
                                            "is_primary": {"type": "boolean"},
                                            "is_foreign": {"type": "boolean"},
                                            "is_nullable": {"type": "boolean"}
                                        }
                                    }
                                },
                                "is_weak": {"type": "boolean"}
                            },
                            "required": ["id", "label"]
                        }
                    },
                    "relationships": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "from": {"type": "string"},
                                "to": {"type": "string"},
                                "label": {"type": "string"},
                                "cardinality": {"type": "string", "enum": ["1:1", "1:N", "N:M", "1:0..1", "0..1:N", "0..N:M"]},
                                "type": {"type": "string", "enum": ["identifying", "non_identifying"]}
                            },
                            "required": ["from", "to"]
                        }
                    },
                    "notation": {"type": "string", "enum": ["chen", "crow_foot", "idef1x", "barker"], "default": "crow_foot"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["entities"]
            }
        ),
        Tool(
            name="render_network",
            description="Render network topology and protocol diagrams",
            inputSchema={
                "type": "object",
                "properties": {
                    "topology_type": {"type": "string", "enum": ["star", "mesh", "ring", "bus", "tree", "hybrid", "peer_to_peer", "client_server"]},
                    "devices": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "type": {"type": "string", "enum": ["router", "switch", "hub", "server", "workstation", "firewall", "cloud", "printer", "access_point", "modem", "load_balancer"]},
                                "ip": {"type": "string"}
                            },
                            "required": ["id", "label"]
                        }
                    },
                    "links": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "from": {"type": "string"},
                                "to": {"type": "string"},
                                "label": {"type": "string"},
                                "bandwidth": {"type": "string"},
                                "type": {"type": "string", "enum": ["wired", "wireless", "fiber"]}
                            },
                            "required": ["from", "to"]
                        }
                    },
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["devices"]
            }
        ),
        Tool(
            name="render_mindmap",
            description="Render mind maps and concept maps",
            inputSchema={
                "type": "object",
                "properties": {
                    "central_topic": {"type": "string"},
                    "branches": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "children": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "label": {"type": "string"},
                                            "children": {"type": "array", "items": {"type": "string"}}
                                        }
                                    }
                                }
                            },
                            "required": ["label"]
                        }
                    },
                    "layout": {"type": "string", "enum": ["radial", "tree", "organic", "fishbone"], "default": "radial"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["central_topic"]
            }
        ),
        Tool(
            name="render_timeline",
            description="Render timelines, Gantt charts, and project roadmaps",
            inputSchema={
                "type": "object",
                "properties": {
                    "timeline_type": {"type": "string", "enum": ["linear", "gantt", "milestone", "roadmap", "history"], "default": "linear"},
                    "events": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "label": {"type": "string"},
                                "date": {"type": "string"},
                                "start_date": {"type": "string"},
                                "end_date": {"type": "string"},
                                "description": {"type": "string"},
                                "category": {"type": "string"},
                                "progress": {"type": "number", "minimum": 0, "maximum": 100}
                            },
                            "required": ["label"]
                        }
                    },
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1400},
                    "height": {"type": "number", "default": 600}
                },
                "required": ["events"]
            }
        ),
        Tool(
            name="render_from_dot",
            description="Render a diagram from Graphviz DOT language source",
            inputSchema={
                "type": "object",
                "properties": {
                    "dot_source": {"type": "string", "description": "Graphviz DOT language source code"},
                    "engine": {"type": "string", "enum": ["dot", "neato", "fdp", "circo", "twopi", "sfdp"], "default": "dot"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["dot_source"]
            }
        ),
        Tool(
            name="render_from_mermaid",
            description="Render a diagram from Mermaid syntax",
            inputSchema={
                "type": "object",
                "properties": {
                    "mermaid_source": {"type": "string", "description": "Mermaid diagram source code"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800},
                    "theme": {"type": "string", "enum": ["default", "dark", "forest", "neutral"], "default": "default"}
                },
                "required": ["mermaid_source"]
            }
        ),
        Tool(
            name="render_from_plantuml",
            description="Render a diagram from PlantUML syntax",
            inputSchema={
                "type": "object",
                "properties": {
                    "plantuml_source": {"type": "string", "description": "PlantUML diagram source code"},
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800}
                },
                "required": ["plantuml_source"]
            }
        ),
        Tool(
            name="render_diagram",
            description="Universal diagram renderer - accepts any Universal Visual Schema (UVS) JSON",
            inputSchema={
                "type": "object",
                "properties": {
                    "schema": {
                        "type": "object",
                        "description": "Universal Visual Schema (UVS) JSON object"
                    },
                    "format": {"type": "string", "enum": ["svg", "png", "pdf"], "default": "svg"},
                    "renderer": {"type": "string", "enum": ["svgwrite", "graphviz-dot", "graphviz-neato", "graphviz-fdp", "graphviz-circo", "cairosvg"], "default": "svgwrite"},
                    "width": {"type": "number", "default": 1200},
                    "height": {"type": "number", "default": 800},
                    "dpi": {"type": "number", "default": 150},
                    "theme": {"type": "string", "default": "light"}
                },
                "required": ["schema"]
            }
        ),
        Tool(
            name="list_visualization_types",
            description="List all supported visualization types and their capabilities",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Filter by category (graphs, trees, flowcharts, uml, architecture, network, etc.)"}
                }
            }
        ),
        Tool(
            name="list_renderers",
            description="List all available renderers and their supported formats",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="cache_stats",
            description="Get rendering cache statistics",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent | ImageContent]:
    try:
        if name == "render_graph":
            return await _handle_render_graph(arguments)
        elif name == "render_flowchart":
            return await _handle_render_flowchart(arguments)
        elif name == "render_state_machine":
            return await _handle_render_state_machine(arguments)
        elif name == "render_tree":
            return await _handle_render_tree(arguments)
        elif name == "render_uml":
            return await _handle_render_uml(arguments)
        elif name == "render_architecture":
            return await _handle_render_architecture(arguments)
        elif name == "render_er_diagram":
            return await _handle_render_er_diagram(arguments)
        elif name == "render_network":
            return await _handle_render_network(arguments)
        elif name == "render_mindmap":
            return await _handle_render_mindmap(arguments)
        elif name == "render_timeline":
            return await _handle_render_timeline(arguments)
        elif name == "render_from_dot":
            return await _handle_render_from_dot(arguments)
        elif name == "render_from_mermaid":
            return await _handle_render_from_mermaid(arguments)
        elif name == "render_from_plantuml":
            return await _handle_render_from_plantuml(arguments)
        elif name == "render_diagram":
            return await _handle_render_diagram(arguments)
        elif name == "list_visualization_types":
            return await _handle_list_visualization_types(arguments)
        elif name == "list_renderers":
            return await _handle_list_renderers(arguments)
        elif name == "cache_stats":
            return await _handle_cache_stats(arguments)
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def _handle_render_graph(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style

    nodes = []
    for n in args.get("nodes", []):
        node_type = NodeType.DEFAULT
        if n.get("type") == "start":
            node_type = NodeType.START
        elif n.get("type") == "end":
            node_type = NodeType.END
        elif n.get("type") == "decision":
            node_type = NodeType.DECISION

        nodes.append(UVSNode(
            id=n["id"],
            label=n.get("label", n["id"]),
            type=node_type,
            style=Style(fill="#e0f2fe", stroke="#0284c7")
        ))

    edges = []
    edge_type = EdgeType.DIRECTED if args.get("directed", True) else EdgeType.UNDIRECTED
    for e in args.get("edges", []):
        edges.append(UVSEdge(
            id=f"edge_{e['source']}_{e['target']}",
            source=e["source"],
            target=e["target"],
            label=e.get("label", ""),
            type=edge_type
        ))

    schema = {
        "metadata": {"title": "Graph"},
        "layout": {"algorithm": args.get("layout", "hierarchical")},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800),
        theme=args.get("theme", "light")
    )

    return _execute_render(request)


async def _handle_render_flowchart(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style

    type_map = {
        "start": (NodeType.START, ShapeType.ELLIPSE, "#22c55e"),
        "end": (NodeType.END, ShapeType.DOUBLE_CIRCLE, "#ef4444"),
        "process": (NodeType.PROCESS, ShapeType.ROUNDED_RECT, "#e0f2fe"),
        "decision": (NodeType.DECISION, ShapeType.DIAMOND, "#fef3c7"),
        "input": (NodeType.INPUT, ShapeType.PARALLELOGRAM, "#f0fdf4"),
        "output": (NodeType.OUTPUT, ShapeType.PARALLELOGRAM, "#fdf2f8"),
        "document": (NodeType.DOCUMENT, ShapeType.NOTE, "#f5f3ff"),
        "database": (NodeType.DATABASE, ShapeType.CYLINDER, "#ecfeff"),
        "subroutine": (NodeType.SUBROUTINE, ShapeType.RECTANGLE, "#f1f5f9"),
        "preparation": (NodeType.PREPARATION, ShapeType.HEXAGON, "#fff7ed"),
        "connector": (NodeType.CONNECTOR, ShapeType.CIRCLE, "#f8fafc"),
    }

    nodes = []
    for s in args.get("steps", []):
        step_type = s.get("type", "process")
        node_type, shape, fill = type_map.get(step_type, (NodeType.PROCESS, ShapeType.ROUNDED_RECT, "#e0f2fe"))
        nodes.append(UVSNode(
            id=s["id"],
            label=s.get("label", s["id"]),
            type=node_type,
            shape=shape,
            style=Style(fill=fill, stroke="#334155")
        ))

    edges = []
    for c in args.get("connections", []):
        edges.append(UVSEdge(
            id=f"conn_{c['from']}_{c['to']}",
            source=c["from"],
            target=c["to"],
            label=c.get("label", c.get("condition", "")),
            type=EdgeType.DIRECTED
        ))

    schema = {
        "metadata": {"title": "Flowchart"},
        "layout": {"algorithm": "hierarchical", "direction": args.get("direction", "TB")},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_state_machine(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style

    nodes = []
    for s in args.get("states", []):
        if s.get("is_start") or s.get("type") == "start":
            node_type = NodeType.START
            shape = ShapeType.CIRCLE
            fill = "#000000"
        elif s.get("is_accepting") or s.get("type") in ("accepting", "final"):
            node_type = NodeType.FINAL
            shape = ShapeType.DOUBLE_CIRCLE
            fill = "#ffffff"
        else:
            node_type = NodeType.STATE
            shape = ShapeType.CIRCLE
            fill = "#ffffff"

        nodes.append(UVSNode(
            id=s["id"],
            label=s.get("label", s["id"]),
            type=node_type,
            shape=shape,
            style=Style(fill=fill, stroke="#1e293b", stroke_width=2)
        ))

    edges = []
    for t in args.get("transitions", []):
        label = t.get("symbol", t.get("label", ""))
        edges.append(UVSEdge(
            id=f"trans_{t['from']}_{t['to']}_{len(edges)}",
            source=t["from"],
            target=t["to"],
            label=label,
            type=EdgeType.DIRECTED,
            style=Style(stroke="#475569", font_size=12)
        ))

    schema = {
        "metadata": {"title": f"{args.get('machine_type', 'dfa').upper()} State Machine"},
        "layout": {"algorithm": "force_directed"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        renderer="graphviz-neato",
        width=args.get("width", 1000),
        height=args.get("height", 600)
    )

    return _execute_render(request)


async def _handle_render_tree(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style

    nodes = []
    for n in args.get("nodes", []):
        fill = "#ffffff"
        if n.get("color") == "red":
            fill = "#fecaca"
        elif n.get("color") == "black":
            fill = "#1e293b"

        nodes.append(UVSNode(
            id=n["id"],
            label=str(n.get("label", n.get("value", n["id"]))),
            type=NodeType.DEFAULT,
            shape=ShapeType.CIRCLE,
            style=Style(fill=fill, stroke="#334155", stroke_width=2)
        ))

    edges = []
    for e in args.get("edges", []):
        edges.append(UVSEdge(
            id=f"tree_{e['parent']}_{e['child']}",
            source=e["parent"],
            target=e["child"],
            label=e.get("label", ""),
            type=EdgeType.UNDIRECTED,
            style=Style(stroke="#64748b", stroke_width=1.5)
        ))

    schema = {
        "metadata": {"title": f"{args.get('tree_type', 'binary').replace('_', ' ').title()} Tree"},
        "layout": {"algorithm": args.get("layout", "tree")},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_uml(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style

    diagram_type = args.get("diagram_type", "class")

    nodes = []
    for el in args.get("elements", []):
        label = el.get("label", el["id"])
        attrs = el.get("attributes", [])
        methods = el.get("methods", [])

        if attrs or methods:
            label = f"{label}\n{'─' * 20}\n" + "\n".join(attrs) + f"\n{'─' * 20}\n" + "\n".join(methods)

        nodes.append(UVSNode(
            id=el["id"],
            label=label,
            type=NodeType.CLASS,
            shape=ShapeType.RECTANGLE,
            size=Size(width=180, height=100 + len(attrs) * 15 + len(methods) * 15),
            style=Style(fill="#fefce8", stroke="#a16207", stroke_width=1.5)
        ))

    edge_type_map = {
        "association": EdgeType.ASSOCIATION,
        "aggregation": EdgeType.AGGREGATION,
        "composition": EdgeType.COMPOSITION,
        "inheritance": EdgeType.INHERITANCE,
        "dependency": EdgeType.DEPENDENCY,
        "realization": EdgeType.REALIZATION,
        "generalization": EdgeType.GENERALIZATION,
    }

    edges = []
    for r in args.get("relationships", []):
        edges.append(UVSEdge(
            id=f"rel_{r['from']}_{r['to']}",
            source=r["from"],
            target=r["to"],
            label=r.get("label", ""),
            type=edge_type_map.get(r.get("type", "association"), EdgeType.ASSOCIATION)
        ))

    schema = {
        "metadata": {"title": f"UML {diagram_type.title()} Diagram"},
        "layout": {"algorithm": "hierarchical"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_architecture(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, UVSGroup, NodeType, EdgeType, ShapeType, Style, Size

    type_styles = {
        "system": ("#dbeafe", "#1d4ed8"),
        "container": ("#e0f2fe", "#0284c7"),
        "component": ("#f0fdf4", "#16a34a"),
        "service": ("#fef3c7", "#d97706"),
        "database": ("#fce7f3", "#db2777"),
        "queue": ("#f3e8ff", "#9333ea"),
        "cache": ("#ecfeff", "#0891b2"),
        "gateway": ("#fff7ed", "#ea580c"),
        "load_balancer": ("#f1f5f9", "#475569"),
        "cdn": ("#fefce8", "#ca8a04"),
        "storage": ("#f0fdf4", "#15803d"),
        "external": ("#f8fafc", "#94a3b8"),
    }

    nodes = []
    for c in args.get("components", []):
        fill, stroke = type_styles.get(c.get("type", "component"), ("#f1f5f9", "#475569"))
        label = c.get("label", c["id"])
        if c.get("technology"):
            label += f"\n[{c['technology']}]"

        nodes.append(UVSNode(
            id=c["id"],
            label=label,
            type=NodeType.COMPONENT,
            shape=ShapeType.ROUNDED_RECT,
            size=Size(width=160, height=80),
            style=Style(fill=fill, stroke=stroke, stroke_width=2)
        ))

    edges = []
    for conn in args.get("connections", []):
        label = conn.get("label", "")
        if conn.get("protocol"):
            label += f" ({conn['protocol']})" if label else conn["protocol"]

        edges.append(UVSEdge(
            id=f"conn_{conn['from']}_{conn['to']}",
            source=conn["from"],
            target=conn["to"],
            label=label,
            type=EdgeType.DIRECTED,
            style=Style(stroke="#64748b", stroke_width=1.5)
        ))

    groups = []
    for g in args.get("groups", []):
        groups.append(UVSGroup(
            id=g["id"],
            label=g.get("label", ""),
            nodes=g.get("components", []),
            style=Style(stroke="#94a3b8", stroke_dasharray="5,5")
        ))

    schema = {
        "metadata": {"title": f"{args.get('architecture_type', 'system').replace('_', ' ').title()} Architecture"},
        "layout": {"algorithm": "hierarchical"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges],
            "groups": [g.__dict__ for g in groups]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1400),
        height=args.get("height", 900)
    )

    return _execute_render(request)


async def _handle_render_er_diagram(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size

    nodes = []
    for entity in args.get("entities", []):
        attrs = entity.get("attributes", [])
        attr_lines = []
        for attr in attrs:
            prefix = "PK " if attr.get("is_primary") else ("FK " if attr.get("is_foreign") else "   ")
            attr_lines.append(f"{prefix}{attr.get('name', '')}: {attr.get('type', '')}")

        label = entity.get("label", entity["id"])
        if attr_lines:
            label += f"\n{'─' * 25}\n" + "\n".join(attr_lines)

        shape = ShapeType.RECTANGLE
        if entity.get("is_weak"):
            shape = ShapeType.DOUBLE_OCTAGON

        nodes.append(UVSNode(
            id=entity["id"],
            label=label,
            type=NodeType.ENTITY,
            shape=shape,
            size=Size(width=200, height=60 + len(attr_lines) * 18),
            style=Style(fill="#eff6ff", stroke="#1d4ed8", stroke_width=2)
        ))

    edges = []
    for rel in args.get("relationships", []):
        label = rel.get("label", "")
        if rel.get("cardinality"):
            label += f" [{rel['cardinality']}]" if label else rel["cardinality"]

        edges.append(UVSEdge(
            id=f"er_{rel['from']}_{rel['to']}",
            source=rel["from"],
            target=rel["to"],
            label=label,
            type=EdgeType.ASSOCIATION,
            style=Style(stroke="#475569", stroke_width=1.5)
        ))

    schema = {
        "metadata": {"title": "Entity-Relationship Diagram"},
        "layout": {"algorithm": "hierarchical"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_network(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size

    device_shapes = {
        "router": ShapeType.CIRCLE,
        "switch": ShapeType.RECTANGLE,
        "hub": ShapeType.CIRCLE,
        "server": ShapeType.RECTANGLE,
        "workstation": ShapeType.RECTANGLE,
        "firewall": ShapeType.HEXAGON,
        "cloud": ShapeType.CLOUD,
        "printer": ShapeType.RECTANGLE,
        "access_point": ShapeType.TRIANGLE,
        "modem": ShapeType.RECTANGLE,
        "load_balancer": ShapeType.DIAMOND,
    }

    device_colors = {
        "router": ("#dbeafe", "#1d4ed8"),
        "switch": ("#e0f2fe", "#0284c7"),
        "server": ("#f0fdf4", "#16a34a"),
        "firewall": ("#fef2f2", "#dc2626"),
        "cloud": ("#f8fafc", "#94a3b8"),
        "workstation": ("#fefce8", "#ca8a04"),
    }

    nodes = []
    for d in args.get("devices", []):
        device_type = d.get("type", "workstation")
        shape = device_shapes.get(device_type, ShapeType.RECTANGLE)
        fill, stroke = device_colors.get(device_type, ("#f1f5f9", "#475569"))

        label = d.get("label", d["id"])
        if d.get("ip"):
            label += f"\n{d['ip']}"

        nodes.append(UVSNode(
            id=d["id"],
            label=label,
            type=NodeType.DEVICE,
            shape=shape,
            size=Size(width=120, height=70),
            style=Style(fill=fill, stroke=stroke, stroke_width=2)
        ))

    edges = []
    for link in args.get("links", []):
        label = link.get("label", "")
        if link.get("bandwidth"):
            label += f" ({link['bandwidth']})" if label else link["bandwidth"]

        style = Style(stroke="#64748b", stroke_width=1.5)
        if link.get("type") == "wireless":
            style.stroke_dasharray = "5,5"

        edges.append(UVSEdge(
            id=f"link_{link['from']}_{link['to']}",
            source=link["from"],
            target=link["to"],
            label=label,
            type=EdgeType.UNDIRECTED,
            style=style
        ))

    schema = {
        "metadata": {"title": f"{args.get('topology_type', 'star').title()} Network Topology"},
        "layout": {"algorithm": "force_directed"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        renderer="graphviz-neato",
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_mindmap(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style

    nodes = []
    edges = []

    root_id = "root"
    nodes.append(UVSNode(
        id=root_id,
        label=args.get("central_topic", "Central Topic"),
        type=NodeType.CENTRAL_IDEA,
        shape=ShapeType.CIRCLE,
        size=Size(width=140, height=140),
        style=Style(fill="#fef3c7", stroke="#d97706", stroke_width=3, font_size=16, font_weight="bold")
    ))

    colors = ["#dbeafe", "#dcfce7", "#fce7f3", "#f3e8ff", "#ecfeff", "#fff7ed"]
    strokes = ["#1d4ed8", "#16a34a", "#db2777", "#9333ea", "#0891b2", "#ea580c"]

    for i, branch in enumerate(args.get("branches", [])):
        branch_id = f"branch_{i}"
        color_idx = i % len(colors)

        nodes.append(UVSNode(
            id=branch_id,
            label=branch.get("label", f"Branch {i+1}"),
            type=NodeType.TOPIC,
            shape=ShapeType.ELLIPSE,
            size=Size(width=120, height=60),
            style=Style(fill=colors[color_idx], stroke=strokes[color_idx], stroke_width=2)
        ))

        edges.append(UVSEdge(
            id=f"edge_root_{branch_id}",
            source=root_id,
            target=branch_id,
            type=EdgeType.UNDIRECTED,
            style=Style(stroke=strokes[color_idx], stroke_width=2)
        ))

        for j, child in enumerate(branch.get("children", [])):
            child_label = child.get("label", "") if isinstance(child, dict) else str(child)
            child_id = f"child_{i}_{j}"

            nodes.append(UVSNode(
                id=child_id,
                label=child_label,
                type=NodeType.SUBTOPIC,
                shape=ShapeType.ELLIPSE,
                size=Size(width=100, height=50),
                style=Style(fill="#f8fafc", stroke=strokes[color_idx], stroke_width=1.5, font_size=12)
            ))

            edges.append(UVSEdge(
                id=f"edge_{branch_id}_{child_id}",
                source=branch_id,
                target=child_id,
                type=EdgeType.UNDIRECTED,
                style=Style(stroke=strokes[color_idx], stroke_width=1)
            ))

    schema = {
        "metadata": {"title": "Mind Map"},
        "layout": {"algorithm": "radial_tree"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        renderer="graphviz-twopi",
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_timeline(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.core.uvs import UVSNode, UVSEdge, NodeType, EdgeType, ShapeType, Style, Size

    nodes = []
    edges = []

    events = args.get("events", [])
    for i, event in enumerate(events):
        node_id = f"event_{i}"
        label = event.get("label", f"Event {i+1}")
        if event.get("date"):
            label += f"\n{event['date']}"
        elif event.get("start_date"):
            label += f"\n{event['start_date']}"

        nodes.append(UVSNode(
            id=node_id,
            label=label,
            type=NodeType.MILESTONE,
            shape=ShapeType.ROUNDED_RECT,
            size=Size(width=160, height=70),
            style=Style(fill="#eff6ff", stroke="#1d4ed8", stroke_width=2)
        ))

        if i > 0:
            edges.append(UVSEdge(
                id=f"timeline_{i-1}_{i}",
                source=f"event_{i-1}",
                target=node_id,
                type=EdgeType.DIRECTED,
                style=Style(stroke="#94a3b8", stroke_width=2)
            ))

    schema = {
        "metadata": {"title": "Timeline"},
        "layout": {"algorithm": "hierarchical", "direction": "LR"},
        "elements": {
            "nodes": [n.__dict__ for n in nodes],
            "edges": [e.__dict__ for e in edges]
        }
    }

    request = RenderRequest(
        schema=schema,
        export_format=args.get("format", "svg"),
        width=args.get("width", 1400),
        height=args.get("height", 600)
    )

    return _execute_render(request)


async def _handle_render_from_dot(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.schemas.converters import DOTConverter

    converter = DOTConverter()
    uvs = converter.to_uvs(args["dot_source"])

    request = RenderRequest(
        schema=uvs.to_dict(),
        export_format=args.get("format", "svg"),
        renderer=f"graphviz-{args.get('engine', 'dot')}",
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_from_mermaid(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.schemas.converters import MermaidConverter

    converter = MermaidConverter()
    uvs = converter.to_uvs(args["mermaid_source"])

    request = RenderRequest(
        schema=uvs.to_dict(),
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800),
        theme=args.get("theme", "default")
    )

    return _execute_render(request)


async def _handle_render_from_plantuml(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    from drawing_engine.schemas.converters import PlantUMLConverter

    converter = PlantUMLConverter()
    uvs = converter.to_uvs(args["plantuml_source"])

    request = RenderRequest(
        schema=uvs.to_dict(),
        export_format=args.get("format", "svg"),
        width=args.get("width", 1200),
        height=args.get("height", 800)
    )

    return _execute_render(request)


async def _handle_render_diagram(args: dict[str, Any]) -> list[TextContent | ImageContent]:
    request = RenderRequest(
        schema=args["schema"],
        export_format=args.get("format", "svg"),
        renderer=args.get("renderer", "svgwrite"),
        width=args.get("width", 1200),
        height=args.get("height", 800),
        dpi=args.get("dpi", 150),
        theme=args.get("theme", "light")
    )

    return _execute_render(request)


async def _handle_list_visualization_types(args: dict[str, Any]) -> list[TextContent]:
    types = engine.list_visualization_types()
    category = args.get("category")
    if category:
        types = [t for t in types if t["category"] == category]

    output = json.dumps(types, indent=2)
    return [TextContent(type="text", text=output)]


async def _handle_list_renderers(args: dict[str, Any]) -> list[TextContent]:
    renderers = engine.list_renderers()
    output = json.dumps(renderers, indent=2)
    return [TextContent(type="text", text=output)]


async def _handle_cache_stats(args: dict[str, Any]) -> list[TextContent]:
    stats = engine.cache_stats()
    output = json.dumps(stats, indent=2)
    return [TextContent(type="text", text=output)]


def _execute_render(request: RenderRequest) -> list[TextContent | ImageContent]:
    response = engine.render(request)

    if not response.success:
        return [TextContent(type="text", text=f"Render failed: {response.error}")]

    if response.format == "svg":
        svg_text = response.data.decode("utf-8") if isinstance(response.data, bytes) else response.data
        return [TextContent(type="text", text=svg_text)]
    elif response.format in ("png", "pdf"):
        b64_data = base64.b64encode(response.data).decode("utf-8")
        mime_type = "image/png" if response.format == "png" else "application/pdf"
        return [ImageContent(
            type="image",
            data=b64_data,
            mimeType=mime_type
        )]

    return [TextContent(type="text", text=f"Rendered {response.format} ({len(response.data)} bytes)")]


from drawing_engine.core.uvs import Size


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())