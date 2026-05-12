# =============================================================================
# ir.py - Intermediate Code Generator for Mini-C Compiler
# =============================================================================
# Generates Three Address Code (TAC) from the AST.
# Also performs constant folding optimization.
#
# TAC format examples:
#   t1 = b * c
#   t2 = a + t1
#   x  = t2
#   if x < y goto L1
#   goto L2
#   L1:
# =============================================================================

from ast_generator import ASTNode
from utils import Colors, print_colored, print_section

# ---------------------------------------------------------------------------
# Constant folding helper
# ---------------------------------------------------------------------------

_FOLD_OPS = {
    '+':  lambda a, b: a + b,
    '-':  lambda a, b: a - b,
    '*':  lambda a, b: a * b,
    '/':  lambda a, b: a / b if b != 0 else None,
    '%':  lambda a, b: a % b if b != 0 else None,
    '<':  lambda a, b: int(a < b),
    '>':  lambda a, b: int(a > b),
    '<=': lambda a, b: int(a <= b),
    '>=': lambda a, b: int(a >= b),
    '==': lambda a, b: int(a == b),
    '!=': lambda a, b: int(a != b),
}


def _try_fold(op: str, lv, rv):
    """
    Attempt constant folding: if both operands are numeric literals,
    compute the result at compile time.

    Returns the folded value, or None if folding is not possible.
    """
    if isinstance(lv, (int, float)) and isinstance(rv, (int, float)):
        fn = _FOLD_OPS.get(op)
        if fn:
            try:
                return fn(lv, rv)
            except Exception:
                return None
    return None


# ===========================================================================
# TAC Instruction classes
# ===========================================================================

class TACInstr:
    """Base class for TAC instructions."""
    pass


class TACAssign(TACInstr):
    """target = operand"""
    def __init__(self, target, operand):
        self.target  = target
        self.operand = operand

    def __str__(self):
        return f"{self.target} = {self.operand}"


class TACBinOp(TACInstr):
    """target = left op right"""
    def __init__(self, target, left, op, right):
        self.target = target
        self.left   = left
        self.op     = op
        self.right  = right

    def __str__(self):
        return f"{self.target} = {self.left} {self.op} {self.right}"


class TACUnaryOp(TACInstr):
    """target = op operand"""
    def __init__(self, target, op, operand):
        self.target  = target
        self.op      = op
        self.operand = operand

    def __str__(self):
        return f"{self.target} = {self.op}{self.operand}"


class TACLabel(TACInstr):
    """L1:"""
    def __init__(self, label: str):
        self.label = label

    def __str__(self):
        return f"{self.label}:"


class TACGoto(TACInstr):
    """goto L1"""
    def __init__(self, label: str):
        self.label = label

    def __str__(self):
        return f"goto {self.label}"


class TACIfGoto(TACInstr):
    """if condition goto L1"""
    def __init__(self, condition, label: str):
        self.condition = condition
        self.label     = label

    def __str__(self):
        return f"if {self.condition} goto {self.label}"


class TACIfFalseGoto(TACInstr):
    """iffalse condition goto L1"""
    def __init__(self, condition, label: str):
        self.condition = condition
        self.label     = label

    def __str__(self):
        return f"iffalse {self.condition} goto {self.label}"


class TACPrint(TACInstr):
    """print operand"""
    def __init__(self, operand):
        self.operand = operand

    def __str__(self):
        return f"print {self.operand}"


# ===========================================================================
# TAC Generator
# ===========================================================================

