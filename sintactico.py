"""
MÓDULO: sintactico.py
PROYECTO FINAL: COMPILADORES - FASE 2

Analizador Sintáctico Descendente Recursivo. Cada regla de la gramática
(ver GRAMATICA.md) corresponde a un método de la clase Parser.

Nota: no se llama parser.py porque en Python 3.8 y 3.9 existe un módulo
estándar con ese nombre que tiene prioridad al hacer el import.

Forma del AST (la usan semantico.py e intermedio.py):
  Programa            [declaraciones y sentencias]
  Funcion  'tipo nombre'   [Parametros, Bloque]
  Parametros          [Parametro 'tipo nombre', ...]
  Declaracion 'tipo'  [Variable 'nombre' [valor inicial?], ...]
  Bloque              [sentencias]
  If                  [Condicion [expr], Entonces [sentencia], SiNo [sentencia]?]
  While               [Condicion [expr], sentencia]
  For                 [Inicio?, Condicion?, Paso?, sentencia]   (el último es el cuerpo)
  Return              [expr?]
  SentenciaExpresion  [expr]          SentenciaVacia
  Asignacion 'nombre' [expr]          OpBinaria 'op' [izq, der]   OpUnaria '-' [expr]
  Llamada 'nombre'    [argumentos]    Identificador 'nombre'
  Entero / Flotante / Cadena 'lexema'
"""

from typing import List, Optional, Tuple

from lexer import Token

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class ASTNode:
    """Nodo del Árbol de Sintaxis Abstracta (AST)."""

    def __init__(self, kind: str, value: Optional[str] = None,
                 children: Optional[List['ASTNode']] = None, line: int = 0, column: int = 0):
        self.kind = kind            # Tipo de nodo: 'Programa', 'If', 'OpBinaria', ...
        self.value = value          # Dato asociado: nombre, operador, literal...
        self.children = children or []
        self.line = line            # Posición del token de origen (para la Fase 3)
        self.column = column
        self.type: Optional[str] = None     # lo asigna la Fase 3 (AST decorado)

    def pretty(self, prefix: str = "", is_last: bool = True, is_root: bool = True) -> str:
        """Devuelve el árbol como texto con sangría (con el tipo si ya fue decorado)."""
        label = self.kind if self.value is None else f"{self.kind}: {self.value}"
        if self.type is not None:
            label += f"  <{self.type}>"
        if is_root:
            lines, child_prefix = [label], ""
        else:
            lines = [prefix + ("└── " if is_last else "├── ") + label]
            child_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(self.children):
            lines.append(child.pretty(child_prefix, i == len(self.children) - 1, False))
        return "\n".join(lines)


class ParseError(Exception):
    """Error sintáctico detectado (se lanza para abortar la regla actual)."""

    def __init__(self, message: str, line: int, column: int):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

# ==============================================================================
# 2. CONSTANTES DE LA GRAMÁTICA
# ==============================================================================

# Operadores, delimitadores y palabras reservadas se comparan por su LEXEMA
# (token.value) con self.check(...), así no importa cómo se llamen sus tipos
# en el lexer. Identificadores y literales se comparan por su TIPO.
LITERALS = {'INT_LITERAL': 'Entero', 'FLOAT_LITERAL': 'Flotante', 'STRING_LITERAL': 'Cadena'}

TYPES = {'int', 'float', 'string', 'void'}

# Tokens con los que inicia una sentencia: puntos de sincronización.
STATEMENT_START = {'if', 'while', 'for', 'return', 'int', 'float', 'string', 'void'}

# ==============================================================================
# 3. CLASE PRINCIPAL DEL ANALIZADOR SINTÁCTICO
# ==============================================================================

