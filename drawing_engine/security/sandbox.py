"""
Security sandbox and input validation
"""
from __future__ import annotations

import json
import sys
import os
from typing import Any
from dataclasses import dataclass
from functools import wraps
import threading
import time

try:
    import resource
    _HAS_RESOURCE = True
except ImportError:
    resource = None
    _HAS_RESOURCE = False

try:
    import signal
    _HAS_SIGNAL = True
except ImportError:
    signal = None
    _HAS_SIGNAL = False


@dataclass
class SecurityConfig:
    max_memory_mb: int = 512
    max_cpu_percent: int = 50
    max_execution_time_ms: int = 30000
    allowed_modules: list[str] = None
    blocked_modules: list[str] = None
    allowed_paths: list[str] = None
    blocked_paths: list[str] = None
    max_nodes: int = 1000
    max_edges: int = 5000
    max_schema_size_mb: int = 10
    allowed_schema_types: list[str] = None
    allowed_export_formats: list[str] = None

    def __post_init__(self):
        if self.allowed_modules is None:
            self.allowed_modules = [
                "graphviz", "networkx", "svgwrite", "cairosvg",
                "PIL", "numpy", "json", "math", "random", "collections",
                "itertools", "functools", "dataclasses", "typing",
                "pathlib", "io", "base64", "hashlib", "uuid", "time"
            ]
        if self.blocked_modules is None:
            self.blocked_modules = [
                "os", "sys", "subprocess", "threading", "multiprocessing",
                "socket", "urllib", "requests", "http", "ftplib",
                "pickle", "marshal", "shelve", "dbm", "sqlite3"
            ]
        if self.allowed_paths is None:
            self.allowed_paths = [
                "drawing_engine/cache",
                "drawing_engine/examples",
                "drawing_engine/tests/output"
            ]
        if self.blocked_paths is None:
            self.blocked_paths = [
                "/etc", "/root", "/home", "C:\\Windows", "C:\\Users"
            ]
        if self.allowed_schema_types is None:
            self.allowed_schema_types = ["json", "dot", "mermaid", "plantuml", "manual"]
        if self.allowed_export_formats is None:
            self.allowed_export_formats = ["svg", "png", "pdf", "json"]


class SecurityError(Exception):
    pass


class ValidationError(Exception):
    pass


class InputValidator:
    def __init__(self, config: SecurityConfig):
        self.config = config

    def validate_schema(self, schema: dict[str, Any]) -> list[str]:
        errors = []

        if not isinstance(schema, dict):
            errors.append("Schema must be a dictionary")
            return errors

        schema_size = len(json.dumps(schema))
        if schema_size > self.config.max_schema_size_mb * 1024 * 1024:
            errors.append(f"Schema size exceeds {self.config.max_schema_size_mb}MB limit")

        schema_type = schema.get("type", "manual")
        if schema_type not in self.config.allowed_schema_types:
            errors.append(f"Schema type '{schema_type}' not allowed")

        if "elements" not in schema:
            errors.append("Schema missing required 'elements' field")
            return errors

        if "elements" in schema:
            nodes = schema["elements"].get("nodes", [])
            edges = schema["elements"].get("edges", [])

            if len(nodes) == 0:
                errors.append("Schema must contain at least one node")

            if len(nodes) > self.config.max_nodes:
                errors.append(f"Node count ({len(nodes)}) exceeds maximum ({self.config.max_nodes})")

            if len(edges) > self.config.max_edges:
                errors.append(f"Edge count ({len(edges)}) exceeds maximum ({self.config.max_edges})")

            node_ids = set()
            for node in nodes:
                if "id" not in node:
                    errors.append("Node missing required 'id' field")
                elif node["id"] in node_ids:
                    errors.append(f"Duplicate node ID: {node['id']}")
                else:
                    node_ids.add(node["id"])

            for edge in edges:
                if "source" not in edge or "target" not in edge:
                    errors.append("Edge missing required 'source' or 'target' field")
                elif edge["source"] not in node_ids:
                    errors.append(f"Edge references non-existent source node: {edge['source']}")
                elif edge["target"] not in node_ids:
                    errors.append(f"Edge references non-existent target node: {edge['target']}")

        export_format = schema.get("metadata", {}).get("export_format", "svg")
        if export_format not in self.config.allowed_export_formats:
            errors.append(f"Export format '{export_format}' not allowed")

        return errors

    def validate_render_options(self, options: dict[str, Any]) -> list[str]:
        errors = []

        width = options.get("width", 800)
        height = options.get("height", 600)
        if width > 10000 or height > 10000:
            errors.append("Canvas dimensions exceed maximum (10000x10000)")

        dpi = options.get("dpi", 150)
        if dpi > 600:
            errors.append("DPI exceeds maximum (600)")

        format_val = options.get("format", "svg")
        if format_val not in self.config.allowed_export_formats:
            errors.append(f"Export format '{format_val}' not allowed")

        return errors


class Sandbox:
    def __init__(self, config: SecurityConfig):
        self.config = config
        self._original_modules = set(sys.modules.keys())
        self._memory_limit_bytes = config.max_memory_mb * 1024 * 1024

    def __enter__(self):
        self._set_limits()
        self._block_modules()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._restore_modules()

    def _set_limits(self):
        try:
            resource.setrlimit(resource.RLIMIT_AS, (self._memory_limit_bytes, self._memory_limit_bytes))
            resource.setrlimit(resource.RLIMIT_CPU, (self.config.max_execution_time_ms // 1000, self.config.max_execution_time_ms // 1000))
        except Exception:
            pass

    def _block_modules(self):
        for module_name in self.config.blocked_modules:
            if module_name in sys.modules:
                del sys.modules[module_name]
            sys.modules[module_name] = None

        original_import = __builtins__.__import__

        def restricted_import(name, *args, **kwargs):
            if name in self.config.blocked_modules:
                raise SecurityError(f"Import of '{name}' is not allowed")
            if self.config.allowed_modules and name not in self.config.allowed_modules:
                if not name.startswith("_") and "." not in name:
                    raise SecurityError(f"Import of '{name}' is not in allowed list")
            return original_import(name, *args, **kwargs)

        __builtins__.__import__ = restricted_import

    def _restore_modules(self):
        for mod_name in list(sys.modules.keys()):
            if mod_name not in self._original_modules:
                del sys.modules[mod_name]


class ExecutionTimeout:
    def __init__(self, timeout_ms: int):
        self.timeout_ms = timeout_ms
        self.timer = None

    def __enter__(self):
        def timeout_handler(signum, frame):
            raise TimeoutError(f"Execution exceeded {self.timeout_ms}ms limit")

        self.timer = threading.Timer(self.timeout_ms / 1000, timeout_handler)
        self.timer.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.timer:
            self.timer.cancel()


def with_security(config: SecurityConfig):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            with Sandbox(config):
                with ExecutionTimeout(config.max_execution_time_ms):
                    return func(*args, **kwargs)
        return wrapper
    return decorator


class PathValidator:
    def __init__(self, config: SecurityConfig):
        self.config = config

    def is_allowed(self, path: str) -> bool:
        abs_path = os.path.abspath(path)

        for blocked in self.config.blocked_paths:
            if abs_path.startswith(os.path.abspath(blocked)):
                return False

        for allowed in self.config.allowed_paths:
            if abs_path.startswith(os.path.abspath(allowed)):
                return True

        return False