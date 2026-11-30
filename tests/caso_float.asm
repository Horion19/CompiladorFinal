.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
__noret_promedio: .asciiz "[ERROR DE EJECUCION] La funcion 'promedio' termino sin retornar un valor"
.align 3
dbl1: .double 7.5
.align 3
dbl2: .double 9.25
str1: .asciiz "Promedio:"
.align 3
dbl3: .double 5.5
.align 3
dbl4: .double 2.5
.align 3
dbl5: .double 0.0
str2: .asciiz "y no es cero"
str3: .asciiz "y vale cero"
__noret_main: .asciiz "[ERROR DE EJECUCION] La funcion 'main' termino sin retornar un valor"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # call main, 0
    jal f_main
    # halt
    li $v0, 10
    syscall
    # func promedio(a, b, c):
f_promedio:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -32
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t1 = a + b
    l.d $f2, 32($fp)
    l.d $f4, 24($fp)
    add.d $f2, $f2, $f4
    s.d $f2, -8($fp)
    # t2 = t1 + c
    l.d $f2, -8($fp)
    l.d $f4, 16($fp)
    add.d $f2, $f2, $f4
    s.d $f2, -16($fp)
    # t3 = (float) 3
    li $t0, 3
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -24($fp)
    # t4 = t2 / t3
    l.d $f2, -16($fp)
    l.d $f4, -24($fp)
    mtc1 $zero, $f6
    mtc1 $zero, $f7
    c.eq.d $f4, $f6
    bc1t __err_div            # division entre cero
    div.d $f2, $f2, $f4
    s.d $f2, -32($fp)
    # return t4
    l.d $f0, -32($fp)
    j f_promedio_ret
    # end_func
    la $a0, __noret_promedio
    j __error
f_promedio_ret:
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
    addi $sp, $sp, -112
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t5 = (float) 8
    li $t0, 8
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -8($fp)
    # param 7.5
    addi $sp, $sp, -8
    la $t9, dbl1
    l.d $f0, 0($t9)
    s.d $f0, 0($sp)
    # param t5
    addi $sp, $sp, -8
    l.d $f0, -8($fp)
    s.d $f0, 0($sp)
    # param 9.25
    addi $sp, $sp, -8
    la $t9, dbl2
    l.d $f0, 0($t9)
    s.d $f0, 0($sp)
    # t6 = call promedio, 3
    jal f_promedio
    addi $sp, $sp, 24           # saca los argumentos
    s.d $f0, -16($fp)
    # p = t6
    l.d $f0, -16($fp)
    s.d $f0, -24($fp)
    # param "Promedio:"
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param p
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
    # t7 = (float) 10
    li $t0, 10
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -32($fp)
    # x = t7
    l.d $f0, -32($fp)
    s.d $f0, -40($fp)
    # t8 = (float) 4
    li $t0, 4
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -48($fp)
    # t9 = x / t8
    l.d $f2, -40($fp)
    l.d $f4, -48($fp)
    mtc1 $zero, $f6
    mtc1 $zero, $f7
    c.eq.d $f4, $f6
    bc1t __err_div            # division entre cero
    div.d $f2, $f2, $f4
    s.d $f2, -56($fp)
    # t10 = -x
    l.d $f0, -40($fp)
    neg.d $f0, $f0
    s.d $f0, -64($fp)
    # t11 = x > 5.5
    l.d $f2, -40($fp)
    la $t9, dbl3
    l.d $f4, 0($t9)
    li $t0, 1
    c.lt.d $f4, $f2
    bc1t __cmp1
    li $t0, 0
__cmp1:
    sw $t0, -72($fp)
    # t12 = (float) 10
    li $t0, 10
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -80($fp)
    # t13 = x == t12
    l.d $f2, -40($fp)
    l.d $f4, -80($fp)
    li $t0, 1
    c.eq.d $f2, $f4
    bc1t __cmp2
    li $t0, 0
__cmp2:
    sw $t0, -88($fp)
    # t14 = (float) 3
    li $t0, 3
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -96($fp)
    # t15 = t14 < 2.5
    l.d $f2, -96($fp)
    la $t9, dbl4
    l.d $f4, 0($t9)
    li $t0, 1
    c.lt.d $f2, $f4
    bc1t __cmp3
    li $t0, 0
__cmp3:
    sw $t0, -104($fp)
    # param t9
    addi $sp, $sp, -8
    l.d $f0, -56($fp)
    s.d $f0, 0($sp)
    # param t10
    addi $sp, $sp, -8
    l.d $f0, -64($fp)
    s.d $f0, 0($sp)
    # param t11
    addi $sp, $sp, -8
    lw $t0, -72($fp)
    sw $t0, 0($sp)
    # param t13
    addi $sp, $sp, -8
    lw $t0, -88($fp)
    sw $t0, 0($sp)
    # param t15
    addi $sp, $sp, -8
    lw $t0, -104($fp)
    sw $t0, 0($sp)
    # call imprimir, 5
    l.d $f12, 32($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 24($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 16($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 8($sp)
    li $v0, 1                  # print_int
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
    addi $sp, $sp, 40           # saca los argumentos
    # y = 0.0
    la $t9, dbl5
    l.d $f0, 0($t9)
    s.d $f0, -112($fp)
    # if_false y goto L1
    l.d $f0, -112($fp)
    mtc1 $zero, $f2
    mtc1 $zero, $f3
    c.eq.d $f0, $f2
    bc1t L1
    # param "y no es cero"
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # goto L2
    j L2
    # L1:
L1:
    # param "y vale cero"
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # L2:
L2:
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
