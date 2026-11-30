"""
MÓDULO: lexer.py
PROYECTO FINAL: COMPILADORES - FASE 1

Analizador léxico: convierte el texto fuente en una lista de Tokens.
Los errores léxicos no detienen el análisis: se acumulan y se reportan todos.

Tipos de token: ID, INT_LITERAL, FLOAT_LITERAL, STRING_LITERAL,
KEYWORD (palabras reservadas) y OP (operadores y delimitadores).
"""

import re
from typing import List, Tuple


class Token:
    """Unidad léxica: tipo, lexema, línea y columna (ambas desde 1)."""

    def __init__(self, type: str, value: str, line: int, column: int):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.column})"


class LexError:
    """Error léxico (no es excepción: se acumulan en una lista)."""

    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column


KEYWORDS = {'if', 'else', 'while', 'for', 'return', 'int', 'float', 'string', 'void'}
VALID_ESCAPES = {'n', 't', '"', '\\'}          # secuencias que entiende el ensamblador MIPS

# El orden importa: la primera alternativa que coincide gana.
# Solo se aceptan letras y dígitos ASCII: los nombres terminan siendo etiquetas del .asm.
SPEC = [
    ('COMMENT',        r'//[^\n]*|/\*[\s\S]*?\*/'),
    ('BAD_COMMENT',    r'/\*[\s\S]*'),                                  # '/*' sin cierre
    ('SKIP',           r'[ \t\r]+'),
    ('NL',             r'\n'),
    ('STRING_LITERAL', r'"(?:[^"\\\n]|\\.)*"'),
    ('BAD_STRING',     r'"[^\n]*'),                                     # comilla sin cierre
    ('BAD_NUMBER',     r'[0-9]+(?:\.[0-9]+)?[A-Za-z_][A-Za-z0-9_]*'),   # 12abc
    ('FLOAT_LITERAL',  r'[0-9]+\.[0-9]+'),
    ('INT_LITERAL',    r'[0-9]+'),
    ('ID',             r'[A-Za-z_][A-Za-z0-9_]*'),
    ('OP',             r'==|!=|<=|>=|[+\-*/<>=(){};,]'),
    ('BAD',            r'.'),
]
MASTER = re.compile('|'.join(f'(?P<{name}>{pattern})' for name, pattern in SPEC))
BAD_ESCAPE = re.compile(r'\\(.)')


def invalid_escape(literal: str) -> str:
    """Retorna la primera secuencia de escape inválida de un literal de cadena ('' si no hay)."""
    for m in BAD_ESCAPE.finditer(literal.replace('\\\\', '')):
        if m.group(1) not in VALID_ESCAPES:
            return m.group(0)
    return ''


def tokenize(source: str) -> Tuple[List[Token], List[LexError]]:
    """Retorna (tokens, errores_léxicos)."""
    tokens: List[Token] = []
    errors: List[LexError] = []
    line, line_start = 1, 0
    for m in MASTER.finditer(source):
        kind, text = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == 'NL':
            line += 1
            line_start = m.end()
        elif kind == 'SKIP':
            continue
        elif kind in ('COMMENT', 'BAD_COMMENT'):
            if kind == 'BAD_COMMENT':
                errors.append(LexError("comentario de bloque sin cerrar", line, col))
            newlines = text.count('\n')
            if newlines:
                line += newlines
                line_start = m.start() + text.rfind('\n') + 1
        elif kind == 'BAD_STRING':
            errors.append(LexError("cadena sin cerrar", line, col))
        elif kind == 'BAD_NUMBER':
            errors.append(LexError(f"número mal formado '{text}'", line, col))
        elif kind == 'BAD':
            errors.append(LexError(f"carácter inválido '{text}'", line, col))
        elif kind == 'STRING_LITERAL' and invalid_escape(text):
            errors.append(LexError(f"secuencia de escape inválida '{invalid_escape(text)}'", line, col))
        elif kind == 'ID' and text in KEYWORDS:
            tokens.append(Token('KEYWORD', text, line, col))
        else:
            tokens.append(Token(kind, text, line, col))
    return tokens, errors
