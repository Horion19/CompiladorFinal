.data
.align 3
g_x: .space 8
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
str1: .asciiz "global x ="
str2: .asciiz "x ="
str3: .asciiz "interno x ="
str4: .asciiz "mas interno x ="
.align 3
dbl1: .double 2.5
str5: .asciiz "float x ="
str6: .asciiz "t1 ="
str7: .asciiz "i ="
__noret_main: .asciiz "[ERROR DE EJECUCION] La funcion 'main' termino sin retornar un valor"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # x = 1
    li $t0, 1
    la $t9, g_x
    sw $t0, 0($t9)
    # call main, 0
    jal f_main
    # halt
    li $v0, 10
    syscall
    # func mostrar():
f_mostrar:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # param "global x ="
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param x
    addi $sp, $sp, -8
    la $t9, g_x
    lw $t0, 0($t9)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # end_func
f_mostrar_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func main():
f_main:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -88
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # param "x ="
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    # param x
    addi $sp, $sp, -8
    la $t9, g_x
    lw $t0, 0($t9)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # x.1 = 2
    li $t0, 2
    sw $t0, -8($fp)
    # param "interno x ="
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param x.1
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # x.2 = 3
    li $t0, 3
    sw $t0, -16($fp)
    # param "mas interno x ="
    addi $sp, $sp, -8
    la $t0, str4
    sw $t0, 0($sp)
    # param x.2
    addi $sp, $sp, -8
    lw $t0, -16($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # param "interno x ="
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param x.1
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # x.3 = 2.5
    la $t9, dbl1
    l.d $f0, 0($t9)
    s.d $f0, -24($fp)
    # param "float x ="
    addi $sp, $sp, -8
    la $t0, str5
    sw $t0, 0($sp)
    # param x.3
    addi $sp, $sp, -8
    l.d $f0, -24($fp)
    s.d $f0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 0($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t1 = x + 10
    la $t9, g_x
    lw $t0, 0($t9)
    li $t1, 10
    add $t0, $t0, $t1
    sw $t0, -32($fp)
    # x = t1
    lw $t0, -32($fp)
    la $t9, g_x
    sw $t0, 0($t9)
    # call mostrar, 0
    jal f_mostrar
    # i = 0
    li $t0, 0
    sw $t0, -40($fp)
    # L1:
L1:
    # t2 = i < 2
    lw $t0, -40($fp)
    li $t1, 2
    slt $t0, $t0, $t1
    sw $t0, -48($fp)
    # if_false t2 goto L2
    lw $t0, -48($fp)
    beq $t0, $zero, L2
    # t1.1 = i
    lw $t0, -40($fp)
    sw $t0, -56($fp)
    # param "t1 ="
    addi $sp, $sp, -8
    la $t0, str6
    sw $t0, 0($sp)
    # param t1.1
    addi $sp, $sp, -8
    lw $t0, -56($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t3 = i + 1
    lw $t0, -40($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -64($fp)
    # i = t3
    lw $t0, -64($fp)
    sw $t0, -40($fp)
    # goto L1
    j L1
    # L2:
L2:
    # i.1 = 5
    li $t0, 5
    sw $t0, -72($fp)
    # L3:
L3:
    # t4 = i.1 < 7
    lw $t0, -72($fp)
    li $t1, 7
    slt $t0, $t0, $t1
    sw $t0, -80($fp)
    # if_false t4 goto L4
    lw $t0, -80($fp)
    beq $t0, $zero, L4
    # param "i ="
    addi $sp, $sp, -8
    la $t0, str7
    sw $t0, 0($sp)
    # param i.1
    addi $sp, $sp, -8
    lw $t0, -72($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t5 = i.1 + 1
    lw $t0, -72($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -88($fp)
    # i.1 = t5
    lw $t0, -88($fp)
    sw $t0, -72($fp)
    # goto L3
    j L3
    # L4:
L4:
    # return 0
    li $v0, 0
    j f_main_ret
    # end_func
    la $a0, __noret_main
    j __error
f_main_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra

# ======================= RUNTIME =======================
# __concat: $a0 = s1, $a1 = s2  ->  $v0 = nueva cadena s1 + s2 (memoria con sbrk)
__concat:
    move $t4, $a0
    move $t5, $a1
    li $t6, 0
    move $t0, $t4
__cc_len1:
    lb $t1, 0($t0)
    beqz $t1, __cc_len2s
    addi $t6, $t6, 1
    addi $t0, $t0, 1
    j __cc_len1
__cc_len2s:
    move $t0, $t5
__cc_len2:
    lb $t1, 0($t0)
    beqz $t1, __cc_alloc
    addi $t6, $t6, 1
    addi $t0, $t0, 1
    j __cc_len2
__cc_alloc:
    addi $a0, $t6, 1
    li $v0, 9
    syscall
    move $t7, $v0
    move $t0, $v0
__cc_cp1:
    lb $t1, 0($t4)
    beqz $t1, __cc_cp2
    sb $t1, 0($t0)
    addi $t0, $t0, 1
    addi $t4, $t4, 1
    j __cc_cp1
__cc_cp2:
    lb $t1, 0($t5)
    sb $t1, 0($t0)
    beqz $t1, __cc_done
    addi $t0, $t0, 1
    addi $t5, $t5, 1
    j __cc_cp2
__cc_done:
    move $v0, $t7
    jr $ra

# __strequal: $a0, $a1  ->  $v0 = 1 si son iguales, 0 si no
__strequal:
    lb $t0, 0($a0)
    lb $t1, 0($a1)
    bne $t0, $t1, __se_no
    beqz $t0, __se_yes
    addi $a0, $a0, 1
    addi $a1, $a1, 1
    j __strequal
__se_yes:
    li $v0, 1
    jr $ra
__se_no:
    li $v0, 0
    jr $ra

# Errores de ejecución: imprimen el mensaje y terminan el programa.
__err_div:
    la $a0, __err_div_msg
    j __error
__err_stack:
    la $a0, __err_stack_msg
    j __error
__error:
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $v0, 10
    syscall
