"""
Pruebas automáticas del compilador.

Uso:
    python pruebas.py                      compila todos los casos y revisa los errores
    python pruebas.py ruta/Mars4_5.jar     además ejecuta cada .asm en MARS y compara la salida

Cada caso se corre con el main.py real (como lo haría el usuario).
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.join(RAIZ, "tests")

# ------------------------------------------------------------------------------
# Programas válidos: salida esperada en MARS (los de abajo terminan en error de ejecución)
# ------------------------------------------------------------------------------
SALIDAS = {
    "caso_valido": "Notas: 80 90 100\nPromedio: 90\nAprobado\n",
    "caso_recursion": "".join(f"factorial( {i} ) = {f}\n" for i, f in
                              [(1, 1), (2, 2), (3, 6), (4, 24), (5, 120), (6, 720)]) +
                      "".join(f"fibonacci( {i} ) = {f}\n" for i, f in
                              enumerate([0, 1, 1, 2, 3, 5, 8, 13, 21, 34])),
    "caso_completo": "mcd(48, 18) = 6\n2^10 = 1024\npares hasta 20: 10\n",
    "caso_float": "Promedio: 8.25\n2.5 -10.0 1 1 0\ny vale cero\n",
    "caso_string": "Hola Mundo!\niguales\na y b son distintas\n[]\n",
    "caso_ambitos": ("x = 1\ninterno x = 2\nmas interno x = 3\ninterno x = 2\nfloat x = 2.5\n"
                     "global x = 11\nt1 = 0\nt1 = 1\ni = 5\ni = 6\n"),
    "caso_global": "total: 15\n30\n",
    "caso_optimizacion": "siempre 10 3.0 11\n[ERROR DE EJECUCION] Division entre cero\n",
    "caso_error_division": "Antes de dividir\n[ERROR DE EJECUCION] Division entre cero\n",
    "caso_sin_return": "1\n[ERROR DE EJECUCION] La funcion 'main' termino sin retornar un valor\n",
    "caso_recursion_infinita": ("inicio\n[ERROR DE EJECUCION] Desbordamiento de pila: "
                                "mas de 1000 llamadas anidadas\n"),
}

# ------------------------------------------------------------------------------
# Programas con errores de compilación: lista de (línea, columna, fragmento del mensaje)
# ------------------------------------------------------------------------------
ERRORES = {
    "error_sin_return": ("SEMANTICO", [
        (2, 5, "debe retornar un valor de tipo 'int' en todos sus caminos"),
    ]),
    "error_lexico": ("LEXICO", [
        (1, 11, "carácter inválido '$'"),
        (2, 12, "cadena sin cerrar"),
        (3, 9, "número mal formado '12abc'"),
        (4, 11, "carácter inválido '%'"),
        (5, 1, "comentario de bloque sin cerrar"),
    ]),
    "error_sintactico": ("SINTACTICO", [
        (1, 10, "Se esperaba ';'"),
        (3, 10, "Se esperaba ')'"),
        (4, 5, "Se esperaba una expresión"),
        (6, 16, "funciones solo pueden declararse"),
        (6, 25, "lado izquierdo de la asignación"),
        (7, 1, "'void' no es válido"),
    ]),
    "error_semantico": ("SEMANTICO", [
        (2, 5, "ya fue declarada en este ámbito"),
        (4, 5, "No se puede asignar 'float' a la variable 'n'"),
        (5, 1, "'y' no está declarada"),
        (6, 16, "'+' no se puede aplicar a 'string' y 'int'"),
        (7, 9, "'suma' no está declarada"),
        (9, 1, "espera 2 argumento(s) y recibió 1"),
        (10, 5, "argumento 1 de 'dos' debe ser 'int', no 'string'"),
        (11, 12, "es void y no puede retornar un valor"),
        (12, 11, "debe retornar un valor de tipo 'int'"),
        (13, 10, "es void y no produce un valor"),
        (14, 5, "condición del 'if' debe ser numérica"),
        (16, 1, "'z' no está declarada"),
        (17, 9, "'q' no está declarada"),
        (18, 1, "'return' fuera de una función"),
    ]),
}

# ------------------------------------------------------------------------------
# Programas raros: no deben terminar con un traceback de Python (código de salida 0 o 1)
# ------------------------------------------------------------------------------
RAROS = [
    "", ";;;", "// solo un comentario", "{", "}", "int", "int x =", "int main( {",
    "(" * 300 + "1" + ")" * 300 + ";", "int x = 99999999999;", "string s = \"a\\qb\";",
    "int f() { return g(); } int g() { return 1; }", "int x = x;", "5 = 3;",
    "imprimir(10 / 0);", "int f(int n) { return f(n + 1); } imprimir(f(0));",
    "int ñ = 1;", "int x = 1 && 2;", "for (;;) { return; }", "void v() {} int y = v();",
]


def compilar(archivo, *flags):
    """Corre main.py sobre un archivo y retorna (código de salida, salida)."""
    r = subprocess.run([sys.executable, os.path.join(RAIZ, "main.py"), archivo, *flags],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    return r.returncode, r.stdout + r.stderr


def ejecutar_mars(jar, asm):
    r = subprocess.run(["java", "-jar", jar, "nc", asm], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return r.stdout.replace("\r\n", "\n")


class Resultado:
    def __init__(self):
        self.total = self.fallos = 0

    def check(self, nombre, ok, detalle=""):
        self.total += 1
        print(f"{'PASS' if ok else 'FAIL'}  {nombre}")
        if not ok:
            self.fallos += 1
            print(f"      {detalle}")


def main() -> int:
    jar = sys.argv[1] if len(sys.argv) > 1 else None
    if jar and not os.path.isfile(jar):
        print(f"No se encuentra el jar de MARS: '{jar}'\n"
              "Copie Mars45.jar a esta carpeta o pase la ruta completa entre comillas.")
        return 2
    res = Resultado()

    for nombre, esperado in SALIDAS.items():
        txt = os.path.join(TESTS, nombre + ".txt")
        codigo, salida = compilar(txt)
        res.check(f"{nombre}: compila", codigo == 0, salida)
        if jar and codigo == 0:
            obtenido = ejecutar_mars(jar, os.path.join(TESTS, nombre + ".asm"))
            # MARS agrega un salto de línea final al terminar: se ignora
            res.check(f"{nombre}: salida en MARS", obtenido.rstrip() == esperado.rstrip(),
                      f"esperado={esperado!r} obtenido={obtenido!r}")

    # Extra: con --optimizar, cada programa debe dar exactamente la misma salida
    with tempfile.TemporaryDirectory() as tmp:
        for nombre, esperado in SALIDAS.items():
            copia = os.path.join(tmp, nombre + ".txt")
            shutil.copy(os.path.join(TESTS, nombre + ".txt"), copia)
            codigo, salida = compilar(copia, "--optimizar")
            res.check(f"{nombre}: compila con --optimizar", codigo == 0, salida)
            if jar and codigo == 0:
                obtenido = ejecutar_mars(jar, copia[:-4] + ".asm")
                res.check(f"{nombre}: salida optimizada en MARS",
                          obtenido.rstrip() == esperado.rstrip(), f"obtenido={obtenido!r}")

    for nombre, (tipo, esperados) in ERRORES.items():
        codigo, salida = compilar(os.path.join(TESTS, nombre + ".txt"))
        obtenidos = re.findall(rf"\[ERROR {tipo}\] Línea (\d+), columna (\d+): (.*)", salida)
        ok = (codigo == 1 and len(obtenidos) == len(esperados) and
              all((int(l), int(c)) == (el, ec) and frag in msg
                  for (l, c, msg), (el, ec, frag) in zip(obtenidos, esperados)))
        res.check(f"{nombre}: reporta los {len(esperados)} errores", ok, salida)

    with tempfile.TemporaryDirectory() as tmp:
        for i, fuente in enumerate(RAROS):
            archivo = os.path.join(tmp, f"raro{i}.txt")
            with open(archivo, "w", encoding="utf-8") as f:
                f.write(fuente)
            codigo, salida = compilar(archivo)
            res.check(f"programa raro {i}: sin traceback",
                      codigo in (0, 1) and "Traceback" not in salida and "INTERNO" not in salida,
                      f"codigo={codigo} salida={salida[:200]!r}")

    if not jar:
        print("\n(MARS no indicado: no se ejecutaron los .asm. Use: python pruebas.py Mars4_5.jar)")
    print(f"\n{res.total - res.fallos}/{res.total} pruebas correctas")
    return 1 if res.fallos else 0


if __name__ == "__main__":
    sys.exit(main())
