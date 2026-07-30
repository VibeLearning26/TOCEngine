# TOCEngine

A universal drawing and visualization engine for Theory of Computation (TOC) diagrams — DFA, NFA, PDA, Turing Machines, transition graphs, flowcharts, ER diagrams, and architecture diagrams.

Renders diagrams to SVG using Graphviz or svgwrite, with support for DOT, Mermaid, and PlantUML source formats.

## Features

- **State machines**: DFA, NFA, PDA, TM with start/accepting state notation
- **Graph layouts**: force-directed, hierarchical, circular, tree, grid
- **Source converters**: DOT (Graphviz), Mermaid, PlantUML → internal UVS schema
- **Renderers**: Graphviz (dot/neato/circo/twopi/fdp), svgwrite (pure Python)
- **Export formats**: SVG, PNG (via cairosvg)
- **Caching**: disk and memory backends with LRU eviction
- **Security**: input validation, node/edge limits, sandboxed execution
- **Templates**: pre-styled DFA/NFA/flowchart/ER/architecture templates
- **MCP server**: Model Context Protocol integration for AI tool use

## Setup

### Prerequisites

- Python 3.10+
- [Graphviz](https://graphviz.org/download/) system binary (for the graphviz renderer)

### Install

```bash
git clone https://github.com/VibeLearning26/TOCEngine.git
cd TOCEngine
pip install -r requirements.txt
```

### Verify

```bash
python -c "from drawing_engine import UniversalDrawingEngine, RenderRequest; print('OK')"
```

## Usage

### Render a DFA from a schema

```python
from drawing_engine import UniversalDrawingEngine, RenderRequest

engine = UniversalDrawingEngine()

schema = {
    "version": "1.0",
    "canvas": {"width": 800, "height": 500},
    "layout": {"algorithm": "dot", "direction": "LR"},
    "elements": {
        "nodes": [
            {"id": "q0", "type": "state", "label": "q0", "shape": "circle",
             "position": {"x": 0, "y": 0}, "size": {"width": 50, "height": 50},
             "style": {"fill": "#ffffff", "stroke": "#1e293b", "stroke_width": 2}},
            {"id": "q1", "type": "state", "label": "q1", "shape": "double_circle",
             "position": {"x": 0, "y": 0}, "size": {"width": 50, "height": 50},
             "style": {"fill": "#ffffff", "stroke": "#1e293b", "stroke_width": 2}},
        ],
        "edges": [
            {"id": "t0", "source": "q0", "target": "q1", "type": "directed",
             "label": "0,1", "style": {"stroke": "#334155", "stroke_width": 1.5}},
        ],
        "groups": [],
        "annotations": [],
    },
}

response = engine.render(RenderRequest(schema=schema, export_format="svg", renderer="svgwrite"))
if response.success:
    with open("dfa.svg", "wb") as f:
        f.write(response.data)
```

### Render from DOT source

```python
response = engine.render(RenderRequest(
    source="digraph { q0 -> q1 [label=\"0\"] q1 -> q1 [label=\"1\"] }",
    source_format="dot",
    export_format="svg",
))
```

### Render from Mermaid

```python
response = engine.render(RenderRequest(
    source="flowchart LR\n  A[Start] --> B{Check}\n  B -->|Yes| C[Accept]",
    source_format="mermaid",
    export_format="svg",
))
```

### Use a pre-styled template

```python
response = engine.render_from_template(
    template_name="dfa",
    title="Even number of 1s",
    nodes=[
        {"id": "q0", "label": "q0", "type": "start"},
        {"id": "q1", "label": "q1", "type": "accepting"},
    ],
    edges=[
        {"source": "q0", "target": "q1", "label": "1"},
        {"source": "q1", "target": "q0", "label": "1"},
        {"source": "q0", "target": "q0", "label": "0"},
        {"source": "q1", "target": "q1", "label": "0"},
    ],
)
```

## Project Structure

```
drawing_engine/
├── engine.py            # Main orchestrator (UniversalDrawingEngine)
├── core/                # UVS (Universal Visual Schema) data model
├── layout/              # Layout algorithms (force, hierarchical, circular, tree, grid)
├── renderers/           # SVG renderers (graphviz, svgwrite, cairosvg)
├── export/              # Export manager (format routing)
├── schemas/             # Source converters (DOT, Mermaid, PlantUML) + JSON schemas
├── templates/           # Pre-styled diagram templates
├── registry/            # Visualization type registry
├── cache/               # Render caching (disk + memory)
├── security/            # Input validation and sandboxing
├── mcp/                 # MCP server for AI tool integration
├── examples/            # Example scripts (DFA, BST, flowchart, ER, architecture)
└── tests/               # Test suite
```

## Running Tests

```bash
pip install pytest
pytest drawing_engine/tests/ -v
```

## Examples

```bash
python drawing_engine/examples/dfa_example.py
python drawing_engine/examples/flowchart_example.py
python drawing_engine/examples/bst_example.py
```
