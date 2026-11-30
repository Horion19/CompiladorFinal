.data
.align 3
g_x: .space 8
.align 3
g_y: .space 8
.align 3
g_s: .space 8
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
.align 3
dbl1: .double 2.5
str1: .asciiz "hola\n"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # x = 10
    addi $sp, $sp, -24   # temporales del codigo global
    li $t0, 10
    la $t9, g_x
    sw $t0, 0($t9)
    # y = 2.5
    la $t9, dbl1
    l.d $f0, 0($t9)
    la $t9, g_y
    s.d $f0, 0($t9)
    # s = "hola\n"
    la $t0, str1
    la $t9, g_s
    sw $t0, 0($t9)
    # t1 = x + 1
    la $t9, g_x
    lw $t0, 0($t9)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -8($fp)
    # t2 = (float) 2
    li $t0, 2
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -16($fp)
    # t3 = y * t2
    la $t9, g_y
    l.d $f2, 0($t9)
    l.d $f4, -16($fp)
    mul.d $f2, $f2, $f4
    s.d $f2, -24($fp)
    # param t1
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    # param t3
    addi $sp, $sp, -8
    l.d $f0, -24($fp)
    s.d $f0, 0($sp)
    # param s
    addi $sp, $sp, -8
    la $t9, g_s
    lw $t0, 0($t9)
    sw $t0, 0($sp)
    # call imprimir, 3
    lw $a0, 16($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 8($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 24           # saca los argumentos
    # halt
    li $v0, 10
    syscall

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
