# Mini-C Compiler

A complete front-end compiler for the **Mini-C** language, built with **Python 3** and **PLY (Python Lex-Yacc)** as a college Compiler Design project.

---

## Overview

Mini-C is a subset of the C programming language. This compiler implements all four front-end phases:

| Phase | Module | Description |
|-------|--------|-------------|
| 1 | `lexer.py` | Lexical Analysis — Tokenization |
| 2 | `parser.py` | Syntax Analysis — AST Generation |
| 3 | `semantic.py` + `symbol_table.py` | Semantic Analysis — Type Checking |
| 4 | `ir.py` | Intermediate Code Generation — Three Address Code |

---

## Features

- ✅ Variable declarations (`int`, `float`)
- ✅ Array declarations (`int arr[10]`)
- ✅ Arithmetic operators (`+`, `-`, `*`, `/`, `%`)
- ✅ Relational operators (`<`, `>`, `<=`, `>=`, `==`, `!=`)
- ✅ Logical operators (`&&`, `||`, `!`)
- ✅ Assignment statements
- ✅ `if` / `if-else` statements
- ✅ `while` loops
- ✅ `for` loops
- ✅ `print()` built-in function
- ✅ Nested expressions with correct operator precedence
- ✅ Single-line and multi-line comment support
- ✅ **Constant Folding Optimization** (`2 + 3` → `5`)
- ✅ **Symbol Table** with scope tracking
- ✅ **Semantic error detection** (undeclared vars, type mismatches, duplicate declarations)
- ✅ **Colored terminal output**
- ✅ **TAC file output** (`output.tac`)
- ✅ **Graphviz AST diagram** (optional)

---

## Project Structure

```
mini_c_compiler/
├── main.py           ← Entry point — orchestrates all phases
├── lexer.py          ← Phase 1: Lexical Analyzer (PLY Lex)
├── parser.py         ← Phase 2: Syntax Analyzer / Parser (PLY Yacc)
├── ast_generator.py  ← AST node definitions and pretty-printer
├── semantic.py       ← Phase 3: Semantic Analyzer
├── symbol_table.py   ← Symbol Table with scope support
├── ir.py             ← Phase 4: Three Address Code Generator
├── visualizer.py     ← Graphviz AST Diagram Generator
├── utils.py          ← Colored output & helper utilities
├── test_program.mc   ← Sample Mini-C input program
├── requirements.txt  ← Python dependencies
└── README.md         ← This file
```

---

## Technologies Used

- **Python 3.10+**
- **PLY 3.11** — Python Lex-Yacc (lexer + parser)
- **graphviz** — Optional AST visualization
- Standard library only (no other dependencies)

---

## Installation

```bash
# Clone or download the project
cd mini_c_compiler

# Install dependencies
pip install ply graphviz

# (Optional) Install Graphviz binaries for diagram rendering
# Ubuntu/Debian:
sudo apt install graphviz
# macOS:
brew install graphviz
# Windows: https://graphviz.org/download/
```

---

## How to Run

### Basic Run (default input: `test_program.mc`)
```bash
python main.py
```

### Custom Input File
```bash
python main.py myprogram.mc
```

### Skip AST Display
```bash
python main.py --no-ast
```

### Enable Graphviz Diagram
```bash
python main.py --viz
```

---

## Sample Input (`test_program.mc`)

```c
int x;
float y;
int list[5];

int a = 10;
float b = 20.5;

x = 10;
y = 20.5;

// Constant folding: 2 + 3 → optimised to 5
int cf;
cf = 2 + 3;

if (x < 20) {
    x = x + 1;
}

while (x < 25) {
    x = x + 1;
}

for (x = 0; x < 5; x = x + 1) {
    print(x);
}

print(x);
```

---

## Sample Output

```
===== PHASE 1: LEXICAL ANALYSIS — TOKENS =====
INT            'int'            line 1
ID             'x'              line 1
SEMI           ';'              line 1
...
Total tokens: 181

===== PHASE 2: SYNTAX ANALYSIS — PARSING =====
✓ Parsing completed successfully — no syntax errors.

===== AST — ABSTRACT SYNTAX TREE =====
Program
├── VarDecl  [('int', 'x')]
├── VarDecl  [('float', 'y')]
├── ...

===== PHASE 3: SEMANTIC ANALYSIS =====
✓ Semantic analysis passed — no errors.

===== SYMBOL TABLE =====
Name             Type       Scope      Array    Size   Value
x                int        global     no       -      -
y                float      global     no       -      -
list             int        global     yes      5      -
...

===== PHASE 4: TAC =====
    a = 10
    b = 20.5
    cf = 5          ← constant folding!
    result = 30     ← constant folding!
L1:
    iffalse t1 goto L2
    x = t2
    goto L3
L2:
...
```

---

## Compiler Phases Explained

### Phase 1 — Lexical Analysis
The **lexer** (`lexer.py`) reads the source character-by-character and groups them into **tokens**. It uses PLY's `lex` module with regex-based rules for each token type (keywords, identifiers, literals, operators). Comments and whitespace are discarded. Line numbers are tracked for error reporting.

### Phase 2 — Syntax Analysis
The **parser** (`parser.py`) uses PLY's `yacc` module with a **context-free grammar** to parse the token stream into an **Abstract Syntax Tree (AST)**. Operator precedence is defined explicitly. Syntax errors trigger error recovery so parsing can continue.

### Phase 3 — Semantic Analysis
The **semantic analyzer** (`semantic.py`) walks the AST and uses the **symbol table** to:
- Register every declared variable/array
- Check for undeclared variable usage
- Detect duplicate declarations
- Validate type compatibility in assignments and expressions
- Track variable scope (global vs local blocks)

### Phase 4 — Intermediate Code Generation
The **IR generator** (`ir.py`) performs a second AST walk and emits **Three Address Code (TAC)**:
- Arithmetic → `t1 = a + b`
- Conditionals → `iffalse t1 goto L2`
- Loops → labels + goto
- Constant folding → `2 + 3` emits `5` directly (no instruction)

---

## Constant Folding

When both operands of an expression are known constants at compile time, the result is computed immediately:

```c
cf = 2 + 3;     // TAC: cf = 5  (no t1 = 2 + 3 instruction!)
result = 10 * 2; // TAC: result = 20
```

---

## Error Detection Examples

```c
// Undeclared variable
x = y + z;   // ERROR: Undeclared variable 'z'

// Duplicate declaration
int x;
int x;       // ERROR: Duplicate declaration of 'x'

// Type mismatch (strict)
int n;
float f = 3.14;
n = f;       // ERROR: Type mismatch: cannot assign 'float' to 'int' 'n'
```

---

## Future Enhancements

- [ ] Function definitions and calls
- [ ] Multi-dimensional arrays
- [ ] String data type
- [ ] Backend: Assembly code generation (x86 / MIPS)
- [ ] Register allocation
- [ ] Optimizations: Dead code elimination, common subexpression elimination
- [ ] REPL mode for interactive compilation

---

## Author

Mini-C Compiler — Compiler Design Project  
Built with Python 3 + PLY
