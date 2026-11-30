"""
MÓDULO: intermedio.py
PROYECTO FINAL: COMPILADORES - FASE 4 (PARTE A)
(Plantilla)

Generador de Código Intermedio: recorre el AST decorado por la Fase 3 (cada
expresión tiene el atributo .type) y produce Código de Tres Direcciones,
representado internamente como una lista de Cuádruplos (op, arg1, arg2, result).
"""

from typing import Dict, List, NamedTuple, Optional

from sintactico import ASTNode

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Quad(NamedTuple):
    """Cuádruplo: una instrucción de código de tres direcciones."""
    op: str
    arg1: Optional[str] = None
    arg2: Optional[str] = None
    result: Optional[str] = None

    def __str__(self) -> str:
        op, a1, a2, r = self
        if op == '=':
            return f"{r} = {a1}"
        if op in BINARY_OPS:
            return f"{r} = {a1} {op} {a2}"
        if op == 'neg':
            return f"{r} = -{a1}"
        if op == 'itof':
            return f"{r} = (float) {a1}"
        if op == 'label':
            return f"{r}:"
        if op == 'goto':
            return f"goto {r}"
        if op == 'if_false':
            return f"if_false {a1} goto {r}"
        if op == 'param':
            return f"param {a1}"
        if op == 'call':
            return f"{r} = call {a1}, {a2}" if r else f"call {a1}, {a2}"
        if op == 'return':
            return f"return {a1}" if a1 is not None else "return"
        if op == 'func':
            return f"func {a1}({a2 or ''}):"
        return op                                   # end_func, halt


BINARY_OPS = {'+', '-', '*', '/', '<', '>', '<=', '>=', '==', '!='}
ARITHMETIC_OPS = {'+', '-', '*', '/'}
DEFAULTS = {'int': '0', 'float': '0.0', 'string': '""'}

# ==============================================================================
# 2. GENERADOR
# ==============================================================================

