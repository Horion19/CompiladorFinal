.data
.align 3
g_total: .space 8
.align 3
g_i: .space 8
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
str1: .asciiz "total:"
__noret_doble: .asciiz "[ERROR DE EJECUCION] La funcion 'doble' termino sin retornar un valor"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # total = 0
    addi $sp, $sp, -32   # temporales del codigo global
    li $t0, 0
    la $t9, g_total
    sw $t0, 0($t9)
    # i = 1
    li $t0, 1
    la $t9, g_i
    sw $t0, 0($t9)
    # L1:
L1:
    # t1 = i <= 5
    la $t9, g_i
    lw $t0, 0($t9)
    li $t1, 5
    sle $t0, $t0, $t1
    sw $t0, -8($fp)
    # if_false t1 goto L2
    lw $t0, -8($fp)
    beq $t0, $zero, L2
    # t2 = total + i
    la $t9, g_total
    lw $t0, 0($t9)
    la $t9, g_i
    lw $t1, 0($t9)
    add $t0, $t0, $t1
    sw $t0, -16($fp)
    # total = t2
    lw $t0, -16($fp)
    la $t9, g_total
    sw $t0, 0($t9)
    # t3 = i + 1
    la $t9, g_i
    lw $t0, 0($t9)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -24($fp)
    # i = t3
    lw $t0, -24($fp)
    la $t9, g_i
    sw $t0, 0($t9)
    # goto L1
    j L1
    # L2:
L2:
    # param "total:"
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param total
    addi $sp, $sp, -8
    la $t9, g_total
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
    # param total
    addi $sp, $sp, -8
    la $t9, g_total
    lw $t0, 0($t9)
    sw $t0, 0($sp)
    # t4 = call doble, 1
    jal f_doble
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -32($fp)
    # param t4
    addi $sp, $sp, -8
    lw $t0, -32($fp)
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # halt
    li $v0, 10
    syscall
    # func doble(n):
f_doble:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -8
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t5 = n * 2
    lw $t0, 16($fp)
    li $t1, 2
    mul $t0, $t0, $t1
    sw $t0, -8($fp)
    # return t5
    lw $v0, -8($fp)
    j f_doble_ret
    # end_func
    la $a0, __noret_doble
    j __error
f_doble_ret:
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
