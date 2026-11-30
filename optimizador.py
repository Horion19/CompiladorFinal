"""
MÓDULO: optimizador.py  (extra opcional, se activa con --optimizar)

Optimiza la lista de cuádruplos antes de generar MIPS:
  1. Plegado de constantes:  t1 = 2 * 3  ->  t1 = 6   (y propaga el valor a quien lo use)
     Nunca pliega una división entre cero: ese error debe ocurrir al ejecutar.
  2. Condiciones constantes: if_false 1 goto L se elimina; if_false 0 goto L pasa a goto L.
  3. Peephole:  t5 = call f, 1 ; x = t5  ->  x = call f, 1   (elimina copias con temporales)
  4. Código muerto: temporales nunca usados, código tras goto/return, saltos al label
     siguiente y labels sin referencias.
Se repite hasta que ya no hay cambios.
"""

import re
from typing import List

from intermedio import Quad, BINARY_OPS

NUMBER = re.compile(r'-?\d+(\.\d+)?')
SUBSTITUTABLE = BINARY_OPS | {'neg', 'itof', '=', 'param', 'return', 'if_false'}
PURE = (BINARY_OPS - {'/'}) | {'neg', 'itof', '='}      # '/' puede fallar: no se elimina
PRODUCERS = BINARY_OPS | {'neg', 'itof', '=', 'call'}


def is_temp(name) -> bool:
    return bool(name) and name[0] == 't' and name[1:].isdigit()


def is_number(op) -> bool:
    return op is not None and NUMBER.fullmatch(op) is not None


def to_int32(v: int) -> int:
    return (v + 2 ** 31) % 2 ** 32 - 2 ** 31


def number(op: str):
    return float(op) if '.' in op else int(op)


def fmt(value):
    """Texto del literal, o None si no se puede escribir de forma segura."""
    if isinstance(value, float):
        text = repr(value)
        return text if re.fullmatch(r'-?\d+\.\d+', text) else None
    return str(to_int32(value))


def compute(op: str, a: str, b: str):
    """Resultado de operar dos literales numéricos del mismo tipo (None si no se debe plegar)."""
    if ('.' in a) != ('.' in b):
        return None
    x, y = number(a), number(b)
    if op == '/':
        if y == 0:
            return None                                  # el error de división se deja al runtime
        if isinstance(x, int):
            q = abs(x) // abs(y)
            return fmt(-q if (x < 0) != (y < 0) else q)
        return fmt(x / y)
    if op in ('<', '>', '<=', '>=', '==', '!='):
        return str(int({'<': x < y, '>': x > y, '<=': x <= y, '>=': x >= y,
                        '==': x == y, '!=': x != y}[op]))
    return fmt({'+': x + y, '-': x - y, '*': x * y}[op])


def fold(code: List[Quad]) -> List[Quad]:
    """Plegado de constantes y de condiciones. Los temporales se asignan una sola vez."""
    const, out = {}, []
    for q in code:
        if q.op in SUBSTITUTABLE:
            a1 = const.get(q.arg1, q.arg1)
            a2 = const.get(q.arg2, q.arg2) if q.op in BINARY_OPS else q.arg2
            q = q._replace(arg1=a1, arg2=a2)
        if q.op in BINARY_OPS and is_number(q.arg1) and is_number(q.arg2):
            value = compute(q.op, q.arg1, q.arg2)
            if value is not None:
                q = Quad('=', value, None, q.result)
        elif q.op == 'neg' and is_number(q.arg1):
            value = fmt(-number(q.arg1))
            if value is not None:
                q = Quad('=', value, None, q.result)
        elif q.op == 'itof' and is_number(q.arg1) and '.' not in q.arg1:
            q = Quad('=', fmt(float(q.arg1)), None, q.result)
        if q.op == '=' and is_temp(q.result) and is_number(q.arg1):
            const[q.result] = q.arg1
        if q.op == 'if_false' and is_number(q.arg1):
            if number(q.arg1) != 0:
                continue                                 # la condición siempre se cumple
            q = Quad('goto', None, None, q.result)       # nunca se cumple: salto fijo
        out.append(q)
    return out


def use_counts(code: List[Quad]) -> dict:
    counts = {}
    for q in code:
        for arg in (q.arg1, q.arg2):
            if is_temp(arg):
                counts[arg] = counts.get(arg, 0) + 1
    return counts


def peephole(code: List[Quad]) -> List[Quad]:
    """t = <op> ... ; x = t   ->   x = <op> ...   (si t no se usa en otro lado)."""
    counts, out, i = use_counts(code), [], 0
    while i < len(code):
        q = code[i]
        nxt = code[i + 1] if i + 1 < len(code) else None
        if (nxt is not None and q.op in PRODUCERS and is_temp(q.result) and nxt.op == '='
                and nxt.arg1 == q.result and counts.get(q.result) == 1):
            out.append(q._replace(result=nxt.result))
            i += 2
        else:
            out.append(q)
            i += 1
    return out


def remove_dead_temps(code: List[Quad]) -> List[Quad]:
    counts = use_counts(code)
    return [q for q in code if not (q.op in PURE and is_temp(q.result) and counts.get(q.result, 0) == 0)]


def remove_dead_code(code: List[Quad]) -> List[Quad]:
    out, dead = [], False
    for q in code:
        if q.op in ('label', 'func', 'end_func'):
            dead = False
        if not dead:
            out.append(q)
        if q.op in ('goto', 'return'):
            dead = True
    # goto L inmediatamente antes de L:
    out = [q for i, q in enumerate(out)
           if not (q.op == 'goto' and i + 1 < len(out) and out[i + 1].op == 'label'
                   and out[i + 1].result == q.result)]
    used = {q.result for q in out if q.op in ('goto', 'if_false')}
    return [q for q in out if not (q.op == 'label' and q.result not in used)]


def optimize(code: List[Quad]) -> List[Quad]:
    while True:
        new = remove_dead_code(remove_dead_temps(peephole(fold(code))))
        if new == code:
            return new
        code = new