class IntermediateCodeGenerator:

    def __init__(self):
        self.code: List[Quad] = []
        self.temp_count = 0
        self.label_count = 0
        self.scopes: List[Dict[str, str]] = [{}]       # nombre fuente -> nombre en el código
        self.rename_count: Dict[str, int] = {}
        self.global_names = set()
        self.functions: Dict[str, ASTNode] = {}
        self.current_return_type: Optional[str] = None
        # Tipo de cada variable y temporal, por función ('' = código global).
        # La generación de MIPS lo necesita para elegir instrucciones de enteros o de float.
        self.current_function = ''
        self.types: Dict[str, Dict[str, str]] = {'': {}}
        self.return_types: Dict[str, str] = {}

    # ---------- utilidades ----------
    def emit(self, op, arg1=None, arg2=None, result=None):
        self.code.append(Quad(op, arg1, arg2, result))

    def new_temp(self, type_: str) -> str:
        self.temp_count += 1
        name = f"t{self.temp_count}"
        self.types[self.current_function][name] = type_
        return name

    def new_label(self) -> str:
        self.label_count += 1
        return f"L{self.label_count}"

    def declare(self, name: str, type_: str) -> str:
        """Da a cada variable un nombre único cuando oculta a otra (limite -> limite.1)."""
        visible = any(name in s for s in self.scopes) or \
            (len(self.scopes) > 1 and name in self.global_names)
        # También se renombra si el nombre ya se usó en esta función (dos bloques con
        # variables de distinto tipo) o si se parece a un temporal (t1, t2...).
        reused = name in self.types[self.current_function] or (name[0] == 't' and name[1:].isdigit())
        if visible or reused:
            self.rename_count[name] = self.rename_count.get(name, 0) + 1
            ir_name = f"{name}.{self.rename_count[name]}"
        else:
            ir_name = name
        self.scopes[-1][name] = ir_name
        self.types[self.current_function][ir_name] = type_
        return ir_name

    def resolve(self, name: str) -> str:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return name

    def convert(self, operand: str, from_type: str, to_type: str) -> str:
        """Inserta la conversión implícita int -> float que validó la Fase 3."""
        if from_type == 'int' and to_type == 'float':
            t = self.new_temp('float')
            self.emit('itof', operand, None, t)
            return t
        return operand

    # ---------- programa ----------
    def generate(self, ast: ASTNode) -> List[Quad]:
        """
        Estructura del código generado:
          1. Código global (variables globales y sentencias fuera de funciones)
          2. call main, 0  (si existe main)  y  halt
          3. Cada función: func nombre(params): ... end_func
        """
        functions = [n for n in ast.children if n.kind == 'Funcion']
        for n in ast.children:
            if n.kind == 'Declaracion':
                self.global_names.update(v.value for v in n.children)
        for f in functions:
            self.functions[f.value.split()[1]] = f

        for n in ast.children:
            if n.kind != 'Funcion':
                self.statement(n)
        if 'main' in self.functions:
            self.emit('call', 'main', '0')
        self.emit('halt')
        for f in functions:
            self.function(f)
        return self.code

    def function(self, node: ASTNode):
        """Funcion('tipo nombre') -> [Parametros, Bloque]"""
        return_type, name = node.value.split()
        params, body = node.children
        self.scopes.append({})
        self.current_function = name
        self.types[name] = {}
        self.return_types[name] = return_type
        self.current_return_type = return_type
        ir_params = []
        for p in params.children:
            param_type, param_name = p.value.split()
            ir_params.append(self.declare(param_name, param_type))
        self.emit('func', name, ", ".join(ir_params) or None)
        for statement in body.children:             # parámetros y cuerpo comparten ámbito
            self.statement(statement)
        self.emit('end_func')
        self.scopes.pop()
        self.current_function = ''
        self.current_return_type = None

    # ---------- sentencias ----------
    def statement(self, node: ASTNode):
        method = getattr(self, f"stmt_{node.kind}", None)
        if method is None:
            raise NotImplementedError(f"TODO: stmt_{node.kind}")
        method(node)

    def stmt_Declaracion(self, node: ASTNode):
        """Declaracion('tipo') -> [Variable('nombre') [valor inicial?], ...]"""
        type_ = node.value
        for var in node.children:
            if var.children:                        # el valor se evalúa antes de declarar el nombre
                init = self.expr(var.children[0])
                init = self.convert(init, var.children[0].type, type_)
            else:
                init = DEFAULTS[type_]
            self.emit('=', init, None, self.declare(var.value, type_))

    def stmt_SentenciaExpresion(self, node: ASTNode):
        expr = node.children[0]
        if expr.kind == 'Llamada':                  # una llamada como sentencia no guarda resultado
            self.call(expr, want_result=False)
        else:
            self.expr(expr)

    def stmt_SentenciaVacia(self, node: ASTNode):
        pass

    def stmt_Bloque(self, node: ASTNode):
        self.scopes.append({})
        for statement in node.children:
            self.statement(statement)
        self.scopes.pop()

    def stmt_If(self, node: ASTNode):
        """If -> [Condicion, Entonces, SiNo?]"""
        has_else = len(node.children) > 2
        else_label = self.new_label()
        end_label = self.new_label() if has_else else else_label
        cond = self.expr(node.children[0].children[0])
        self.emit('if_false', cond, None, else_label)
        self.statement(node.children[1].children[0])
        if has_else:
            self.emit('goto', None, None, end_label)
            self.emit('label', None, None, else_label)
            self.statement(node.children[2].children[0])
        self.emit('label', None, None, end_label)

    # ---------- EJEMPLO RESUELTO ----------
    def stmt_While(self, node: ASTNode):
        start, end = self.new_label(), self.new_label()
        self.emit('label', None, None, start)
        cond = self.expr(node.children[0].children[0])
        self.emit('if_false', cond, None, end)
        self.statement(node.children[1])
        self.emit('goto', None, None, start)
        self.emit('label', None, None, end)

    def stmt_For(self, node: ASTNode):
        """For -> [Inicio?, Condicion?, Paso?, cuerpo]"""
        parts = {child.kind: child.children[0] for child in node.children[:-1]}
        start, end = self.new_label(), self.new_label()
        self.scopes.append({})                      # la variable del 'for' vive solo dentro de él
        if 'Inicio' in parts:
            if parts['Inicio'].kind == 'Declaracion':
                self.statement(parts['Inicio'])
            else:
                self.expr(parts['Inicio'])
        self.emit('label', None, None, start)
        if 'Condicion' in parts:
            cond = self.expr(parts['Condicion'])
            self.emit('if_false', cond, None, end)
        self.statement(node.children[-1])
        if 'Paso' in parts:
            self.expr(parts['Paso'])
        self.emit('goto', None, None, start)
        self.emit('label', None, None, end)
        self.scopes.pop()

    def stmt_Return(self, node: ASTNode):
        if node.children:
            value = self.expr(node.children[0])
            value = self.convert(value, node.children[0].type, self.current_return_type)
            self.emit('return', value)
        else:
            self.emit('return')

    # ---------- expresiones: retornan el operando que tiene el resultado ----------
    def expr(self, node: ASTNode) -> str:
        kind = node.kind
        if kind in ('Entero', 'Flotante', 'Cadena'):
            return node.value
        if kind == 'Identificador':
            return self.resolve(node.value)
        if kind == 'Asignacion':
            value = self.expr(node.children[0])
            value = self.convert(value, node.children[0].type, node.type)
            target = self.resolve(node.value)
            self.emit('=', value, None, target)
            return target
        if kind == 'OpUnaria':
            operand = self.expr(node.children[0])
            result = self.new_temp(node.type)
            self.emit('neg', operand, None, result)
            return result
        if kind == 'OpBinaria':
            return self.binary(node)
        if kind == 'Llamada':
            return self.call(node, want_result=True)
        raise NotImplementedError(f"TODO: expr {kind}")

    def binary(self, node: ASTNode) -> str:
        """Si un operando es float y el otro int, el int se convierte antes de operar."""
        left_node, right_node = node.children
        left = self.expr(left_node)
        right = self.expr(right_node)
        operand_type = 'float' if 'float' in (left_node.type, right_node.type) else left_node.type
        left = self.convert(left, left_node.type, operand_type)
        right = self.convert(right, right_node.type, operand_type)
        result = self.new_temp(node.type)
        self.emit(node.value, left, right, result)
        return result

    def call(self, node: ASTNode, want_result: bool) -> Optional[str]:
        function = self.functions.get(node.value)           # None para 'imprimir'
        param_types = [p.value.split()[0] for p in function.children[0].children] if function else []
        args = []
        for i, arg in enumerate(node.children):             # primero se evalúan TODOS los argumentos
            value = self.expr(arg)
            if i < len(param_types):
                value = self.convert(value, arg.type, param_types[i])
            args.append(value)
        for value in args:
            self.emit('param', value)
        if want_result and node.type != 'void':
            result = self.new_temp(node.type)
            self.emit('call', node.value, str(len(args)), result)
            return result
        self.emit('call', node.value, str(len(args)))
        return None


def format_code(code: List[Quad]) -> str:
    """Código de tres direcciones numerado; el cuerpo de las funciones va con sangría."""
    lines, inside = [], False
    for i, q in enumerate(code):
        if q.op == 'func':
            inside = True
        indent = "" if q.op in ('func', 'end_func', 'label') or not inside else "    "
        lines.append(f"{i:>4}: {indent}{q}")
        if q.op == 'end_func':
            inside = False
    return "\n".join(lines)


def format_quads(code: List[Quad]) -> str:
    """Tabla de cuádruplos: # | op | arg1 | arg2 | resultado."""
    rows = [(str(i), q.op, q.arg1 or "", q.arg2 or "", q.result or "") for i, q in enumerate(code)]
    headers = ("#", "op", "arg1", "arg2", "resultado")
    widths = [max([len(h)] + [len(r[c]) for r in rows]) for c, h in enumerate(headers)]
    fmt = lambda r: " | ".join(v.ljust(w) for v, w in zip(r, widths)).rstrip()
    return "\n".join([fmt(headers), "-+-".join("-" * w for w in widths)] + [fmt(r) for r in rows])
