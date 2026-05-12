#!/usr/bin/env python3
# =============================================================================
# main.py - Mini-C Compiler Entry Point
# =============================================================================
# Orchestrates all compiler phases:
#   1. Lexical Analysis  (lexer.py)
#   2. Syntax Analysis   (parser.py)
#   3. Semantic Analysis (semantic.py)
#   4. IR Generation     (ir.py)
#
# Usage:
#   python main.py                    # Uses test_program.mc by default
#   python main.py myfile.mc          # Specify a custom input file
#   python main.py --no-ast           # Skip AST visualization
# =============================================================================

import sys
import os

from utils        import Colors, print_colored, print_section, print_success, print_error
from lexer        import tokenize
from parser       import parse
from semantic     import SemanticAnalyzer
from ir           import TACGenerator
from ast_generator import print_ast


# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------

BANNER = r"""
  ╔══════════════════════════════════════════════════════╗
  ║          Mini-C Compiler  —  Python + PLY            ║
  ║    Lexical · Syntax · Semantic · IR Generation       ║
  ╚══════════════════════════════════════════════════════╝
"""


def print_banner():
    print_colored(BANNER, Colors.CYAN, bold=True)


# ---------------------------------------------------------------------------
# Argument parsing (minimal — no external dep)
# ---------------------------------------------------------------------------

def parse_args():
    args      = sys.argv[1:]
    show_ast  = '--no-ast'  not in args
    show_viz  = '--viz'      in args    # Opt-in Graphviz rendering
    args      = [a for a in args if not a.startswith('--')]
    src_file  = args[0] if args else 'test_program.mc'
    return src_file, show_ast, show_viz


# ---------------------------------------------------------------------------
# Main compiler pipeline
# ---------------------------------------------------------------------------

def compile_file(source_path: str, show_ast: bool = True, show_viz: bool = False):
    """Run the full compiler pipeline on the given Mini-C source file."""

    # 1. Read source file
    if not os.path.exists(source_path):
        print_error(f"Source file '{source_path}' not found.")
        sys.exit(1)

    with open(source_path, 'r') as f:
        source_code = f.read()

    print_colored(f"\n  Source file : {source_path}", Colors.WHITE)
    print_colored(f"  Source lines: {source_code.count(chr(10)) + 1}", Colors.WHITE)

    # -----------------------------------------------------------------------
    # Phase 1: Lexical Analysis
    # -----------------------------------------------------------------------
    tokens = tokenize(source_code, verbose=True)

    # -----------------------------------------------------------------------
    # Phase 2: Syntax Analysis (parsing → AST)
    # -----------------------------------------------------------------------
    ast = parse(source_code)

    if ast is None:
        print_error("Parsing failed — cannot continue.")
        sys.exit(1)

    # -----------------------------------------------------------------------
    # Phase 3: AST Display
    # -----------------------------------------------------------------------
    if show_ast:
        print_section("AST — ABSTRACT SYNTAX TREE")
        print_ast(ast)

    # -----------------------------------------------------------------------
    # Phase 4: Graphviz Visualization (optional)
    # -----------------------------------------------------------------------
    if show_viz:
        print_section("GRAPHVIZ AST VISUALIZATION")
        try:
            from visualizer import ASTVisualizer
            viz = ASTVisualizer()
            viz.render(ast, output_path='ast_output', fmt='png')
        except Exception as e:
            print_error(f"Visualization error: {e}")

    # -----------------------------------------------------------------------
    # Phase 5: Semantic Analysis
    # -----------------------------------------------------------------------
    analyzer = SemanticAnalyzer()
    sem_ok   = analyzer.analyze(ast)
    analyzer.symbol_table.print_table()

    if analyzer.errors:
        print_colored(
            f"\n  ⚠  {len(analyzer.errors)} semantic error(s) found. "
            "IR generation may be incomplete.",
            Colors.YELLOW, bold=True
        )

    # -----------------------------------------------------------------------
    # Phase 6: Intermediate Code Generation (TAC)
    # -----------------------------------------------------------------------
    gen = TACGenerator()
    gen.generate(ast)
    gen.print_tac()
    gen.save('output.tac')

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print_section("COMPILATION SUMMARY")

    tok_count = len(tokens)
    sem_errs  = len(analyzer.errors)
    tac_count = len(gen.instructions)

    print_colored(f"  Tokens generated : {tok_count}", Colors.WHITE)
    print_colored(f"  AST nodes        : (see tree above)", Colors.WHITE)
    print_colored(f"  Semantic errors  : {sem_errs}", Colors.RED if sem_errs else Colors.GREEN)
    print_colored(f"  TAC instructions : {tac_count}", Colors.WHITE)
    print_colored(f"  TAC output file  : output.tac", Colors.WHITE)

    if sem_errs == 0:
        print_success("Compilation completed successfully!")
    else:
        print_colored(
            f"\n  Compilation completed with {sem_errs} semantic error(s).",
            Colors.YELLOW, bold=True
        )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    print_banner()
    src_file, show_ast, show_viz = parse_args()
    compile_file(src_file, show_ast=show_ast, show_viz=show_viz)
