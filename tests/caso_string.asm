.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
str1: .asciiz "Hola"
str2: .asciiz "Mundo"
str3: .asciiz " "
str4: .asciiz "!"
str5: .asciiz "iguales"
str6: .asciiz "distintas"
str7: .asciiz "a y b son distintas"
str8: .asciiz ""
str9: .asciiz "["
str10: .asciiz "]"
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
    addi $sp, $sp, -88
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # a = "Hola"
    la $t0, str1
    sw $t0, -8($fp)
    # b = "Mundo"
    la $t0, str2
    sw $t0, -16($fp)
    # t1 = a + " "
    lw $a0, -8($fp)
    la $a1, str3
    jal __concat
    sw $v0, -24($fp)
    # t2 = t1 + b
    lw $a0, -24($fp)
    lw $a1, -16($fp)
    jal __concat
    sw $v0, -32($fp)
    # t3 = t2 + "!"
    lw $a0, -32($fp)
    la $a1, str4
    jal __concat
    sw $v0, -40($fp)
    # c = t3
    lw $t0, -40($fp)
    sw $t0, -48($fp)
    # param c
    addi $sp, $sp, -8
    lw $t0, -48($fp)
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # t4 = a == "Hola"
    lw $a0, -8($fp)
    la $a1, str1
    jal __strequal
    sw $v0, -56($fp)
    # if_false t4 goto L1
    lw $t0, -56($fp)
    beq $t0, $zero, L1
    # param "iguales"
    addi $sp, $sp, -8
    la $t0, str5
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
    # param "distintas"
    addi $sp, $sp, -8
    la $t0, str6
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
    # t5 = a != b
    lw $a0, -8($fp)
    lw $a1, -16($fp)
    jal __strequal
    xori $v0, $v0, 1
    sw $v0, -64($fp)
    # if_false t5 goto L3
    lw $t0, -64($fp)
    beq $t0, $zero, L3
    # param "a y b son distintas"
    addi $sp, $sp, -8
    la $t0, str7
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # L3:
L3:
    # vacia = ""
    la $t0, str8
    sw $t0, -72($fp)
    # t6 = "[" + vacia
    la $a0, str9
    lw $a1, -72($fp)
    jal __concat
    sw $v0, -80($fp)
    # t7 = t6 + "]"
    lw $a0, -80($fp)
    la $a1, str10
    jal __concat
    sw $v0, -88($fp)
    # param t7
    addi $sp, $sp, -8
    lw $t0, -88($fp)
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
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