class TACGenerator:
    """
    Walks the AST and emits Three Address Code instructions.

    Usage:
        gen = TACGenerator()
        gen.generate(ast_root)
        gen.print_tac()
        gen.save('output.tac')
    """

    def __init__(self):
        self.instructions: list[TACInstr] = []
        self._temp_count  = 0
        self._label_count = 0
        # Tracks constant values for folding: name → numeric value
        self._const_env: dict = {}

    # -----------------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------------

    def _new_temp(self) -> str:
        """Allocate a new temporary variable name."""
        self._temp_count += 1
        return f"t{self._temp_count}"

    def _new_label(self) -> str:
        """Allocate a new label name."""
        self._label_count += 1
        return f"L{self._label_count}"

    def _emit(self, instr: TACInstr):
        self.instructions.append(instr)

    # -----------------------------------------------------------------------
    # Entry point
    # -----------------------------------------------------------------------

    def generate(self, node: ASTNode):
        """Generate TAC for the entire program."""
        print_section("PHASE 4: INTERMEDIATE CODE GENERATION — TAC")
        self._gen(node)

    # -----------------------------------------------------------------------
    # AST walker
    # -----------------------------------------------------------------------

    def _gen(self, node: ASTNode):
        """Dispatch to per-node-type generator. Returns the 'place' (name/temp)."""
        if node is None:
            return None

        method = getattr(self, f"_gen_{node.node_type}", self._gen_generic)
        return method(node)

    def _gen_generic(self, node: ASTNode):
        for child in node.children:
            self._gen(child)

    # -----------------------------------------------------------------------
    # Program / Block
    # -----------------------------------------------------------------------

    def _gen_Program(self, node: ASTNode):
        for child in node.children:
            self._gen(child)

    def _gen_Block(self, node: ASTNode):
        for child in node.children:
            self._gen(child)

    # -----------------------------------------------------------------------
    # Declarations (no TAC for type-only decls; handle init)
    # -----------------------------------------------------------------------

    def _gen_VarDecl(self, node: ASTNode):
        var_type, name = node.value
        if node.children:
            place = self._gen(node.children[0])
            self._emit(TACAssign(name, place))
            # Track constant if numeric
            if isinstance(place, (int, float)):
                self._const_env[name] = place

    def _gen_ArrDecl(self, node: ASTNode):
        pass   # Array storage is implicit; no TAC needed for declaration

    # -----------------------------------------------------------------------
    # Assignment
    # -----------------------------------------------------------------------

    def _gen_Assign(self, node: ASTNode):
        target, expr = node.children
        place = self._gen(expr)

        target_name = target.value
        self._emit(TACAssign(target_name, place))

        # Update constant tracking
        if isinstance(place, (int, float)):
            self._const_env[target_name] = place
        elif target_name in self._const_env:
            del self._const_env[target_name]   # No longer a known constant

    def _gen_ArrAssign(self, node: ASTNode):
        name = node.value
        index_place = self._gen(node.children[0])
        val_place   = self._gen(node.children[1])
        # Emit:  name[index] = val
        self._emit(TACAssign(f"{name}[{index_place}]", val_place))

    # -----------------------------------------------------------------------
    # Expressions — return the 'place' holding the result
    # -----------------------------------------------------------------------

    def _gen_BinOp(self, node: ASTNode):
        op    = node.value
        left  = self._gen(node.children[0])
        right = self._gen(node.children[1])

        # --- Constant folding ---
        folded = _try_fold(op, left, right)
        if folded is not None:
            return folded    # Propagate the constant; no instruction needed

        temp = self._new_temp()
        self._emit(TACBinOp(temp, left, op, right))
        return temp

    def _gen_UnaryOp(self, node: ASTNode):
        op      = node.value
        operand = self._gen(node.children[0])
        temp    = self._new_temp()
        self._emit(TACUnaryOp(temp, op, operand))
        return temp

    def _gen_ID(self, node: ASTNode):
        name = node.value
        # Return the constant value if known (enables propagation)
        return self._const_env.get(name, name)

    def _gen_ArrAccess(self, node: ASTNode):
        index = self._gen(node.children[0])
        temp  = self._new_temp()
        self._emit(TACAssign(temp, f"{node.value}[{index}]"))
        return temp

    def _gen_IConst(self, node: ASTNode):
        return node.value   # Return the literal integer

    def _gen_FConst(self, node: ASTNode):
        return node.value   # Return the literal float

    # -----------------------------------------------------------------------
    # Control flow
    # -----------------------------------------------------------------------

    def _gen_If(self, node: ASTNode):
        cond_place = self._gen(node.children[0])
        else_label = self._new_label()
        end_label  = self._new_label()

        # if NOT condition goto else_label
        self._emit(TACIfFalseGoto(cond_place, else_label))

        # Then branch
        self._gen(node.children[1])
        self._emit(TACGoto(end_label))

        # Else branch
        self._emit(TACLabel(else_label))
        if len(node.children) > 2:
            self._gen(node.children[2])

        self._emit(TACLabel(end_label))

    def _gen_While(self, node: ASTNode):
        start_label = self._new_label()
        end_label   = self._new_label()

        self._emit(TACLabel(start_label))

        cond_place = self._gen(node.children[0])
        self._emit(TACIfFalseGoto(cond_place, end_label))

        self._gen(node.children[1])           # body
        self._emit(TACGoto(start_label))      # loop back

        self._emit(TACLabel(end_label))

    def _gen_For(self, node: ASTNode):
        init, cond, update, body = node.children

        self._gen(init)                       # Initialization

        start_label = self._new_label()
        end_label   = self._new_label()

        self._emit(TACLabel(start_label))
        cond_place = self._gen(cond)
        self._emit(TACIfFalseGoto(cond_place, end_label))

        self._gen(body)                       # Loop body
        self._gen(update)                     # Update step
        self._emit(TACGoto(start_label))

        self._emit(TACLabel(end_label))

    def _gen_Print(self, node: ASTNode):
        place = self._gen(node.children[0])
        self._emit(TACPrint(place))

    # -----------------------------------------------------------------------
    # Output
    # -----------------------------------------------------------------------

    def print_tac(self):
        """Print all generated TAC instructions to stdout."""
        if not self.instructions:
            print_colored("  (no instructions generated)", Colors.YELLOW)
            return

        for instr in self.instructions:
            s = str(instr)
            if isinstance(instr, TACLabel):
                # Labels are printed with no indent, in cyan
                print_colored(s, Colors.CYAN)
            elif isinstance(instr, (TACGoto, TACIfGoto, TACIfFalseGoto)):
                print_colored(f"    {s}", Colors.MAGENTA)
            elif isinstance(instr, TACPrint):
                print_colored(f"    {s}", Colors.BLUE)
            else:
                # Assignments / binops: color the target differently
                parts = s.split(' = ', 1)
                if len(parts) == 2:
                    lhs = print_colored(parts[0], Colors.YELLOW, ret=True)
                    rhs = print_colored(parts[1], Colors.WHITE,  ret=True)
                    print(f"    {lhs} = {rhs}")
                else:
                    print_colored(f"    {s}", Colors.WHITE)

        print_colored(f"\n  Total instructions: {len(self.instructions)}", Colors.CYAN)

    def save(self, filename: str = 'output.tac'):
        """Save TAC to a plain-text file."""
        with open(filename, 'w') as f:
            f.write("# Mini-C Compiler — Three Address Code Output\n")
            f.write("# " + "=" * 50 + "\n\n")
            for instr in self.instructions:
                s = str(instr)
                if isinstance(instr, TACLabel):
                    f.write(s + "\n")
                else:
                    f.write("    " + s + "\n")
        print_colored(f"\n  TAC saved to '{filename}'", Colors.GREEN)
