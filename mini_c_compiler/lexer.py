# =============================================================================
# lexer.py - Lexical Analyzer for Mini-C Compiler
# =============================================================================
# Uses PLY (Python Lex-Yacc) to tokenize Mini-C source code.
# Identifies keywords, identifiers, literals, operators, and delimiters.
# =============================================================================

import ply.lex as lex
from utils import Colors, print_colored

# ---------------------------------------------------------------------------
# Reserved keywords in Mini-C
# ---------------------------------------------------------------------------
reserved = {
    'int':    'INT',
    'float':  'FLOAT',
    'if':     'IF',
    'else':   'ELSE',
    'while':  'WHILE',
    'for':    'FOR',
    'print':  'PRINT',
    'return': 'RETURN',
    'void':   'VOID',
}

# ---------------------------------------------------------------------------
# Complete token list
# ---------------------------------------------------------------------------
tokens = [
    # Identifiers & Literals
    'ID', 'ICONST', 'FCONST',

    # Arithmetic Operators
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MOD',

    # Relational Operators
    'LT', 'GT', 'LE', 'GE', 'EQ', 'NEQ',

    # Assignment
    'ASSIGN',

    # Logical
    'AND', 'OR', 'NOT',

    # Delimiters
    'SEMI', 'COMMA',

    # Parentheses / Braces / Brackets
    'LPAREN', 'RPAREN',
    'LBRACE', 'RBRACE',
    'LBRACKET', 'RBRACKET',
] + list(reserved.values())


# ---------------------------------------------------------------------------
# Simple token rules (single-character or fixed patterns)
# ---------------------------------------------------------------------------
t_PLUS     = r'\+'
t_MINUS    = r'-'
t_TIMES    = r'\*'
t_DIVIDE   = r'/'
t_MOD      = r'%'

t_LE       = r'<='
t_GE       = r'>='
t_EQ       = r'=='
t_NEQ      = r'!='
t_LT       = r'<'
t_GT       = r'>'

t_ASSIGN   = r'='

t_AND      = r'&&'
t_OR       = r'\|\|'
t_NOT      = r'!'

t_SEMI     = r';'
t_COMMA    = r','
t_LPAREN   = r'\('
t_RPAREN   = r'\)'
t_LBRACE   = r'\{'
t_RBRACE   = r'\}'
t_LBRACKET = r'\['
t_RBRACKET = r'\]'

# Ignore whitespace and tabs
t_ignore = ' \t'


# ---------------------------------------------------------------------------
# Multi-character / complex token rules (functions give higher priority)
# ---------------------------------------------------------------------------

def t_FCONST(t):
    r'\d+\.\d+'
    """Match floating-point literals like 3.14"""
    t.value = float(t.value)
    return t


def t_ICONST(t):
    r'\d+'
    """Match integer literals"""
    t.value = int(t.value)
    return t


def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    """Match identifiers; check if they are reserved keywords"""
    t.type = reserved.get(t.value, 'ID')
    return t


def t_COMMENT(t):
    r'//.*'
    """Ignore single-line C++ style comments"""
    pass  # No return value → token is discarded


def t_MULTILINE_COMMENT(t):
    r'/\*(.|\n)*?\*/'
    """Ignore multi-line /* ... */ comments; track newlines inside"""
    t.lexer.lineno += t.value.count('\n')


def t_newline(t):
    r'\n+'
    """Track line numbers by counting newline characters"""
    t.lexer.lineno += len(t.value)


def t_error(t):
    """Handle illegal characters gracefully — report and skip"""
    print_colored(
        f"  [Lexical Error] Line {t.lineno}: Illegal character '{t.value[0]}'",
        Colors.RED
    )
    t.lexer.skip(1)


# ---------------------------------------------------------------------------
# Build the lexer
# ---------------------------------------------------------------------------
lexer = lex.lex()


# ---------------------------------------------------------------------------
# Public helper: tokenize source and return token list + print them
# ---------------------------------------------------------------------------
def tokenize(source_code: str, verbose: bool = True) -> list:
    """
    Tokenize the given Mini-C source code.

    Args:
        source_code: Raw source string from .mc file
        verbose:     If True, print each token to stdout

    Returns:
        List of LexToken objects
    """
    lexer.input(source_code)
    token_list = []

    if verbose:
        print_colored("\n" + "=" * 55, Colors.CYAN)
        print_colored("  PHASE 1: LEXICAL ANALYSIS — TOKENS", Colors.CYAN)
        print_colored("=" * 55, Colors.CYAN)

    for tok in lexer:
        token_list.append(tok)
        if verbose:
            # Format: TYPE  'value'  line N
            type_str  = print_colored(f"{tok.type:<14}", Colors.YELLOW, ret=True)
            value_str = print_colored(f"'{tok.value}'", Colors.GREEN, ret=True)
            line_str  = print_colored(f"line {tok.lineno}", Colors.MAGENTA, ret=True)
            print(f"  {type_str}  {value_str:<22}  {line_str}")

    if verbose:
        print_colored(f"\n  Total tokens: {len(token_list)}", Colors.CYAN)

    return token_list
