# =============================================================================
# semantic.py - Semantic Analyzer for Mini-C Compiler
# =============================================================================
# Walks the AST to:
#   1. Populate the symbol table (declarations)
#   2. Resolve identifier references (undeclared variable checks)
#   3. Perform type checking (type mismatch detection)
#   4. Validate array usage
# =============================================================================

from ast_generator import ASTNode
from symbol_table  import SymbolTable, Symbol
from utils         import Colors, print_colored, print_error, print_section, print_success


class SemanticAnalyzer:
    """
    Traverses the AST and performs semantic checks.

    Usage:
        sa = SemanticAnalyzer()
        sa.analyze(ast_root)
        sa.symbol_table.print_table()
    """

    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors: list[str] = []

    # -----------------------------------------------------------------------
    # Entry point
    # -----------------------------------------------------------------------

    def analyze(self, node: ASTNode) -> bool:
        """
        Run semantic analysis on the given AST.

        Returns True if no semantic errors were found.
        """
        print_section("PHASE 3: SEMANTIC ANALYSIS")

        if node is None:
            print_colored("  No AST to analyze.", Colors.YELLOW)
            return False

        self._visit(node)

        if self.errors:
            print_colored(
                f"\n  Semantic errors found: {len(self.errors)}",
                Colors.RED, bold=True
            )
            for err in self.errors:
                print_colored(f"    • {err}", Colors.RED)
        else:
            print_success("Semantic analysis passed — no errors.")

        return len(self.errors) == 0

    # -----------------------------------------------------------------------
    # Visitor dispatcher
    # -----------------------------------------------------------------------

    def _visit(self, node: ASTNode):
        """Dispatch to the appropriate visitor method."""
        if node is None:
            return None

        method_name = f"_visit_{node.node_type}"
        visitor = getattr(self, method_name, self._visit_generic)
        return visitor(node)

    def _visit_generic(self, node: ASTNode):
        """Default: just recurse into children."""
        for child in node.children:
            self._visit(child)

    # -----------------------------------------------------------------------
    # Visitor methods
    # -----------------------------------------------------------------------

    def _visit_Program(self, node: ASTNode):
        for child in node.children:
            self._visit(child)

    def _visit_Block(self, node: ASTNode):
        """Enter a new scope for each block."""
        self.symbol_table.enter_scope()
        for child in node.children:
            self._visit(child)
        self.symbol_table.exit_scope()

    # --- Declarations -------------------------------------------------------

    def _visit_VarDecl(self, node: ASTNode):
        var_type, name = node.value
        line = node.line

        sym = self.symbol_table.declare(
            name=name,
            sym_type=var_type,
            line=line,
        )

        # If there's an initializer, type-check it
        if node.children:
            init_expr  = node.children[0]
            init_type  = self._visit(init_expr)

            if sym and init_type and init_type != var_type:
                # Allow implicit int→float widening
                if not (var_type == 'float' and init_type == 'int'):
                    msg = (f"Type mismatch: cannot assign '{init_type}' "
                           f"to '{var_type}' variable '{name}'")
                    self._report_error(msg, line)

    def _visit_ArrDecl(self, node: ASTNode):
        var_type, name, size = node.value
        self.symbol_table.declare(
            name=name,
            sym_type=var_type,
            is_array=True,
            array_size=size,
            line=node.line,
        )

    # --- Assignment ---------------------------------------------------------

    def _visit_Assign(self, node: ASTNode):
        target, expr = node.children
        line = node.line

        # Resolve target (left-hand side)
        target_sym = None
        if target.node_type == 'ID':
            target_sym = self.symbol_table.lookup_or_error(target.value, line)

        expr_type = self._visit(expr)

        if target_sym and expr_type:
            if target_sym.sym_type != expr_type:
                # Allow int→float widening
                if not (target_sym.sym_type == 'float' and expr_type == 'int'):
                    msg = (f"Type mismatch in assignment to '{target_sym.name}': "
                           f"expected '{target_sym.sym_type}', got '{expr_type}'")
                    self._report_error(msg, line)

        return expr_type

    def _visit_ArrAssign(self, node: ASTNode):
        name = node.value
        index_expr, val_expr = node.children
        line = node.line

        sym = self.symbol_table.lookup_or_error(name, line)
        if sym and not sym.is_array:
            self._report_error(f"'{name}' is not an array", line)

        self._visit(index_expr)
        self._visit(val_expr)

    # --- Control flow -------------------------------------------------------

    def _visit_If(self, node: ASTNode):
        """Analyze condition + branches."""
        self._visit(node.children[0])   # condition
        self._visit(node.children[1])   # then branch
        if len(node.children) > 2:
            self._visit(node.children[2])  # else branch

    def _visit_While(self, node: ASTNode):
        self._visit(node.children[0])   # condition
        self._visit(node.children[1])   # body

    def _visit_For(self, node: ASTNode):
        init, cond, update, body = node.children
        self._visit(init)
        self._visit(cond)
        self._visit(update)
        self._visit(body)

    # --- Print --------------------------------------------------------------

    def _visit_Print(self, node: ASTNode):
        self._visit(node.children[0])

    # --- Expressions (return type string) -----------------------------------

    def _visit_BinOp(self, node: ASTNode) -> str:
        left_type  = self._visit(node.children[0])
        right_type = self._visit(node.children[1])

        op = node.value
        rel_ops = {'<', '>', '<=', '>=', '==', '!='}

        if left_type and right_type:
            if left_type != right_type:
                # Allow int op float → float
                if set([left_type, right_type]) == {'int', 'float'}:
                    if op in rel_ops:
                        return 'int'   # Relational result is 0/1 (int)
                    return 'float'
                else:
                    msg = (f"Type mismatch in '{op}' operation: "
                           f"'{left_type}' vs '{right_type}'")
                    self._report_error(msg, node.line)
                    return left_type

            if op in rel_ops:
                return 'int'     # Relational ops produce int (0 or 1)
            return left_type

        return left_type or right_type or 'int'

    def _visit_UnaryOp(self, node: ASTNode) -> str:
        return self._visit(node.children[0]) or 'int'

    def _visit_ID(self, node: ASTNode) -> str | None:
        sym = self.symbol_table.lookup_or_error(node.value, node.line)
        if sym:
            return sym.sym_type
        return None

    def _visit_ArrAccess(self, node: ASTNode) -> str | None:
        name = node.value
        sym  = self.symbol_table.lookup_or_error(name, node.line)
        if sym:
            if not sym.is_array:
                self._report_error(f"'{name}' is not an array", node.line)
            return sym.sym_type
        return None

    def _visit_IConst(self, node: ASTNode) -> str:
        return 'int'

    def _visit_FConst(self, node: ASTNode) -> str:
        return 'float'

    # -----------------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------------

    def _report_error(self, msg: str, line: int = None):
        full_msg = msg + (f" (line {line})" if line else "")
        self.errors.append(full_msg)
        print_error(msg, line)
