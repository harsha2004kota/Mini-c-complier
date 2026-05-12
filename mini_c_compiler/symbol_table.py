# =============================================================================
# symbol_table.py - Symbol Table for Mini-C Compiler
# =============================================================================
# Maintains a scoped symbol table for semantic analysis.
# Supports global and local (block) scopes using a stack of dictionaries.
# =============================================================================

from utils import Colors, print_colored, print_error


class Symbol:
    """Represents a single entry in the symbol table."""

    def __init__(self, name: str, sym_type: str, scope: str,
                 is_array: bool = False, array_size: int = None,
                 value=None, line: int = None):
        self.name       = name
        self.sym_type   = sym_type     # 'int' or 'float'
        self.scope      = scope        # 'global' / 'local'
        self.is_array   = is_array
        self.array_size = array_size   # None for scalars
        self.value      = value        # Optional initial value
        self.line       = line

    def __repr__(self):
        arr = f"[{self.array_size}]" if self.is_array else ""
        return (f"Symbol({self.name}{arr}: {self.sym_type}, "
                f"scope={self.scope}, val={self.value})")


class SymbolTable:
    """
    Scoped symbol table implemented as a stack of dictionaries.

    Usage:
        st = SymbolTable()
        st.enter_scope()          # Push new local scope
        st.declare('x', 'int', 'local', line=5)
        sym = st.lookup('x')
        st.exit_scope()           # Pop local scope
    """

    def __init__(self):
        # Stack of dicts; index 0 = global scope
        self._scopes: list[dict] = [{}]
        self.errors: list[str]   = []

    # -----------------------------------------------------------------------
    # Scope management
    # -----------------------------------------------------------------------

    def enter_scope(self):
        """Push a new (empty) local scope onto the stack."""
        self._scopes.append({})

    def exit_scope(self):
        """Pop the innermost local scope (discard its symbols)."""
        if len(self._scopes) > 1:
            self._scopes.pop()

    @property
    def current_scope_name(self) -> str:
        return 'global' if len(self._scopes) == 1 else 'local'

    # -----------------------------------------------------------------------
    # Symbol operations
    # -----------------------------------------------------------------------

    def declare(self, name: str, sym_type: str,
                is_array: bool = False, array_size: int = None,
                value=None, line: int = None) -> Symbol | None:
        """
        Add a symbol to the current (innermost) scope.
        Reports an error if already declared in the same scope.

        Returns the new Symbol, or None on duplicate.
        """
        scope_dict = self._scopes[-1]

        if name in scope_dict:
            msg = f"Duplicate declaration of '{name}'"
            if line:
                msg += f" at line {line}"
            self.errors.append(msg)
            print_error(msg, line)
            return None

        sym = Symbol(
            name=name,
            sym_type=sym_type,
            scope=self.current_scope_name,
            is_array=is_array,
            array_size=array_size,
            value=value,
            line=line,
        )
        scope_dict[name] = sym
        return sym

    def lookup(self, name: str) -> Symbol | None:
        """
        Search scopes from innermost outward (lexical scoping).
        Returns the Symbol or None if not found.
        """
        for scope in reversed(self._scopes):
            if name in scope:
                return scope[name]
        return None

    def lookup_or_error(self, name: str, line: int = None) -> Symbol | None:
        """Lookup and emit an error if the symbol is undeclared."""
        sym = self.lookup(name)
        if sym is None:
            msg = f"Undeclared variable '{name}'"
            self.errors.append(msg)
            print_error(msg, line)
        return sym

    def set_value(self, name: str, value):
        """Update the stored value of an existing symbol."""
        sym = self.lookup(name)
        if sym:
            sym.value = value

    # -----------------------------------------------------------------------
    # Display
    # -----------------------------------------------------------------------

    def print_table(self):
        """Print all symbols in a formatted table."""
        from utils import print_section
        print_section("PHASE 3: SEMANTIC ANALYSIS — SYMBOL TABLE")

        # Collect all symbols across all scopes
        all_symbols: list[Symbol] = []
        for scope in self._scopes:
            all_symbols.extend(scope.values())

        if not all_symbols:
            print_colored("  (no symbols declared)", Colors.YELLOW)
            return

        # Header
        header = (f"  {'Name':<16} {'Type':<10} {'Scope':<10} "
                  f"{'Array':<8} {'Size':<6} {'Value':<10}")
        print_colored(header, Colors.CYAN, bold=True)
        print_colored("  " + "-" * 62, Colors.CYAN)

        for sym in all_symbols:
            arr   = "yes" if sym.is_array else "no"
            size  = str(sym.array_size) if sym.array_size else "-"
            val   = str(sym.value) if sym.value is not None else "-"

            name_c  = print_colored(f"{sym.name:<16}", Colors.WHITE,   ret=True)
            type_c  = print_colored(f"{sym.sym_type:<10}", Colors.BLUE, ret=True)
            scope_c = print_colored(f"{sym.scope:<10}", Colors.YELLOW,  ret=True)
            arr_c   = print_colored(f"{arr:<8}", Colors.GREEN,          ret=True)
            size_c  = print_colored(f"{size:<6}", Colors.GREEN,         ret=True)
            val_c   = print_colored(f"{val:<10}", Colors.MAGENTA,       ret=True)

            print(f"  {name_c} {type_c} {scope_c} {arr_c} {size_c} {val_c}")

    def has_errors(self) -> bool:
        return len(self.errors) > 0
