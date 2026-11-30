# Gramática del lenguaje (EBNF)

```
programa      := { elemento }
elemento      := funcion | sentencia
funcion       := tipo ID '(' [ parametros ] ')' bloque
parametros    := tipo ID { ',' tipo ID }
tipo          := 'int' | 'float' | 'string' | 'void'
sentencia     := declaracion | bloque | if | while | for | return | expr ';' | ';'
declaracion   := tipo variable { ',' variable } ';'
variable      := ID [ '=' expr ]
bloque        := '{' { sentencia | funcion } '}'      (funciones solo a nivel global)
if            := 'if' '(' expr ')' sentencia [ 'else' sentencia ]
while         := 'while' '(' expr ')' sentencia
for           := 'for' '(' [declaracion | expr ';' | ';'] [expr] ';' [expr] ')' sentencia
return        := 'return' [ expr ] ';'
expr          := ID '=' expr | igualdad
igualdad      := relacional { ('==' | '!=') relacional }
relacional    := suma { ('<' | '>' | '<=' | '>=') suma }
suma          := term { ('+' | '-') term }
term          := unario { ('*' | '/') unario }
unario        := '-' unario | primario
primario      := INT | FLOAT | STRING | ID | ID '(' [ expr { ',' expr } ] ')' | '(' expr ')'
```

Comentarios: `// línea` y `/* bloque */`. Predefinida: `imprimir(...)`.
No existen `%`, `&&`, `||`, `!` (error léxico). Única conversión implícita: int → float.
