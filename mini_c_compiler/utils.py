# =============================================================================
# utils.py - Utility Helpers for Mini-C Compiler
# =============================================================================
# Contains colored terminal output helpers and miscellaneous utilities.
# =============================================================================

import sys


class Colors:
    """ANSI escape codes for terminal coloring."""
    RESET   = '\033[0m'
    BOLD    = '\033[1m'
    RED     = '\033[91m'
    GREEN   = '\033[92m'
    YELLOW  = '\033[93m'
    BLUE    = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN    = '\033[96m'
    WHITE   = '\033[97m'
    ORANGE  = '\033[38;5;208m'

    # Check if the terminal supports colors
    ENABLED = sys.stdout.isatty() or True   # Force-enable for project output


def print_colored(text: str, color: str = Colors.WHITE, bold: bool = False, ret: bool = False) -> str:
    """
    Print (or return) colored text using ANSI codes.

    Args:
        text  : The string to colorize
        color : One of the Colors class attributes
        bold  : If True, apply bold formatting
        ret   : If True, return the colored string instead of printing
    """
    if Colors.ENABLED:
        prefix = Colors.BOLD if bold else ''
        colored = f"{prefix}{color}{text}{Colors.RESET}"
    else:
        colored = text

    if ret:
        return colored
    print(colored)
    return colored


def print_section(title: str, char: str = '=', width: int = 55):
    """Print a section header banner."""
    print_colored("\n" + char * width, Colors.CYAN)
    print_colored(f"  {title}", Colors.CYAN, bold=True)
    print_colored(char * width, Colors.CYAN)


def print_error(msg: str, line: int = None):
    """Print a formatted error message in red."""
    loc = f" (line {line})" if line else ""
    print_colored(f"  ✗ ERROR{loc}: {msg}", Colors.RED, bold=True)


def print_warning(msg: str, line: int = None):
    """Print a formatted warning in yellow."""
    loc = f" (line {line})" if line else ""
    print_colored(f"  ⚠ WARNING{loc}: {msg}", Colors.YELLOW)


def print_success(msg: str):
    """Print a success message in green."""
    print_colored(f"  ✓ {msg}", Colors.GREEN, bold=True)


def print_info(msg: str):
    """Print an info message in blue."""
    print_colored(f"  ℹ {msg}", Colors.BLUE)
