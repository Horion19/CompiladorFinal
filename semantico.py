"""
MÓDULO: semantico.py
PROYECTO FINAL: COMPILADORES - FASE 3
(Plantilla)

Analizador Semántico: recorre el AST de la Fase 2 con un método visit_<Tipo>
por cada tipo de nodo, mantiene una Tabla de Símbolos con ámbitos anidados y
verifica tipos, declaraciones, llamadas y returns.
"""

from typing import Dict, List, NamedTuple, Optional, Tuple

from sintactico import ASTNode

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Symbol(NamedTuple):
    """Entrada de la Tabla de Símbolos."""
    name: str
    category: str                   # 'variable', 'parametro' o 'funcion'
    type: str                       # tipo de la variable o tipo de retorno de la función
    scope: str                      # nombre del ámbito donde se declaró
    line: int
    params: Tuple[str, ...] = ()    # solo funciones: tipos de los parámetros
    variadic: bool = False          # solo funciones predefinidas como imprimir(...)

    def type_label(self) -> str:
        if self.category == 'funcion':
            return f"{self.type}({', '.join(self.params)})"
        return self.type


class SemanticError(NamedTuple):
    message: str
    line: int
    column: int


def always_returns(node: ASTNode) -> bool:
    """True si toda ejecución de la sentencia termina en un 'return'."""
    if node.kind == 'Return':
        return True
    if node.kind in ('Bloque', 'Entonces', 'SiNo'):
        return any(always_returns(child) for child in node.children)
    if node.kind == 'If':
        return len(node.children) == 3 and always_returns(node.children[1]) and always_returns(node.children[2])
    return False


class SymbolTable:
    """Pila de ámbitos. Cada ámbito es un diccionario nombre -> Symbol."""

    def __init__(self):
        self.scopes: List[Tuple[str, Dict[str, Symbol]]] = [('global', {})]
        self.all_symbols: List[Symbol] = []     # historial para imprimir la tabla

    @property
    def current_scope(self) -> str:
        return self.scopes[-1][0]

    def open_scope(self, name: str):
        self.scopes.append((name, {}))

    def close_scope(self):
        self.scopes.pop()

    def declare(self, symbol: Symbol) -> Optional[Symbol]:
        """Declara en el ámbito actual. Si ya existía ahí, retorna el anterior."""
        current = self.scopes[-1][1]
        if symbol.name in current:
            return current[symbol.name]             # redeclaración
        current[symbol.name] = symbol
        if symbol.scope != '-':                     # las predefinidas no se listan
            self.all_symbols.append(symbol)
        return None

    def lookup(self, name: str) -> Optional[Symbol]:
        """Busca desde el ámbito actual hacia el global."""
        for _, scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

# ==============================================================================
# 2. REGLAS DE TIPOS
# ==============================================================================

ERROR = 'error'      # tipo de una expresión que ya generó un error (evita cascadas)
NUMERIC = ('int', 'float')

MAX_INT = 2 ** 31 - 1
VALUE_TYPES = ('int', 'float', 'string')
ARITHMETIC = ('+', '-', '*', '/')
EQUALITY = ('==', '!=')


def assignable(target: str, value: str) -> bool:
    """¿Se puede guardar un valor de tipo 'value' en 'target'? (solo int -> float se convierte)"""
    return (target == value and target in VALUE_TYPES) or (target == 'float' and value == 'int')


def binary_result(op: str, left: str, right: str) -> str:
    """Tipo de 'left op right', o ERROR si los operandos no son válidos para el operador."""
    if left in NUMERIC and right in NUMERIC:
        if op in ARITHMETIC:
            return 'float' if 'float' in (left, right) else 'int'
        return 'int'                                    # comparaciones: 1 o 0
    if left == right == 'string':
        if op == '+':
            return 'string'                             # concatenación
        if op in EQUALITY:
            return 'int'
    return ERROR

# ==============================================================================
# 3. ANALIZADOR SEMÁNTICO
# ==============================================================================