class Parser:
    """
    Analizador Sintáctico (Parser) descendente recursivo.
    Transforma una lista de Tokens en un AST y una lista de Errores Sintácticos.

    Regla general: cada regla de la gramática (GRAMATICA.md) es un método.
    Un método consume los tokens de su construcción y retorna un ASTNode;
    si encuentra un token inesperado lanza un ParseError (ver self.expect).
    """

    def __init__(self, tokens: List[Token]):
        # Se agrega un token EOF para no tener que revisar el fin de la lista.
        last = tokens[-1] if tokens else Token('EOF', '', 1, 0)
        eof = Token('EOF', '', last.line, last.column + len(last.value))
        self.tokens = list(tokens) + [eof]
        self.pos = 0
        self.errors: List[ParseError] = []

    # --------------------------------------------------------------------------
    # Utilidades
    # --------------------------------------------------------------------------

    @property
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek(self, k: int = 1) -> Token:
        """Mira k tokens adelante sin consumirlos (lookahead)."""
        return self.tokens[min(self.pos + k, len(self.tokens) - 1)]

    def check(self, *values: str) -> bool:
        """¿El token actual es alguno de estos lexemas? (no aplica a ID ni literales)"""
        tok = self.current
        return tok.type not in ('ID', 'EOF') and tok.type not in LITERALS and tok.value in values

    def check_at(self, k: int, *values: str) -> bool:
        """Igual que check, pero sobre el token k posiciones adelante."""
        tok = self.peek(k)
        return tok.type not in ('ID', 'EOF') and tok.type not in LITERALS and tok.value in values

    def at_end(self) -> bool:
        return self.current.type == 'EOF'

    def advance(self) -> Token:
        tok = self.current
        if not self.at_end():
            self.pos += 1
        return tok

    @staticmethod
    def describe(tok: Token) -> str:
        return "fin de archivo" if tok.type == 'EOF' else f"'{tok.value}'"

    def error(self, message: str, tok: Optional[Token] = None) -> ParseError:
        tok = tok or self.current
        return ParseError(message, tok.line, tok.column)

    def expect(self, value: str, context: str = "") -> Token:
        """Consume el lexema esperado o lanza un ParseError."""
        if self.check(value):
            return self.advance()
        msg = f"Se esperaba '{value}'{' ' + context if context else ''} pero se encontró {self.describe(self.current)}"
        # Para ';' y ')' faltantes se señala justo después del token anterior,
        # que es donde el programador olvidó escribirlo.
        if value in (';', ')') and self.pos > 0:
            prev = self.tokens[self.pos - 1]
            raise ParseError(msg, prev.line, prev.column + len(prev.value))
        raise self.error(msg)

    def expect_id(self, context: str = "") -> Token:
        if self.current.type == 'ID':
            return self.advance()
        raise self.error(f"Se esperaba un identificador{' ' + context if context else ''} "
                         f"pero se encontró {self.describe(self.current)}")

    # --------------------------------------------------------------------------
    # Recuperación de errores
    # --------------------------------------------------------------------------

    def synchronize(self):
        """
        Recuperación en Modo Pánico: descarta tokens hasta un punto seguro:
        después de ';', después de un bloque '{ }' completo, antes de '}'
        (cierre del bloque que contiene la sentencia) o antes del inicio de
        otra sentencia. Los bloques '{ }' que aparecen al descartar se saltan
        completos (profundidad), para no dejar un '}' huérfano que genere
        errores en cascada.
        (El avance mínimo de un token lo garantiza recover().)
        """
        depth = 0
        while not self.at_end():
            if depth == 0 and (self.check('}') or self.check(*STATEMENT_START)):
                return
            ends_statement = self.check(';')
            if self.check('{'):
                depth += 1
            elif self.check('}'):
                depth -= 1
                ends_statement = True
            self.advance()
            if depth == 0 and ends_statement:
                return

    def recover(self, start: int):
        """Sincroniza y garantiza progreso respecto a `start` (evita ciclos infinitos)."""
        self.synchronize()
        if self.pos == start and not self.at_end():
            self.advance()

    # --------------------------------------------------------------------------
    # programa -> declaracion* EOF
    # --------------------------------------------------------------------------

    def parse(self) -> Tuple[ASTNode, List[ParseError]]:
        """Analiza el programa completo y retorna (AST, errores)."""
        program = ASTNode('Programa')
        while not self.at_end():
            start = self.pos
            try:
                program.children.append(self.declaration())
            except ParseError as e:
                self.errors.append(e)
                self.recover(start)
        return program, self.errors

    # --------------------------------------------------------------------------
    # Declaraciones
    # --------------------------------------------------------------------------

    def declaration(self) -> ASTNode:
        """declaracion -> funcion | sentencia   (funciones solo en nivel superior)"""
        if self.check(*TYPES) and self.peek(1).type == 'ID' and self.check_at(2, '('):
            return self.function_declaration()
        return self.statement()

    def type_spec(self, allow_void: bool, where: str) -> Token:
        """tipo -> 'int' | 'float' | 'string' | 'void'"""
        if not self.check(*TYPES):
            raise self.error(f"Se esperaba un tipo pero se encontró {self.describe(self.current)}")
        tok = self.advance()
        if tok.value == 'void' and not allow_void:
            raise self.error(f"'void' no es válido {where}", tok)
        return tok

    def function_declaration(self) -> ASTNode:
        """funcion -> tipo ID '(' parametros? ')' bloque"""
        ret = self.type_spec(True, "")
        name = self.expect_id("como nombre de la función")
        open_tok = self.expect('(', "después del nombre de la función")
        params = ASTNode('Parametros', line=open_tok.line, column=open_tok.column)
        if not self.check(')'):
            params.children.append(self.parameter())
            while self.check(','):
                self.advance()
                params.children.append(self.parameter())
        self.expect(')', "al cerrar los parámetros")
        body = self.block()
        return ASTNode('Funcion', f"{ret.value} {name.value}", [params, body], name.line, name.column)

    def parameter(self) -> ASTNode:
        """parametro -> tipo ID"""
        t = self.type_spec(False, "como tipo de parámetro")
        name = self.expect_id("como nombre del parámetro")
        return ASTNode('Parametro', f"{t.value} {name.value}", line=name.line, column=name.column)

    def var_declaration(self) -> ASTNode:
        """declvar -> tipo variable (',' variable)* ';'"""
        t = self.type_spec(False, "como tipo de variable")
        node = ASTNode('Declaracion', t.value, [self.variable()], t.line, t.column)
        while self.check(','):
            self.advance()
            node.children.append(self.variable())
        self.expect(';', "al terminar la declaración")
        return node

    def variable(self) -> ASTNode:
        """variable -> ID ('=' expresion)?"""
        name = self.expect_id("después del tipo")
        if self.check('('):
            raise self.error("Las funciones solo pueden declararse en el nivel superior")
        var = ASTNode('Variable', name.value, line=name.line, column=name.column)
        if self.check('='):
            self.advance()
            var.children.append(self.expression())
        return var

    # --------------------------------------------------------------------------
    # Sentencias
    # --------------------------------------------------------------------------

    def starts_expression(self) -> bool:
        tok = self.current
        return tok.type == 'ID' or tok.type in LITERALS or self.check('(', '-')

    def statement(self) -> ASTNode:
        """sentencia -> bloque | if | while | for | return | declvar | ';' | expr ';'"""
        if self.check('{'):
            return self.block()
        if self.check('if'):
            return self.if_statement()
        if self.check('while'):
            return self.while_statement()
        if self.check('for'):
            return self.for_statement()
        if self.check('return'):
            return self.return_statement()
        if self.check(*TYPES):
            return self.var_declaration()
        if self.check(';'):
            tok = self.advance()
            return ASTNode('SentenciaVacia', line=tok.line, column=tok.column)
        if self.starts_expression():
            return self.expression_statement()
        raise self.error(f"Sentencia no válida: se encontró {self.describe(self.current)}")

    def block(self) -> ASTNode:
        """bloque -> '{' sentencia* '}'   (recupera errores dentro del bloque)"""
        tok = self.expect('{', "para abrir el bloque")
        node = ASTNode('Bloque', line=tok.line, column=tok.column)
        while not self.check('}') and not self.at_end():
            start = self.pos
            try:
                node.children.append(self.statement())
            except ParseError as e:
                self.errors.append(e)
                self.recover(start)
        self.expect('}', "al cerrar el bloque")
        return node

    def if_statement(self) -> ASTNode:
        """if -> 'if' '(' expresion ')' sentencia ('else' sentencia)?"""
        tok = self.advance()                                    # consume 'if'
        self.expect('(', "después de 'if'")
        cond = self.expression()
        self.expect(')', "al cerrar la condición del 'if'")
        children = [ASTNode('Condicion', children=[cond]),
                    ASTNode('Entonces', children=[self.statement()])]
        if self.check('else'):            # el else se asocia con el if más cercano
            self.advance()
            children.append(ASTNode('SiNo', children=[self.statement()]))
        return ASTNode('If', children=children, line=tok.line, column=tok.column)

    def while_statement(self) -> ASTNode:
        """while -> 'while' '(' expresion ')' sentencia"""
        tok = self.advance()
        self.expect('(', "después de 'while'")
        cond = self.expression()
        self.expect(')', "al cerrar la condición del 'while'")
        body = self.statement()
        return ASTNode('While', children=[ASTNode('Condicion', children=[cond]), body],
                       line=tok.line, column=tok.column)

    def for_statement(self) -> ASTNode:
        """for -> 'for' '(' (declvar | expr ';' | ';') expresion? ';' expresion? ')' sentencia"""
        tok = self.advance()
        self.expect('(', "después de 'for'")
        children = []
        if self.check(*TYPES):
            children.append(ASTNode('Inicio', children=[self.var_declaration()]))   # ya consume su ';'
        elif self.check(';'):
            self.advance()
        else:
            children.append(ASTNode('Inicio', children=[self.expression()]))
            self.expect(';', "después de la inicialización del 'for'")
        if not self.check(';'):
            children.append(ASTNode('Condicion', children=[self.expression()]))
        self.expect(';', "después de la condición del 'for'")
        if not self.check(')'):
            children.append(ASTNode('Paso', children=[self.expression()]))
        self.expect(')', "al cerrar el encabezado del 'for'")
        children.append(self.statement())                       # el cuerpo es siempre el último
        return ASTNode('For', children=children, line=tok.line, column=tok.column)

    def return_statement(self) -> ASTNode:
        """return -> 'return' expresion? ';'"""
        tok = self.advance()
        children = []
        if not self.check(';'):
            children.append(self.expression())
        self.expect(';', "después de 'return'")
        return ASTNode('Return', children=children, line=tok.line, column=tok.column)

    def expression_statement(self) -> ASTNode:
        """exprsent -> expresion ';'"""
        expr = self.expression()
        self.expect(';', "al terminar la expresión")
        return ASTNode('SentenciaExpresion', children=[expr], line=expr.line, column=expr.column)

    # --------------------------------------------------------------------------
    # Expresiones (de menor a mayor precedencia)
    # --------------------------------------------------------------------------

    def expression(self) -> ASTNode:
        """expresion -> asignacion"""
        return self.assignment()

    def assignment(self) -> ASTNode:
        """asignacion -> igualdad ('=' asignacion)?   (asociativa a la derecha)"""
        left = self.equality()
        if self.check('='):
            eq = self.advance()
            if left.kind != 'Identificador':
                raise self.error("El lado izquierdo de la asignación debe ser una variable", eq)
            value = self.assignment()
            return ASTNode('Asignacion', left.value, [value], left.line, left.column)
        return left

    def binary_level(self, next_level, operators) -> ASTNode:
        """nivel -> siguiente (op siguiente)*   (asociativo a la izquierda)"""
        node = next_level()
        while self.check(*operators):
            op = self.advance()
            right = next_level()
            node = ASTNode('OpBinaria', op.value, [node, right], op.line, op.column)
        return node

    def equality(self) -> ASTNode:
        """igualdad -> relacional (('==' | '!=') relacional)*"""
        return self.binary_level(self.relational, ('==', '!='))

    def relational(self) -> ASTNode:
        """relacional -> aditivo (('<' | '<=' | '>' | '>=') aditivo)*"""
        return self.binary_level(self.additive, ('<', '<=', '>', '>='))

    def additive(self) -> ASTNode:
        """aditivo -> multiplicativo (('+' | '-') multiplicativo)*"""
        return self.binary_level(self.multiplicative, ('+', '-'))

    def multiplicative(self) -> ASTNode:
        """multiplicativo -> unario (('*' | '/') unario)*"""
        return self.binary_level(self.unary, ('*', '/'))

    def unary(self) -> ASTNode:
        """unario -> '-' unario | primario"""
        if self.check('-'):
            op = self.advance()
            return ASTNode('OpUnaria', op.value, [self.unary()], op.line, op.column)
        return self.primary()

    def primary(self) -> ASTNode:
        """primario -> LITERAL | ID | ID '(' argumentos? ')' | '(' expresion ')'"""
        tok = self.current
        if tok.type in LITERALS:
            self.advance()
            return ASTNode(LITERALS[tok.type], tok.value, line=tok.line, column=tok.column)
        if tok.type == 'ID':
            self.advance()
            if self.check('('):
                return self.call(tok)
            return ASTNode('Identificador', tok.value, line=tok.line, column=tok.column)
        if self.check('('):
            self.advance()
            expr = self.expression()
            self.expect(')', "al cerrar la expresión")
            return expr
        raise self.error(f"Se esperaba una expresión pero se encontró {self.describe(tok)}")

    def call(self, name_tok: Token) -> ASTNode:
        """llamada -> ID '(' (expresion (',' expresion)*)? ')'"""
        self.advance()                                          # consume '('
        args = []
        if not self.check(')'):
            args.append(self.expression())
            while self.check(','):
                self.advance()
                args.append(self.expression())
        self.expect(')', "al cerrar la llamada a la función")
        return ASTNode('Llamada', name_tok.value, args, name_tok.line, name_tok.column)
