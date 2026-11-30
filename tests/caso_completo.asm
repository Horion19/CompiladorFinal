.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
__noret_mcd: .asciiz "[ERROR DE EJECUCION] La funcion 'mcd' termino sin retornar un valor"
__noret_potencia: .asciiz "[ERROR DE EJECUCION] La funcion 'potencia' termino sin retornar un valor"
__noret_contarPares: .asciiz "[ERROR DE EJECUCION] La funcion 'contarPares' termino sin retornar un valor"
str1: .asciiz "mcd(48, 18) ="
str2: .asciiz "2^10 ="
str3: .asciiz "pares hasta 20:"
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
    # func mcd(a, b):
f_mcd:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -40
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t1 = b == 0
    lw $t0, 16($fp)
    li $t1, 0
    seq $t0, $t0, $t1
    sw $t0, -8($fp)
    # if_false t1 goto L1
    lw $t0, -8($fp)
    beq $t0, $zero, L1
    # return a
    lw $v0, 24($fp)
    j f_mcd_ret
    # L1:
L1:
    # t2 = a / b
    lw $t0, 24($fp)
    lw $t1, 16($fp)
    beq $t1, $zero, __err_div  # division entre cero
    div $t0, $t1
    mflo $t0
    sw $t0, -16($fp)
    # t3 = t2 * b
    lw $t0, -16($fp)
    lw $t1, 16($fp)
    mul $t0, $t0, $t1
    sw $t0, -24($fp)
    # t4 = a - t3
    lw $t0, 24($fp)
    lw $t1, -24($fp)
    sub $t0, $t0, $t1
    sw $t0, -32($fp)
    # param b
    addi $sp, $sp, -8
    lw $t0, 16($fp)
    sw $t0, 0($sp)
    # param t4
    addi $sp, $sp, -8
    lw $t0, -32($fp)
    sw $t0, 0($sp)
    # t5 = call mcd, 2
    jal f_mcd
    addi $sp, $sp, 16           # saca los argumentos
    sw $v0, -40($fp)
    # return t5
    lw $v0, -40($fp)
    j f_mcd_ret
    # end_func
    la $a0, __noret_mcd
    j __error
f_mcd_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func potencia(base, exp):
f_potencia:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -40
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # r = 1
    li $t0, 1
    sw $t0, -8($fp)
    # i = 0
    li $t0, 0
    sw $t0, -16($fp)
    # L2:
L2:
    # t6 = i < exp
    lw $t0, -16($fp)
    lw $t1, 16($fp)
    slt $t0, $t0, $t1
    sw $t0, -24($fp)
    # if_false t6 goto L3
    lw $t0, -24($fp)
    beq $t0, $zero, L3
    # t7 = r * base
    lw $t0, -8($fp)
    lw $t1, 24($fp)
    mul $t0, $t0, $t1
    sw $t0, -32($fp)
    # r = t7
    lw $t0, -32($fp)
    sw $t0, -8($fp)
    # t8 = i + 1
    lw $t0, -16($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -40($fp)
    # i = t8
    lw $t0, -40($fp)
    sw $t0, -16($fp)
    # goto L2
    j L2
    # L3:
L3:
    # return r
    lw $v0, -8($fp)
    j f_potencia_ret
    # end_func
    la $a0, __noret_potencia
    j __error
f_potencia_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func contarPares(limite):
f_contarPares:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -72
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # n = 0
    li $t0, 0
    sw $t0, -8($fp)
    # k = 1
    li $t0, 1
    sw $t0, -16($fp)
    # L4:
L4:
    # t9 = k <= limite
    lw $t0, -16($fp)
    lw $t1, 16($fp)
    sle $t0, $t0, $t1
    sw $t0, -24($fp)
    # if_false t9 goto L5
    lw $t0, -24($fp)
    beq $t0, $zero, L5
    # t10 = k / 2
    lw $t0, -16($fp)
    li $t1, 2
    beq $t1, $zero, __err_div  # division entre cero
    div $t0, $t1
    mflo $t0
    sw $t0, -32($fp)
    # t11 = t10 * 2
    lw $t0, -32($fp)
    li $t1, 2
    mul $t0, $t0, $t1
    sw $t0, -40($fp)
    # t12 = k - t11
    lw $t0, -16($fp)
    lw $t1, -40($fp)
    sub $t0, $t0, $t1
    sw $t0, -48($fp)
    # t13 = t12 == 0
    lw $t0, -48($fp)
    li $t1, 0
    seq $t0, $t0, $t1
    sw $t0, -56($fp)
    # if_false t13 goto L6
    lw $t0, -56($fp)
    beq $t0, $zero, L6
    # t14 = n + 1
    lw $t0, -8($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -64($fp)
    # n = t14
    lw $t0, -64($fp)
    sw $t0, -8($fp)
    # L6:
L6:
    # t15 = k + 1
    lw $t0, -16($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -72($fp)
    # k = t15
    lw $t0, -72($fp)
    sw $t0, -16($fp)
    # goto L4
    j L4
    # L5:
L5:
    # return n
    lw $v0, -8($fp)
    j f_contarPares_ret
    # end_func
    la $a0, __noret_contarPares
    j __error
f_contarPares_ret:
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
    addi $sp, $sp, -24
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # param 48
    addi $sp, $sp, -8
    li $t0, 48
    sw $t0, 0($sp)
    # param 18
    addi $sp, $sp, -8
    li $t0, 18
    sw $t0, 0($sp)
    # t16 = call mcd, 2
    jal f_mcd
    addi $sp, $sp, 16           # saca los argumentos
    sw $v0, -8($fp)
    # param "mcd(48, 18) ="
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param t16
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
    # param 2
    addi $sp, $sp, -8
    li $t0, 2
    sw $t0, 0($sp)
    # param 10
    addi $sp, $sp, -8
    li $t0, 10
    sw $t0, 0($sp)
    # t17 = call potencia, 2
    jal f_potencia
    addi $sp, $sp, 16           # saca los argumentos
    sw $v0, -16($fp)
    # param "2^10 ="
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    # param t17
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
    # param 20
    addi $sp, $sp, -8
    li $t0, 20
    sw $t0, 0($sp)
    # t18 = call contarPares, 1
    jal f_contarPares
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -24($fp)
    # param "pares hasta 20:"
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param t18
    addi $sp, $sp, -8
    lw $t0, -24($fp)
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
