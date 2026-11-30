# Compilador en Python → MIPS (MARS 4.5)

Fuente `.txt` → léxico → sintáctico → semántico → código intermedio (cuádruplos) → MIPS32.
Solo Python 3 (sin librerías de parsing). Gramática: `GRAMATICA.md`.

## Uso
```
python main.py programa.txt [--tokens] [--ast] [--cuadruplos] [--asm]
java -jar Mars4_5.jar nc programa.asm        # o MARS gráfico: File > Open, Assemble (F3), Run (F5)
python pruebas.py [Mars4_5.jar]              # pruebas automáticas
```
- `--optimizar` (extra): plegado de constantes, peephole y código muerto (`optimizador.py`); nunca pliega una división entre cero.
- `--tokens` tokens · `--ast` AST, AST decorado (tipos) y tabla de símbolos · `--cuadruplos` código intermedio y tabla · `--asm` MIPS.
- Genera `programa.asm` junto al fuente. Si una fase falla, reporta todos sus errores (`[ERROR LEXICO|SINTACTICO|SEMANTICO] Línea L, columna C: ...`) y no sigue. Nunca muestra tracebacks.
- Errores de ejecución (en MARS): división entre cero, más de 1000 llamadas anidadas, `main` que termina sin `return`.

## Lenguaje
Tipos `int float string void`; funciones (`main` opcional), `if/else`, `while`, `for`, `return`, bloques con ámbito, `imprimir(...)`; operadores `+ - * /`, `== != < > <= >=`, `-` unario, asignación como expresión.

## Fases
1. **lexer.py**: regex maestra → `Token(tipo, valor, línea, columna)`; acumula errores (carácter inválido, cadena sin cerrar, número mal formado, escape inválido, comentario sin cerrar).
2. **sintactico.py**: descenso recursivo → AST; recuperación en modo pánico (sincroniza en `;` / `}`).
3. **semantico.py**: visitor + tabla de símbolos con ámbitos; guarda el tipo en cada nodo (AST decorado). Verifica: variable no declarada, redeclaración, tipos en asignación/operadores, llamadas (existencia, aridad, tipos), `return` (fuera de función, tipo, void, y función no-void sin `return` en todos sus caminos; `main` exenta), condición numérica, uso de void como valor, entero fuera de 32 bits.
4. **intermedio.py**: código de tres direcciones; `itof` para int→float.
5. **mips.py**: todo variable/temporal en memoria (8 bytes); globales `g_nombre` en `.data`; runtime con `__concat`, `__strequal` y chequeos de ejecución.

## Código intermedio anotado (`tests/caso_valido.txt`)
```
 2: func suma3(a, b, c):     # inicio de función con sus parámetros
 3:     t1 = a + b           # temporal t1
 4:     t2 = t1 + c
 5:     return t2            # devuelve en $v0
11:     t3 = call suma3, 3   # 3 args ya enviados con 'param'; resultado en t3
32:     t6 = prom >= 60      # comparación → 0/1
33:     if_false t6 goto L1  # salta al else si es falso
36:     goto L2              # fin del then
37: L1:                      # else
```

## Registro de activación (pila crece hacia abajo, cada celda 8 bytes)
```
 mayor dirección
 | param 1            |  16+8*(n-1)($fp)   (los empuja el llamador)
 | ...                |
 | param n            |  16($fp)
 | $ra guardado       |   8($fp)
 | $fp anterior       |   0($fp)   <- $fp
 | local/temp 1       |  -8($fp)
 | local/temp i       |  -8*i($fp)
 menor dirección  ($sp)
```
Parámetro k (desde 0): `16+8*(n-1-k)($fp)`; local i (desde 0): `-8*(i+1)($fp)`.
Cada llamada incrementa `__depth`; si pasa de 1000 → error de desbordamiento de pila.

## Pruebas (`tests/`)
`caso_valido` (promedio de 3 notas), `caso_recursion` (factorial/fibonacci + ciclo), `caso_error_division`; además `caso_optimizacion` (extra, usar `--optimizar`), `caso_completo/float/string/ambitos/global/sin_return/recursion_infinita` y `error_lexico/sintactico/semantico`. Los `.asm` ya están generados.
