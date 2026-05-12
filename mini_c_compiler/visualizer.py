# =============================================================================
# visualizer.py - Graphviz AST Visualizer for Mini-C Compiler
# =============================================================================
# Generates a .dot file and renders it as a PNG/PDF diagram using Graphviz.
# Falls back gracefully if graphviz is not installed.
# =============================================================================

from ast_generator import ASTNode
from utils import Colors, print_colored, print_warning, print_success


# Node shape/color palette for different AST node types
_STYLE = {
    'Program':   ('box',     '#2196F3', 'white'),   # Blue
    'VarDecl':   ('ellipse', '#4CAF50', 'white'),   # Green
    'ArrDecl':   ('ellipse', '#8BC34A', 'white'),   # Light green
    'Assign':    ('diamond', '#FF9800', 'black'),   # Orange
    'ArrAssign': ('diamond', '#FF5722', 'white'),   # Deep orange
    'BinOp':     ('circle',  '#9C27B0', 'white'),   # Purple
    'UnaryOp':   ('circle',  '#673AB7', 'white'),   # Deep purple
    'If':        ('hexagon', '#F44336', 'white'),   # Red
    'While':     ('hexagon', '#E91E63', 'white'),   # Pink
    'For':       ('hexagon', '#FF4081', 'white'),   # Pink accent
    'Block':     ('box',     '#607D8B', 'white'),   # Blue-grey
    'Print':     ('box',     '#00BCD4', 'black'),   # Cyan
    'ID':        ('box',     '#795548', 'white'),   # Brown
    'IConst':    ('box',     '#009688', 'white'),   # Teal
    'FConst':    ('box',     '#00897B', 'white'),   # Teal variant
    'ArrAccess': ('box',     '#5D4037', 'white'),   # Dark brown
}

_DEFAULT_STYLE = ('box', '#455A64', 'white')


def _node_id(n: int) -> str:
    return f"node_{n}"


class ASTVisualizer:
    """
    Converts an AST to a Graphviz DOT representation and renders it.
    """

    def __init__(self):
        self._counter = 0
        self._nodes: list[str] = []
        self._edges: list[str] = []

    def _next_id(self) -> str:
        self._counter += 1
        return _node_id(self._counter)

    def _add_node(self, nid: str, label: str, node_type: str):
        shape, bgcolor, fontcolor = _STYLE.get(node_type, _DEFAULT_STYLE)
        self._nodes.append(
            f'  {nid} [label="{label}", shape={shape}, '
            f'style=filled, fillcolor="{bgcolor}", '
            f'fontcolor="{fontcolor}", fontname="Helvetica-Bold", fontsize=11];'
        )

    def _add_edge(self, parent_id: str, child_id: str):
        self._edges.append(f'  {parent_id} -> {child_id};')

    def _build(self, node: ASTNode, parent_id: str = None) -> str:
        """Recursively build DOT nodes/edges. Returns this node's ID."""
        if node is None:
            return None

        nid = self._next_id()

        # Build human-readable label
        if node.value is not None:
            val_str = str(node.value).replace('"', "'")
            label   = f"{node.node_type}\\n{val_str}"
        else:
            label = node.node_type

        self._add_node(nid, label, node.node_type)

        if parent_id:
            self._add_edge(parent_id, nid)

        for child in node.children:
            self._build(child, nid)

        return nid

    def generate_dot(self, ast_root: ASTNode) -> str:
        """Build and return the full DOT source string."""
        self._counter = 0
        self._nodes   = []
        self._edges   = []

        self._build(ast_root)

        dot_lines = [
            'digraph AST {',
            '  graph [rankdir=TB, bgcolor="#1a1a2e", pad=0.5];',
            '  edge  [color="#aaaaaa", arrowsize=0.7];',
        ]
        dot_lines.extend(self._nodes)
        dot_lines.extend(self._edges)
        dot_lines.append('}')

        return '\n'.join(dot_lines)

    def render(self, ast_root: ASTNode,
               output_path: str = 'ast_output',
               fmt: str = 'png') -> bool:
        """
        Generate the AST diagram.

        Args:
            ast_root    : Root ASTNode
            output_path : Output file path (without extension)
            fmt         : Output format — 'png' or 'pdf'

        Returns:
            True if rendering succeeded, False otherwise.
        """
        dot_source = self.generate_dot(ast_root)

        # Save .dot file regardless
        dot_file = output_path + '.dot'
        with open(dot_file, 'w') as f:
            f.write(dot_source)
        print_colored(f"  DOT source saved to '{dot_file}'", Colors.GREEN)

        # Try graphviz library
        try:
            import graphviz as gv   # type: ignore

            src = gv.Source(dot_source)
            src.render(filename=output_path, format=fmt, cleanup=True)
            print_success(f"AST diagram rendered → '{output_path}.{fmt}'")
            return True

        except ImportError:
            # Try calling the 'dot' CLI directly
            import subprocess, shutil
            if shutil.which('dot'):
                result = subprocess.run(
                    ['dot', f'-T{fmt}', dot_file, '-o', f'{output_path}.{fmt}'],
                    capture_output=True
                )
                if result.returncode == 0:
                    print_success(
                        f"AST diagram rendered via CLI → '{output_path}.{fmt}'"
                    )
                    return True
                else:
                    print_warning("Graphviz CLI 'dot' failed. "
                                  "See the .dot file and render manually.")
            else:
                print_warning(
                    "graphviz not installed. "
                    "Run: pip install graphviz   (and install Graphviz binaries). "
                    f"DOT source is saved at '{dot_file}' — you can paste it at "
                    "https://dreampuf.github.io/GraphvizOnline/"
                )
            return False
