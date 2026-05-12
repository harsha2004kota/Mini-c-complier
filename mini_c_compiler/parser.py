# =============================================================================
# parser.py - Syntax Analyzer for Mini-C Compiler
# =============================================================================
# Uses PLY Yacc to parse token streams into an Abstract Syntax Tree (AST).
# Defines the complete grammar for Mini-C with proper operator precedence.
# =============================================================================

import ply.yacc as yacc
from lexer import tokens          # Import token list defined in lexer.py
from ast_generator import *       # Import all AST node factories
from utils import Colors, print_colored, print_error, print_success, print_section

# Keep track of syntax errors found during parsing
syntax_errors: list[str] = []


# ===========================================================================
# OPERATOR PRECEDENCE (lowest → highest)
# ===========================================================================
# PLY uses this table to resolve shift/reduce conflicts.
# Items lower in the list have HIGHER precedence.

precedence = (
    ('left',  'OR'),
    ('left',  'AND'),
    ('left',  'EQ',    'NEQ'),
    ('left',  'LT',    'GT',    'LE',    'GE'),
    ('left',  'PLUS',  'MINUS'),
    ('left',  'TIMES', 'DIVIDE', 'MOD'),
    ('right', 'UMINUS', 'NOT'),   # Unary minus & logical NOT
)


# ===========================================================================
# GRAMMAR RULES
# ===========================================================================
# Each function documents the grammar rule(s) it handles.
# p[0] is the result; p[1], p[2], ... are RHS symbols.

# ---------------------------------------------------------------------------
# Top-level program
# ---------------------------------------------------------------------------

def p_program(p):
    """program : statement_list"""
    p[0] = make_program(p[1])


def p_statement_list_multiple(p):
    """statement_list : statement_list statement"""
    p[0] = p[1] + [p[2]]


def p_statement_list_single(p):
    """statement_list : statement"""
    p[0] = [p[1]]


def p_statement_list_empty(p):
    """statement_list : empty"""
    p[0] = []


# ---------------------------------------------------------------------------
# Statements
# ---------------------------------------------------------------------------

def p_statement(p):
    """statement : declaration SEMI
                 | assignment  SEMI
                 | if_stmt
                 | while_stmt
                 | for_stmt
                 | print_stmt  SEMI
                 | block"""
    p[0] = p[1]


def p_empty(p):
    """empty :"""
    p[0] = None


# ---------------------------------------------------------------------------
# Variable & Array Declarations
# ---------------------------------------------------------------------------

def p_declaration_var(p):
    """declaration : type ID"""
    p[0] = make_var_decl(p[1], p[2], line=p.lineno(2))


def p_declaration_var_init(p):
    """declaration : type ID ASSIGN expression"""
    p[0] = make_var_decl(p[1], p[2], init_val=p[4], line=p.lineno(2))


def p_declaration_arr(p):
    """declaration : type ID LBRACKET ICONST RBRACKET"""
    p[0] = make_arr_decl(p[1], p[2], size=p[4], line=p.lineno(2))


def p_type(p):
    """type : INT
            | FLOAT"""
    p[0] = p[1]


# ---------------------------------------------------------------------------
# Assignment Statements
# ---------------------------------------------------------------------------

def p_assignment_var(p):
    """assignment : ID ASSIGN expression"""
    p[0] = make_assign(make_id(p[1], line=p.lineno(1)), p[3], line=p.lineno(1))


