# Mini C Compiler

A simple Mini C Compiler developed using Python.  
This project performs lexical analysis, parsing, semantic analysis, and intermediate code generation for a subset of the C programming language.

---

# Features

- Lexical Analysis
- Syntax Parsing
- Semantic Analysis
- Symbol Table Management
- Intermediate Code Generation (Three Address Code)
- Error Detection and Reporting
- AST (Abstract Syntax Tree) Generation
- Visualization Support

---

# Technologies Used

- Python
- VS Code
- PLY (Python Lex-Yacc)

---

# Project Structure

```bash
mini_c_compiler/
│
├── lexer.py               # Lexical Analyzer
├── parser.py              # Syntax Parser
├── semantic.py            # Semantic Analyzer
├── symbol_table.py        # Symbol Table Management
├── ast_generator.py       # AST Generator
├── visualizer.py          # AST Visualization
├── utils.py               # Utility Functions
├── main.py                # Main Driver Program
├── test_program.mc        # Sample Mini C Program
├── output.tac             # Generated Intermediate Code
├── requirements.txt       # Required Libraries
└── README.md              # Project Documentation
```

---

# How to Run the Project

## Step 1: Clone Repository

```bash
git clone https://github.com/harsha2004kota/Mini-c-compiler.git
```

---

## Step 2: Navigate to Project Folder

```bash
cd Mini-c-compiler
```

---

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 4: Run the Compiler

```bash
python main.py
```

---

# Sample Input

```c
int main() {
    int a = 10;
    int b = 20;
    int c;

    c = a + b;

    return c;
}
```

---

# Output

- Tokens Generated
- Parse Tree
- Semantic Analysis Result
- Intermediate Code (TAC)

Example TAC:

```bash
t1 = a + b
c = t1
return c
```

---

# Future Enhancements

- Code Optimization
- Assembly Code Generation
- GUI Interface
- Full C Language Support
- Better Error Handling

---
