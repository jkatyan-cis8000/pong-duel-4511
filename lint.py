#!/usr/bin/env python3
"""
Linter for enforcing source architecture rules.

Rules:
1. Every source file under src/ belongs in exactly one layer directory.
2. Imports may only target layers in the file's own "may import from" set.
3. No file exceeds 300 lines.
4. No file under src/ imports from outside src/.
"""

import ast
import os
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

# Define layer order (forward dependency direction)
LAYER_ORDER = ["types", "config", "repo", "service", "runtime", "ui"]
LAYER_DEPS = {
    "types": {"types"},
    "config": {"types", "config"},
    "repo": {"types", "config", "repo"},
    "service": {"types", "config", "repo", "providers", "service"},
    "runtime": {"types", "config", "repo", "service", "providers", "runtime"},
    "ui": {"types", "config", "service", "runtime", "providers", "ui"},
    "providers": {"types", "config", "utils", "providers"},
    "utils": {"utils"},
}

SRC_DIR = Path(__file__).parent / "src"
MAX_LINES = 300


def get_file_layer(file_path: Path) -> Tuple[str, str]:
    """Return (layer_name, relative_path) for a file under src/."""
    rel_path = file_path.relative_to(SRC_DIR)
    parts = rel_path.parts
    if len(parts) == 0:
        return "", ""
    if len(parts) == 1:
        # File directly under src/ (not in a layer)
        return "", str(rel_path)
    layer = parts[0]
    return layer, str(rel_path)


def get_imports(file_path: Path) -> List[str]:
    """Extract all import paths from a Python file."""
    imports = []
    try:
        with open(file_path, "r") as f:
            tree = ast.parse(f.read(), filename=str(file_path))
    except SyntaxError:
        return imports

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module.split(".")[0])

    return imports


def find_violations() -> List[str]:
    """Find all linting violations."""
    violations = []
    python_files = list(SRC_DIR.rglob("*.py"))

    for file_path in python_files:
        layer, rel_path = get_file_layer(file_path)

        # Check: every file must be in a layer directory
        if not layer or layer not in LAYER_DEPS:
            violations.append(
                f"{rel_path}: File must be inside a layer directory "
                f"({', '.join(LAYER_DEPS.keys())})"
            )
            continue

        # Check: file line count
        with open(file_path, "r") as f:
            lines = f.readlines()
            if len(lines) > MAX_LINES:
                violations.append(
                    f"{rel_path}: File has {len(lines)} lines (max {MAX_LINES})"
                )

        # Check: imports respect layer dependencies
        imports = get_imports(file_path)
        allowed_deps = LAYER_DEPS[layer]

        for imp in imports:
            # Check if import is from a layer directory
            if imp in LAYER_DEPS:
                if imp not in allowed_deps:
                    violations.append(
                        f"{rel_path}: Cannot import from '{imp}' - "
                        f"layer '{layer}' may only import from: {sorted(allowed_deps)}"
                    )
            else:
                # Import from outside src/ - check if it's an external module
                # We allow stdlib imports (like sys, os, pygame, etc.)
                # but flag imports that look like they might be from src/
                potential_src_import = SRC_DIR / imp
                if potential_src_import.exists() or (potential_src_import.with_suffix(".py")).exists():
                    violations.append(
                        f"{rel_path}: Cannot import '{imp}' - external imports "
                        f"from src/ are not allowed"
                    )

    # Check: no files outside of src/
    for root, dirs, files in os.walk(Path.cwd()):
        # Skip hidden directories and tests
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "tests"]
        
        for file in files:
            if file.endswith(".py"):
                full_path = Path(root) / file
                rel_path = full_path.relative_to(Path.cwd())
                
                # Check if file is inside src/ but not in a layer
                if "src/" in str(rel_path) and "src/" == str(rel_path)[:4]:
                    parts = rel_path.parts
                    if len(parts) > 1 and parts[0] == "src":
                        inner = rel_path.relative_to("src")
                        if len(inner.parts) > 0 and inner.parts[0] not in LAYER_DEPS:
                            violations.append(
                                f"{rel_path}: File must be inside a layer directory "
                                f"({', '.join(LAYER_DEPS.keys())})"
                            )

    return violations


def main():
    violations = find_violations()
    
    if violations:
        print("Linting failed:")
        for v in violations:
            print(f"  - {v}")
        sys.exit(1)
    
    print("Linting passed!")
    sys.exit(0)


if __name__ == "__main__":
    main()