def p_assignment_arr(p):
    """assignment : ID LBRACKET expression RBRACKET ASSIGN expression"""
    p[0] = make_arr_assign(p[1], p[3], p[6], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Block (compound statement)
# ---------------------------------------------------------------------------

def p_block(p):
    """block : LBRACE statement_list RBRACE"""
    p[0] = make_block(p[2], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Control Flow: if / if-else
# ---------------------------------------------------------------------------

def p_if_stmt(p):
    """if_stmt : IF LPAREN expression RPAREN block"""
    p[0] = make_if(p[3], p[5], line=p.lineno(1))


def p_if_else_stmt(p):
    """if_stmt : IF LPAREN expression RPAREN block ELSE block"""
    p[0] = make_if(p[3], p[5], else_body=p[7], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Control Flow: while loop
# ---------------------------------------------------------------------------

def p_while_stmt(p):
    """while_stmt : WHILE LPAREN expression RPAREN block"""
    p[0] = make_while(p[3], p[5], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Control Flow: for loop
# ---------------------------------------------------------------------------

def p_for_stmt(p):
    """for_stmt : FOR LPAREN assignment SEMI expression SEMI assignment RPAREN block"""
    p[0] = make_for(p[3], p[5], p[7], p[9], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Print Statement
# ---------------------------------------------------------------------------

def p_print_stmt(p):
    """print_stmt : PRINT LPAREN expression RPAREN"""
    p[0] = make_print(p[3], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Expressions — arithmetic, relational, logical
# ---------------------------------------------------------------------------

def p_expr_binop(p):
    """expression : expression PLUS   expression
                  | expression MINUS  expression
                  | expression TIMES  expression
                  | expression DIVIDE expression
                  | expression MOD    expression
                  | expression LT     expression
                  | expression GT     expression
                  | expression LE     expression
                  | expression GE     expression
                  | expression EQ     expression
                  | expression NEQ    expression
                  | expression AND    expression
                  | expression OR     expression"""
    p[0] = make_binop(p[2], p[1], p[3], line=p.lineno(2))


def p_expr_uminus(p):
    """expression : MINUS expression %prec UMINUS"""
    p[0] = make_unaryop('-', p[2], line=p.lineno(1))


def p_expr_not(p):
    """expression : NOT expression"""
    p[0] = make_unaryop('!', p[2], line=p.lineno(1))


def p_expr_paren(p):
    """expression : LPAREN expression RPAREN"""
    p[0] = p[2]


def p_expr_id(p):
    """expression : ID"""
    p[0] = make_id(p[1], line=p.lineno(1))


def p_expr_arr_access(p):
    """expression : ID LBRACKET expression RBRACKET"""
    p[0] = make_arr_access(p[1], p[3], line=p.lineno(1))


def p_expr_iconst(p):
    """expression : ICONST"""
    p[0] = make_iconst(p[1], line=p.lineno(1))


def p_expr_fconst(p):
    """expression : FCONST"""
    p[0] = make_fconst(p[1], line=p.lineno(1))


# ---------------------------------------------------------------------------
# Error recovery
# ---------------------------------------------------------------------------

def p_error(p):
    """Called by PLY when a syntax error is encountered."""
    if p:
        msg = f"Syntax error at '{p.value}' (line {p.lineno})"
        syntax_errors.append(msg)
        print_error(msg)
        # Try to recover by discarding one token
        parser_obj.errok()
    else:
        msg = "Syntax error at end of input"
        syntax_errors.append(msg)
        print_error(msg)


# ---------------------------------------------------------------------------
# Build the parser
# ---------------------------------------------------------------------------
parser_obj = yacc.yacc(debug=False, write_tables=False)


# ---------------------------------------------------------------------------
# Public helper
# ---------------------------------------------------------------------------

def parse(source_code: str) -> ASTNode | None:
    """
    Parse Mini-C source code and return the root AST node.

    Args:
        source_code: Raw Mini-C source string

    Returns:
        Root ASTNode ('Program') or None on catastrophic failure
    """
    global syntax_errors
    syntax_errors = []    # Reset for each run

    print_section("PHASE 2: SYNTAX ANALYSIS — PARSING")

    # Reset lexer line counter before each parse
    from lexer import lexer as _lex
    _lex.lineno = 1

    ast = parser_obj.parse(source_code, lexer=_lex)

    if syntax_errors:
        print_colored(f"\n  Syntax errors found: {len(syntax_errors)}", Colors.RED, bold=True)
    else:
        print_success("Parsing completed successfully — no syntax errors.")

    return ast
