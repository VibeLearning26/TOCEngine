"""Style templates for all diagram types - production defaults"""

DFA_TEMPLATE = {
    'title': 'DFA / NFA / State Machine',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'LR',
        'bgcolor': 'white',
        'pad': '0.2',
        'nodesep': '0.6',
        'ranksep': '1.0',
        'dpi': '150',
        'labelloc': 't',
        'fontsize': '14',
        'fontname': 'Helvetica-Bold',
    },
    'node_attr': {
        'shape': 'circle',
        'style': 'filled',
        'fontname': 'Helvetica-Bold',
        'fontsize': '13',
        'width': '0.5',
        'fixedsize': 'true',
        'penwidth': '2',
    },
    'edge_attr': {
        'fontname': 'Helvetica-Bold',
        'fontsize': '12',
        'penwidth': '1.5',
        'arrowsize': '0.7',
    },
    'start_state': {'fillcolor': 'black', 'shape': 'point', 'width': '0.01', 'label': ''},
    'start_edge': {'color': '#334155', 'penwidth': '1.5', 'arrowsize': '0.8'},
    'accepting_state': {'fillcolor': '#dbeafe', 'color': '#1e40af', 'peripheries': '2'},
    'normal_state': {'fillcolor': '#f1f5f9', 'color': '#334155', 'peripheries': '1'},
    'transition_a': {'color': '#2563eb', 'fontcolor': '#2563eb'},
    'transition_b': {'color': '#16a34a', 'fontcolor': '#16a34a'},
    'start_edge': {'color': '#334155', 'penwidth': '2', 'arrowsize': '1'},
}

FLOWCHART_TEMPLATE = {
    'title': 'Flowchart',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'TB',
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '0.8',
        'ranksep': '1.0',
        'dpi': '150',
    },
    'node_attr': {
        'fontname': 'Helvetica',
        'fontsize': '14',
        'style': 'filled',
        'penwidth': '2',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '13',
        'penwidth': '1.5',
        'arrowsize': '0.8',
    },
    'shapes': {
        'start': {'shape': 'ellipse', 'fillcolor': '#22c55e', 'color': '#15803d', 'fontcolor': 'white'},
        'end': {'shape': 'doublecircle', 'fillcolor': '#ef4444', 'color': '#b91c1c', 'fontcolor': 'white', 'width': '0.6'},
        'process': {'shape': 'box', 'fillcolor': '#e0f2fe', 'color': '#0284c7', 'style': 'filled,rounded'},
        'decision': {'shape': 'diamond', 'fillcolor': '#fef3c7', 'color': '#d97706'},
        'input': {'shape': 'parallelogram', 'fillcolor': '#f0fdf4', 'color': '#16a34a'},
        'output': {'shape': 'parallelogram', 'fillcolor': '#fdf2f8', 'color': '#db2777'},
        'document': {'shape': 'note', 'fillcolor': '#f5f3ff', 'color': '#7c3aed'},
        'database': {'shape': 'cylinder', 'fillcolor': '#ecfeff', 'color': '#0891b2'},
    },
}

GRAPH_TEMPLATE = {
    'title': 'Graph',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '1.0',
        'ranksep': '1.5',
        'dpi': '150',
    },
    'node_attr': {
        'shape': 'circle',
        'style': 'filled',
        'fontname': 'Helvetica-Bold',
        'fontsize': '14',
        'width': '0.7',
        'fixedsize': 'true',
        'penwidth': '2',
        'fillcolor': '#dbeafe',
        'color': '#1e40af',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '13',
        'penwidth': '1.5',
        'arrowsize': '0.8',
        'color': '#475569',
    },
}

TREE_TEMPLATE = {
    'title': 'Tree',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'TB',
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '0.8',
        'ranksep': '1.0',
        'dpi': '150',
    },
    'node_attr': {
        'shape': 'circle',
        'style': 'filled',
        'fontname': 'Helvetica-Bold',
        'fontsize': '14',
        'width': '0.6',
        'fixedsize': 'true',
        'penwidth': '2',
        'fillcolor': '#dbeafe',
        'color': '#1e40af',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'penwidth': '1.5',
        'color': '#64748b',
    },
}

ARCHITECTURE_TEMPLATE = {
    'title': 'Architecture',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'TB',
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '1.0',
        'ranksep': '1.2',
        'dpi': '150',
    },
    'node_attr': {
        'shape': 'box',
        'style': 'filled,rounded',
        'fontname': 'Helvetica',
        'fontsize': '13',
        'penwidth': '2',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'penwidth': '1.5',
        'arrowsize': '0.8',
        'color': '#475569',
    },
    'component_colors': {
        'system': ('#dbeafe', '#1d4ed8'),
        'container': ('#e0f2fe', '#0284c7'),
        'service': ('#fef3c7', '#d97706'),
        'database': ('#fce7f3', '#db2777'),
        'queue': ('#f3e8ff', '#9333ea'),
        'cache': ('#ecfeff', '#0891b2'),
        'gateway': ('#fff7ed', '#ea580c'),
        'external': ('#f8fafc', '#94a3b8'),
    },
}