class SemanticAnalyzer:
    """
    Recorre el AST con un método visit_<Tipo> por cada tipo de nodo
    (visit_Funcion, visit_Declaracion, visit_Asignacion, visit_OpBinaria...).
    Los métodos de sentencias no retornan nada; los de expresiones retornan
    el tipo calculado: 'int', 'float', 'string', 'void' o ERROR.

    Tipos de nodo que produce el parser de la Fase 2:
      Programa, Funcion, Parametros, Parametro, Declaracion, Variable, Bloque,
      If, While, For, Return, SentenciaExpresion, SentenciaVacia, Asignacion,
      OpBinaria, OpUnaria, Llamada, Identificador, Entero, Flotante, Cadena.

    Si falta un método visit_..., el programa se detiene indicando cuál.
    """

    def __init__(self):
        self.table = SymbolTable()
        self.errors: List[SemanticError] = []
        self.current_function: Optional[Symbol] = None   # para validar 'return'
        self.declaring = ''                              # tipo de la declaración que se está visitando
        self.block_count = 0                             # para nombrar los ámbitos anónimos
        # Función predefinida: imprimir(...) acepta cualquier cosa y es void.
        self.table.declare(Symbol('imprimir', 'funcion', 'void', '-', 0, variadic=True))

    def error(self, message: str, node: ASTNode):
        self.errors.append(SemanticError(message, node.line, node.column))

    def analyze(self, ast: ASTNode) -> Tuple[SymbolTable, List[SemanticError]]:
        self.visit(ast)
        self.errors.sort(key=lambda e: (e.line, e.column))      # en el orden del programa
        return self.table, self.errors

    def visit(self, node: ASTNode):
        method = getattr(self, f"visit_{node.kind}", None)
        if method is None:
            raise NotImplementedError(f"TODO: visit_{node.kind}")
        result = method(node)
        if isinstance(result, str):
            node.type = result          # AST decorado: cada expresión guarda su tipo
        return result

    def visit_children(self, node: ASTNode):
        for child in node.children:
            self.visit(child)

    def visit_Programa(self, node: ASTNode):
        self.visit_children(node)

    # ---------- Literales ----------
    def visit_Entero(self, node):
        if int(node.value) > MAX_INT:           # el MIPS solo maneja enteros de 32 bits
            self.error(f"El entero '{node.value}' excede el rango de int (máximo {MAX_INT})", node)
            return ERROR
        return 'int'

    def visit_Flotante(self, node):
        return 'float'

    def visit_Cadena(self, node):
        return 'string'

    # ---------- EJEMPLO RESUELTO ----------
    def check_condition(self, cond: ASTNode, keyword: str):
        """Verifica que la condición de if/while/for sea numérica."""
        expr = cond.children[0]
        t = self.visit(expr)
        if t not in NUMERIC and t != ERROR:    # ERROR: ya se reportó, no repetir
            self.error(f"La condición del '{keyword}' debe ser numérica, se encontró '{t}'", expr)

    def visit_If(self, node: ASTNode):
        """If -> [Condicion, Entonces, SiNo?]"""
        self.check_condition(node.children[0], 'if')
        for branch in node.children[1:]:          # Entonces y SiNo
            self.visit(branch.children[0])

    # ---------- utilidades ----------
    def open_scope(self, name: str):
        self.block_count += 1
        self.table.open_scope(f"{name} {self.block_count}")

    def value_of(self, node: ASTNode) -> str:
        """Tipo de una expresión de la que se necesita un valor: void no sirve."""
        t = self.visit(node)
        if t == 'void':
            self.error(f"La función '{node.value}' es void y no produce un valor", node)
            node.type = ERROR
            return ERROR
        return t

    def redeclared(self, what: str, name: str, previous: Symbol, node: ASTNode):
        if previous.scope == '-':
            self.error(f"'{name}' es una función predefinida y no puede redeclararse", node)
        else:
            self.error(f"{what} '{name}' ya fue declarad{'a' if what != 'El parámetro' else 'o'} "
                       f"en este ámbito (línea {previous.line})", node)

    # ---------- declaraciones ----------
    def visit_Funcion(self, node: ASTNode):
        """Funcion('tipo nombre') -> [Parametros, Bloque]"""
        ret, name = node.value.split()
        params, body = node.children
        node.type = ret
        types = tuple(p.value.split()[0] for p in params.children)
        symbol = Symbol(name, 'funcion', ret, self.table.current_scope, node.line, types)
        previous = self.table.declare(symbol)               # antes del cuerpo: permite recursión
        if previous:
            self.redeclared("La función", name, previous, node)
        outer, self.current_function = self.current_function, symbol
        self.table.open_scope(name)
        self.visit(params)
        for statement in body.children:                     # parámetros y cuerpo comparten ámbito
            self.visit(statement)
        self.table.close_scope()
        self.current_function = outer
        if ret != 'void' and name != 'main' and not always_returns(body):
            self.error(f"La función '{name}' debe retornar un valor de tipo '{ret}' en todos sus caminos "
                       f"(falta un 'return')", node)

    def visit_Parametros(self, node: ASTNode):
        self.visit_children(node)

    def visit_Parametro(self, node: ASTNode):
        type_, name = node.value.split()
        node.type = type_
        symbol = Symbol(name, 'parametro', type_, self.table.current_scope, node.line)
        if self.table.declare(symbol):
            self.error(f"El parámetro '{name}' está repetido en la función "
                       f"'{self.current_function.name}'", node)

    def visit_Declaracion(self, node: ASTNode):
        """Declaracion('tipo') -> [Variable, ...]"""
        self.declaring = node.value
        self.visit_children(node)

    def visit_Variable(self, node: ASTNode):
        type_ = self.declaring
        node.type = type_
        if node.children:                                   # el valor se evalúa ANTES de declarar
            t = self.value_of(node.children[0])
            if t != ERROR and not assignable(type_, t):
                self.error(f"No se puede asignar '{t}' a la variable '{node.value}' "
                           f"de tipo '{type_}'", node)
        symbol = Symbol(node.value, 'variable', type_, self.table.current_scope, node.line)
        previous = self.table.declare(symbol)
        if previous:
            self.redeclared("La variable", node.value, previous, node)

    # ---------- sentencias ----------
    def visit_Bloque(self, node: ASTNode):
        self.open_scope('bloque')
        self.visit_children(node)
        self.table.close_scope()

    def visit_SentenciaExpresion(self, node: ASTNode):
        self.visit(node.children[0])            # una llamada void es válida como sentencia

    def visit_SentenciaVacia(self, node: ASTNode):
        pass

    def visit_While(self, node: ASTNode):
        """While -> [Condicion, sentencia]"""
        self.check_condition(node.children[0], 'while')
        self.visit(node.children[1])

    def visit_For(self, node: ASTNode):
        """For -> [Inicio?, Condicion?, Paso?, cuerpo]"""
        self.open_scope('for')
        for part in node.children[:-1]:
            if part.kind == 'Condicion':
                self.check_condition(part, 'for')
            else:
                self.visit(part.children[0])    # Inicio (declaración o expresión) y Paso
        self.visit(node.children[-1])
        self.table.close_scope()

    def visit_Return(self, node: ASTNode):
        fn = self.current_function
        value = self.value_of(node.children[0]) if node.children else None
        if fn is None:
            self.error("'return' fuera de una función", node)
        elif value is None:
            if fn.type != 'void':
                self.error(f"La función '{fn.name}' debe retornar un valor de tipo '{fn.type}'", node)
        elif fn.type == 'void':
            self.error(f"La función '{fn.name}' es void y no puede retornar un valor", node)
        elif value != ERROR and not assignable(fn.type, value):
            self.error(f"No se puede retornar '{value}' en la función '{fn.name}' "
                       f"que retorna '{fn.type}'", node)

    # ---------- expresiones ----------
    def visit_Identificador(self, node: ASTNode) -> str:
        symbol = self.table.lookup(node.value)
        if symbol is None:
            self.error(f"La variable '{node.value}' no está declarada", node)
            return ERROR
        if symbol.category == 'funcion':
            self.error(f"'{node.value}' es una función, no una variable", node)
            return ERROR
        return symbol.type

    def visit_Asignacion(self, node: ASTNode) -> str:
        """Asignacion('nombre') -> [expr]"""
        value = self.value_of(node.children[0])
        symbol = self.table.lookup(node.value)
        if symbol is None:
            self.error(f"La variable '{node.value}' no está declarada", node)
            return ERROR
        if symbol.category == 'funcion':
            self.error(f"'{node.value}' es una función y no se le puede asignar un valor", node)
            return ERROR
        if value != ERROR and not assignable(symbol.type, value):
            self.error(f"No se puede asignar '{value}' a '{node.value}' de tipo '{symbol.type}'", node)
        return symbol.type

    def visit_OpUnaria(self, node: ASTNode) -> str:
        t = self.value_of(node.children[0])
        if t == ERROR:
            return ERROR
        if t in NUMERIC:
            return t
        self.error(f"El operador '{node.value}' no se puede aplicar a '{t}'", node)
        return ERROR

    def visit_OpBinaria(self, node: ASTNode) -> str:
        left = self.value_of(node.children[0])
        right = self.value_of(node.children[1])
        if left == ERROR or right == ERROR:
            return ERROR                         # ya se reportó: no repetir el mismo problema
        result = binary_result(node.value, left, right)
        if result == ERROR:
            self.error(f"El operador '{node.value}' no se puede aplicar a '{left}' y '{right}'", node)
        return result

    def visit_Llamada(self, node: ASTNode) -> str:
        arg_types = [self.value_of(arg) for arg in node.children]
        symbol = self.table.lookup(node.value)
        if symbol is None:
            self.error(f"La función '{node.value}' no está declarada", node)
            return ERROR
        if symbol.category != 'funcion':
            self.error(f"'{node.value}' no es una función", node)
            return ERROR
        if not symbol.variadic:
            if len(arg_types) != len(symbol.params):
                self.error(f"La función '{node.value}' espera {len(symbol.params)} argumento(s) "
                           f"y recibió {len(arg_types)}", node)
            else:
                for i, (expected, got) in enumerate(zip(symbol.params, arg_types), start=1):
                    if got != ERROR and not assignable(expected, got):
                        self.error(f"El argumento {i} de '{node.value}' debe ser '{expected}', "
                                   f"no '{got}'", node.children[i - 1])
        return symbol.type


def format_table(table: SymbolTable) -> str:
    headers = ("Nombre", "Categoría", "Tipo", "Ámbito", "Línea")
    rows = [(s.name, s.category, s.type_label(), s.scope, str(s.line)) for s in table.all_symbols]
    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
    widths = [max(w, 6) for w in widths]
    fmt = lambda r: " | ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip()
    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([fmt(headers), sep] + [fmt(r) for r in rows])
