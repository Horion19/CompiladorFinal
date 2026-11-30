.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
.align 3
dbl1: .double 1.5
str1: .asciiz "siempre"
str2: .asciiz "nunca"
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
    # func main():
f_main:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -120
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t1 = 2 * 3
    li $t0, 2
    li $t1, 3
    mul $t0, $t0, $t1
    sw $t0, -8($fp)
    # t2 = t1 + 4
    lw $t0, -8($fp)
    li $t1, 4
    add $t0, $t0, $t1
    sw $t0, -16($fp)
    # a = t2
    lw $t0, -16($fp)
    sw $t0, -24($fp)
    # t3 = (float) 2
    li $t0, 2
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -32($fp)
    # t4 = 1.5 * t3
    la $t9, dbl1
    l.d $f2, 0($t9)
    l.d $f4, -32($fp)
    mul.d $f2, $f2, $f4
    s.d $f2, -40($fp)
    # f = t4
    l.d $f0, -40($fp)
    s.d $f0, -48($fp)
    # x = a
    lw $t0, -24($fp)
    sw $t0, -56($fp)
    # t5 = x + 1
    lw $t0, -56($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -64($fp)
    # x = t5
    lw $t0, -64($fp)
    sw $t0, -56($fp)
    # t6 = 1 < 2
    li $t0, 1
    li $t1, 2
    slt $t0, $t0, $t1
    sw $t0, -72($fp)
    # if_false t6 goto L1
    lw $t0, -72($fp)
    beq $t0, $zero, L1
    # param "siempre"
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param a
    addi $sp, $sp, -8
    lw $t0, -24($fp)
    sw $t0, 0($sp)
    # param f
    addi $sp, $sp, -8
    l.d $f0, -48($fp)
    s.d $f0, 0($sp)
    # param x
    addi $sp, $sp, -8
    lw $t0, -56($fp)
    sw $t0, 0($sp)
    # call imprimir, 4
    lw $a0, 24($sp)
    li $v0, 4                  # print_string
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
    l.d $f12, 8($sp)
    li $v0, 3                  # print_double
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
    addi $sp, $sp, 32           # saca los argumentos
    # L1:
L1:
    # t7 = 5 == 6
    li $t0, 5
    li $t1, 6
    seq $t0, $t0, $t1
    sw $t0, -80($fp)
    # if_false t7 goto L2
    lw $t0, -80($fp)
    beq $t0, $zero, L2
    # param "nunca"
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
    # L2:
L2:
    # t8 = 3 - 8
    li $t0, 3
    li $t1, 8
    sub $t0, $t0, $t1
    sw $t0, -88($fp)
    # t9 = -t8
    lw $t0, -88($fp)
    neg $t0, $t0
    sw $t0, -96($fp)
    # t10 = 7 / 2
    li $t0, 7
    li $t1, 2
    beq $t1, $zero, __err_div  # division entre cero
    div $t0, $t1
    mflo $t0
    sw $t0, -104($fp)
    # t11 = 5 - 5
    li $t0, 5
    li $t1, 5
    sub $t0, $t0, $t1
    sw $t0, -112($fp)
    # t12 = 10 / t11
    li $t0, 10
    lw $t1, -112($fp)
    beq $t1, $zero, __err_div  # division entre cero
    div $t0, $t1
    mflo $t0
    sw $t0, -120($fp)
    # param t9
    addi $sp, $sp, -8
    lw $t0, -96($fp)
    sw $t0, 0($sp)
    # param t10
    addi $sp, $sp, -8
    lw $t0, -104($fp)
    sw $t0, 0($sp)
    # param t12
    addi $sp, $sp, -8
    lw $t0, -120($fp)
    sw $t0, 0($sp)
    # call imprimir, 3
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
    addi $sp, $sp, 24           # saca los argumentos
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
