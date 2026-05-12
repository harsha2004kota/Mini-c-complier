# =============================================================================
# ast_generator.py - Abstract Syntax Tree Node Definitions
# =============================================================================
# Defines all AST node classes used by the parser.
# Each node stores its children so the tree can be walked by later phases.
# =============================================================================


class ASTNode:
    """Base class for every AST node."""

    def __init__(self, node_type: str, children=None, value=None, line=None):
        self.node_type = node_type        # e.g. 'BinOp', 'Assign', 'If'
        self.children  = children or []  # Sub-nodes
        self.value     = value           # Leaf value (literals, names)
        self.line      = line            # Source line number for error msgs

    def __repr__(self):
        if self.value is not None:
            return f"ASTNode({self.node_type}, value={self.value!r})"
        return f"ASTNode({self.node_type}, children={len(self.children)})"


# ---------------------------------------------------------------------------
# Convenience factory functions (cleaner code in parser.py)
# ---------------------------------------------------------------------------

def make_program(stmts):
    """Root node of the entire program."""
    return ASTNode('Program', children=stmts)


def make_var_decl(var_type, name, init_val=None, line=None):
    """Variable declaration: int x;  or  int x = 5;"""
    children = [init_val] if init_val else []
    return ASTNode('VarDecl', children=children, value=(var_type, name), line=line)


def make_arr_decl(var_type, name, size, line=None):
    """Array declaration: int arr[10];"""
    return ASTNode('ArrDecl', value=(var_type, name, size), line=line)


def make_assign(target, expr, line=None):
    """Assignment statement: x = expr;"""
    return ASTNode('Assign', children=[target, expr], line=line)


def make_arr_assign(name, index_expr, expr, line=None):
    """Array element assignment: arr[i] = expr;"""
    return ASTNode('ArrAssign', children=[index_expr, expr], value=name, line=line)


def make_binop(op, left, right, line=None):
    """Binary operation: left op right"""
    return ASTNode('BinOp', children=[left, right], value=op, line=line)


def make_unaryop(op, operand, line=None):
    """Unary operation: !x"""
    return ASTNode('UnaryOp', children=[operand], value=op, line=line)


def make_if(cond, then_body, else_body=None, line=None):
    """If (and optional else) statement."""
    children = [cond, then_body]
    if else_body:
        children.append(else_body)
    return ASTNode('If', children=children, line=line)


def make_while(cond, body, line=None):
    """While loop."""
    return ASTNode('While', children=[cond, body], line=line)


def make_for(init, cond, update, body, line=None):
    """For loop."""
    return ASTNode('For', children=[init, cond, update, body], line=line)


def make_block(stmts, line=None):
    """A block of statements { ... }"""
    return ASTNode('Block', children=stmts, line=line)


def make_print(expr, line=None):
    """print(expr);"""
    return ASTNode('Print', children=[expr], line=line)


def make_id(name, line=None):
    """Identifier reference."""
    return ASTNode('ID', value=name, line=line)


def make_arr_access(name, index_expr, line=None):
    """Array element access: arr[i]"""
    return ASTNode('ArrAccess', children=[index_expr], value=name, line=line)


def make_iconst(val, line=None):
    """Integer literal."""
    return ASTNode('IConst', value=val, line=line)


def make_fconst(val, line=None):
    """Float literal."""
    return ASTNode('FConst', value=val, line=line)


# ---------------------------------------------------------------------------
# AST Pretty-Printer
# ---------------------------------------------------------------------------

def print_ast(node, indent: int = 0, prefix: str = ""):
    """
    Recursively print the AST in a tree-like format.

    Args:
        node   : ASTNode to print
        indent : Current indentation depth
        prefix : Branch prefix string for visual tree lines
    """
    if node is None:
        return

    PAD   = "    "
    PIPE  = "│   "
    TEE   = "├── "
    LAST  = "└── "

    from utils import Colors, print_colored

    # Build display label
    if node.value is not None:
        label = f"{node.node_type}  [{node.value!r}]"
    else:
        label = node.node_type

    # Color by node type
    color_map = {
        'Program':   Colors.CYAN,
        'VarDecl':   Colors.BLUE,
        'ArrDecl':   Colors.BLUE,
        'Assign':    Colors.YELLOW,
        'ArrAssign': Colors.YELLOW,
        'BinOp':     Colors.GREEN,
        'UnaryOp':   Colors.GREEN,
        'If':        Colors.MAGENTA,
        'While':     Colors.MAGENTA,
        'For':       Colors.MAGENTA,
        'Block':     Colors.WHITE,
        'Print':     Colors.ORANGE,
        'ID':        Colors.WHITE,
        'IConst':    Colors.GREEN,
        'FConst':    Colors.GREEN,
    }
    color = color_map.get(node.node_type, Colors.WHITE)
    print(f"{prefix}{print_colored(label, color, ret=True)}")

    # Recurse into children
    for i, child in enumerate(node.children):
        is_last = (i == len(node.children) - 1)
        connector  = LAST if is_last else TEE
        child_pad  = PAD  if is_last else PIPE
        print_ast(child, indent + 1, prefix + child_pad + connector)
