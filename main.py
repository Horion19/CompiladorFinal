"""
MÓDULO: main.py
PROYECTO FINAL: COMPILADORES

Punto de entrada: léxico -> sintáctico -> semántico -> código intermedio -> MIPS.
Si una fase encuentra errores, los reporta todos y no pasa a la siguiente.

Uso:
    python main.py programa.txt [--tokens] [--ast] [--cuadruplos] [--asm] [--optimizar]

Genera programa.asm junto al fuente; se ejecuta en MARS 4.5:
    java -jar Mars4_5.jar nc programa.asm
"""

import argparse
import os
import sys

from intermedio import IntermediateCodeGenerator, format_code, format_quads
from lexer import tokenize
from mips import MipsGenerator
from optimizador import optimize
from semantico import SemanticAnalyzer, format_table
from sintactico import Parser

sys.setrecursionlimit(4000)         # expresiones y bloques muy anidados


PHASES = {'LEXICO': 'léxica', 'SINTACTICO': 'sintáctica', 'SEMANTICO': 'semántica'}


def report(kind: str, errors) -> int:
    """Imprime los errores de una fase y retorna el código de salida."""
    for e in errors:
        print(f"[ERROR {kind}] Línea {e.line}, columna {e.column}: {e.message}")
    print(f"\nCompilación fallida: {len(errors)} error(es) en la fase {PHASES[kind]}.")
    return 1


def format_tokens(tokens) -> str:
    lines = [f"{t.line:>4}:{t.column:<4} {t.type:<15} {t.value}" for t in tokens]
    return "\n".join(["línea:col tipo            lexema"] + lines)


def compile_source(source: str, args, asm_path: str) -> int:
    tokens, lex_errors = tokenize(source)
    if args.tokens:
        print(format_tokens(tokens))
    if lex_errors:
        return report("LEXICO", lex_errors)

    ast, syntax_errors = Parser(tokens).parse()
    if args.ast:
        print("=== AST ===")
        print(ast.pretty())
    if syntax_errors:
        return report("SINTACTICO", syntax_errors)

    table, semantic_errors = SemanticAnalyzer().analyze(ast)
    if args.ast:
        print("\n=== AST decorado (tipo de cada expresión entre < >) ===")
        print(ast.pretty())
        print("\n=== Tabla de símbolos ===")
        print(format_table(table))
    if semantic_errors:
        return report("SEMANTICO", semantic_errors)

    generator = IntermediateCodeGenerator()
    code = generator.generate(ast)
    if args.optimizar:
        code = optimize(code)
    if args.cuadruplos:
        print("=== Código intermedio ===")
        print(format_code(code))
        print("\n=== Cuádruplos ===")
        print(format_quads(code))

    mips = MipsGenerator(code, generator.types, generator.return_types).generate()
    with open(asm_path, "w", encoding="latin-1", errors="replace") as f:    # MARS lee el .asm en 8 bits
        f.write(mips)
    if args.asm:
        print("=== MIPS ===")
        print(mips)
    print(f"Compilación exitosa: {asm_path}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Compilador: .txt -> código intermedio -> MIPS (MARS 4.5)")
    ap.add_argument("archivo", help="programa fuente")
    ap.add_argument("--tokens", action="store_true", help="muestra los tokens")
    ap.add_argument("--ast", action="store_true", help="muestra el AST, el AST decorado y la tabla de símbolos")
    ap.add_argument("--cuadruplos", action="store_true", help="muestra el código intermedio y los cuádruplos")
    ap.add_argument("--optimizar", action="store_true", help="extra: plegado de constantes y peephole")
    ap.add_argument("--asm", action="store_true", help="muestra el código MIPS generado")
    args = ap.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        with open(args.archivo, encoding="utf-8") as f:
            source = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"[ERROR] No se puede leer '{args.archivo}': {getattr(e, 'strerror', None) or e}")
        return 2

    asm_path = os.path.splitext(args.archivo)[0] + ".asm"
    try:
        return compile_source(source, args, asm_path)
    except RecursionError:
        print("[ERROR] El programa tiene expresiones o bloques demasiado anidados para compilarse")
        return 1
    except Exception as e:                      # nunca mostrar un traceback al usuario
        print(f"[ERROR INTERNO] El compilador falló ({type(e).__name__}: {e})")
        return 3


if __name__ == "__main__":
    sys.exit(main())