ER_TEMPLATE = {
    'title': 'ER Diagram',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'LR',
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '1.2',
        'ranksep': '1.5',
        'dpi': '150',
    },
    'node_attr': {
        'shape': 'box',
        'style': 'filled,rounded',
        'fontname': 'Helvetica',
        'fontsize': '13',
        'penwidth': '2',
        'fillcolor': '#eff6ff',
        'color': '#1d4ed8',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'penwidth': '1.5',
        'color': '#475569',
    },
}

NETWORK_TEMPLATE = {
    'title': 'Network Topology',
    'engine': 'graphviz-neato',
    'graph_attr': {
        'bgcolor': 'white',
        'pad': '0.5',
        'dpi': '150',
    },
    'node_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'style': 'filled',
        'penwidth': '2',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '11',
        'penwidth': '1.5',
        'color': '#64748b',
    },
    'device_colors': {
        'router': ('#dbeafe', '#1d4ed8', 'circle'),
        'switch': ('#e0f2fe', '#0284c7', 'box'),
        'server': ('#f0fdf4', '#16a34a', 'box'),
        'firewall': ('#fef2f2', '#dc2626', 'hexagon'),
        'cloud': ('#f8fafc', '#94a3b8', 'cloud'),
        'workstation': ('#fefce8', '#ca8a04', 'box'),
    },
}

MINDMAP_TEMPLATE = {
    'title': 'Mind Map',
    'engine': 'graphviz-twopi',
    'graph_attr': {
        'bgcolor': 'white',
        'pad': '0.5',
        'dpi': '150',
    },
    'node_attr': {
        'fontname': 'Helvetica',
        'fontsize': '14',
        'style': 'filled',
        'penwidth': '2',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'penwidth': '1.5',
        'color': '#94a3b8',
    },
    'central': {'shape': 'circle', 'fillcolor': '#fef3c7', 'color': '#d97706', 'penwidth': '3', 'fontsize': '18', 'width': '1.2', 'fixedsize': 'true'},
    'branch': {'shape': 'ellipse', 'fillcolor': '#dbeafe', 'color': '#1d4ed8'},
    'leaf': {'shape': 'ellipse', 'fillcolor': '#f1f5f9', 'color': '#64748b', 'fontsize': '12'},
}

TIMELINE_TEMPLATE = {
    'title': 'Timeline',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'LR',
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '1.0',
        'ranksep': '2.0',
        'dpi': '150',
    },
    'node_attr': {
        'shape': 'box',
        'style': 'filled,rounded',
        'fontname': 'Helvetica',
        'fontsize': '13',
        'penwidth': '2',
        'fillcolor': '#eff6ff',
        'color': '#1d4ed8',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'penwidth': '2',
        'color': '#94a3b8',
        'arrowsize': '1',
    },
}

UML_TEMPLATE = {
    'title': 'UML Diagram',
    'engine': 'graphviz-dot',
    'graph_attr': {
        'rankdir': 'TB',
        'bgcolor': 'white',
        'pad': '0.5',
        'nodesep': '1.2',
        'ranksep': '1.5',
        'dpi': '150',
    },
    'node_attr': {
        'shape': 'box',
        'style': 'filled,rounded',
        'fontname': 'Helvetica',
        'fontsize': '13',
        'penwidth': '2',
        'fillcolor': '#fefce8',
        'color': '#a16207',
    },
    'edge_attr': {
        'fontname': 'Helvetica',
        'fontsize': '12',
        'penwidth': '1.5',
        'color': '#475569',
    },
}

ALL_TEMPLATES = {
    'dfa': DFA_TEMPLATE,
    'nfa': DFA_TEMPLATE,
    'state_machine': DFA_TEMPLATE,
    'flowchart': FLOWCHART_TEMPLATE,
    'graph': GRAPH_TEMPLATE,
    'tree': TREE_TEMPLATE,
    'architecture': ARCHITECTURE_TEMPLATE,
    'er_diagram': ER_TEMPLATE,
    'network': NETWORK_TEMPLATE,
    'mindmap': MINDMAP_TEMPLATE,
    'timeline': TIMELINE_TEMPLATE,
    'uml': UML_TEMPLATE,
}


def get_template(name: str) -> dict:
    return ALL_TEMPLATES.get(name, GRAPH_TEMPLATE)


def list_templates() -> list[str]:
    return list(ALL_TEMPLATES.keys())
