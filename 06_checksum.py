#!/usr/bin/env python3
"""
CHECKSUM — Detección de Errores
================================
Implementación de:
  1. Internet Checksum de 16 bits (complemento a uno, RFC 791)
  2. Fletcher's Checksum (con componente posicional)
Procesamiento a nivel de bits: XOR, suma, complemento.

Basado en: Tanenbaum - Computer Networks, Sección 3.2
"""


# ─────────────────────────────────────────────────────────────────
# INTERNET CHECKSUM (16 bits, complemento a uno)
# ─────────────────────────────────────────────────────────────────

def complemento_a_uno_16(n):
    """
    Calcula el complemento a uno de un número de 16 bits.
    Complemento a uno = NOT bit a bit en 16 bits = XOR con 0xFFFF.
    """
    return n ^ 0xFFFF


def bits_a_entero(bits):
    """Convierte una lista de bits (MSB primero) a entero."""
    resultado = 0
    for b in bits:
        resultado = (resultado << 1) | b
    return resultado


def entero_a_bits_16(n):
    """Convierte un entero a lista de 16 bits (MSB primero)."""
    return [(n >> (15 - i)) & 1 for i in range(16)]


def sumar_complemento_uno_16(a, b):
    """
    Suma dos números de 16 bits en complemento a uno.
    El overflow (carry) se suma de vuelta al resultado (suma circular).
    Operación a nivel de bits.
    """
    suma = a + b
    # Si hay overflow (más de 16 bits), sumar el carry
    if suma > 0xFFFF:
        suma = (suma & 0xFFFF) + (suma >> 16)
    return suma


def calcular_internet_checksum(datos_bits):
    """
    Calcula el Internet Checksum de 16 bits.

    Args:
        datos_bits: lista de bits (longitud múltiplo de 16, o se rellena)

    Returns:
        (checksum_int, checksum_bits, palabras_16): checksum y detalles
    """
    # Asegurar longitud múltiplo de 16
    n = len(datos_bits)
    if n % 16 != 0:
        datos_bits = datos_bits + [0] * (16 - n % 16)

    # Dividir en palabras de 16 bits
    palabras = []
    for i in range(0, len(datos_bits), 16):
        palabra = datos_bits[i:i + 16]
        palabras.append(bits_a_entero(palabra))

    # Sumar todas las palabras en complemento a uno
    suma = 0
    for palabra in palabras:
        suma = sumar_complemento_uno_16(suma, palabra)

    # El checksum es el complemento a uno de la suma
    checksum = complemento_a_uno_16(suma)

    return checksum, entero_a_bits_16(checksum), palabras


def verificar_internet_checksum(datos_bits, checksum_bits):
    """
    Verifica el Internet Checksum.
    Si datos + checksum se suman, el resultado debe ser 0xFFFF.

    Args:
        datos_bits: bits de datos originales
        checksum_bits: bits del checksum

    Returns:
        (es_correcto, suma_total): bool y resultado de la suma
    """
    checksum_int = bits_a_entero(checksum_bits)

    # Calcular el checksum de los datos
    checksum_datos, _, _ = calcular_internet_checksum(datos_bits)

    # La suma de la suma_datos + checksum original debe ser 0xFFFF
    # Recalcular la suma acumulada (no el checksum) de los datos
    n = len(datos_bits)
    if n % 16 != 0:
        datos_padded = list(datos_bits) + [0] * (16 - n % 16)
    else:
        datos_padded = list(datos_bits)

    palabras = [bits_a_entero(datos_padded[i:i+16]) for i in range(0, len(datos_padded), 16)]
    suma_datos = 0
    for p in palabras:
        suma_datos = sumar_complemento_uno_16(suma_datos, p)

    suma_final = sumar_complemento_uno_16(suma_datos, checksum_int)

    return suma_final == 0xFFFF, suma_final


# ─────────────────────────────────────────────────────────────────
# FLETCHER'S CHECKSUM
# ─────────────────────────────────────────────────────────────────

def calcular_fletcher_checksum(datos_bits, modulo=255):
    """
    Calcula el checksum de Fletcher (versión de 16 bits).
    Incluye componente posicional para detectar reordenamiento.

    C0 = Σ datos[i] mod M
    C1 = Σ C0 (parciales) mod M

    Args:
        datos_bits: lista de bits (se agrupan en bytes)
        modulo: módulo de la suma (default 255 para bytes de 8 bits)

    Returns:
        (c0, c1, checksum_16bit)
    """
    # Agrupar bits en bytes (8 bits)
    n = len(datos_bits)
    if n % 8 != 0:
        datos_bits = datos_bits + [0] * (8 - n % 8)

    bytes_datos = [bits_a_entero(datos_bits[i:i + 8]) for i in range(0, len(datos_bits), 8)]

    c0 = 0
    c1 = 0
    for byte_val in bytes_datos:
        c0 = (c0 + byte_val) % modulo
        c1 = (c1 + c0) % modulo

    # Checksum de 16 bits = (C1 << 8) | C0
    checksum_16 = (c1 << 8) | c0

    return c0, c1, checksum_16


def calcular_fletcher_check_bytes(c0, c1, modulo=255):
    """
    Calcula los bytes de verificación CB0 y CB1 de Fletcher.
    Al recibir, si C0+CB0 = 0 y C1+CB1 = 0 (mod M), es correcto.
    """
    cb0 = modulo - ((c0 + c1) % modulo)
    cb1 = modulo - ((c0 + cb0) % modulo)
    return cb0, cb1


def verificar_fletcher_checksum(datos_bits, cb0, cb1, modulo=255):
    """
    Verifica el checksum de Fletcher.
    Añade CB0 y CB1 a los datos y recalcula; si C0=C1=0, es correcto.

    Returns:
        (es_correcto, c0_final, c1_final)
    """
    # Añadir los bytes de checksum a los datos
    cb0_bits = entero_a_bits_16(cb0)[8:]  # últimos 8 bits
    cb1_bits = entero_a_bits_16(cb1)[8:]

    datos_completos = datos_bits + cb0_bits + cb1_bits
    c0_final, c1_final, _ = calcular_fletcher_checksum(datos_completos, modulo)

    return c0_final == 0 and c1_final == 0, c0_final, c1_final


# ─────────────────────────────────────────────────────────────────
# INTRODUCCIÓN DE ERRORES
# ─────────────────────────────────────────────────────────────────

def introducir_error_bit(bits, posicion):
    """Invierte el bit en la posición indicada (0-indexada)."""
    con_error = bits[:]
    if 0 <= posicion < len(con_error):
        con_error[posicion] = 1 - con_error[posicion]
    return con_error


def introducir_error_byte(bits, byte_pos, nuevo_byte_bits):
    """Reemplaza un byte completo en la posición de byte indicada."""
    con_error = bits[:]
    inicio = byte_pos * 8
    for i, b in enumerate(nuevo_byte_bits[:8]):
        if inicio + i < len(con_error):
            con_error[inicio + i] = b
    return con_error


# ─────────────────────────────────────────────────────────────────
# VISUALIZACIÓN
# ─────────────────────────────────────────────────────────────────

def mostrar_bits(bits, etiqueta=""):
    """Muestra bits con etiqueta."""
    cadena = ' '.join(str(b) for b in bits)
    print(f"  {etiqueta:<32}: {cadena}")


def mostrar_palabras_16(palabras, suma_acum=None):
    """Muestra las palabras de 16 bits con sus valores."""
    print(f"\n  {'Palabra':>8}  {'Binario':>18}  {'Hex':>6}  {'Decimal':>8}")
    print("  " + "─" * 46)
    acum = 0
    for i, p in enumerate(palabras):
        bits_str = format(p, '016b')
        bits_format = f"{bits_str[:8]} {bits_str[8:]}"
        carry = " +carry" if acum + p > 0xFFFF else ""
        acum_ant = acum
        acum = (acum + p) & 0xFFFF
        if acum_ant + p > 0xFFFF:
            acum = sumar_complemento_uno_16(acum_ant, p)
        print(f"  {f'Palabra {i+1}':>8}  {bits_format:>18}  {p:>6X}  {p:>8}{carry}")


def separador(char="─", ancho=62):
    print("  " + char * ancho)


# ─────────────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ─────────────────────────────────────────────────────────────────

def pruebas_automaticas():
    print("\n" + "=" * 62)
    print("  PRUEBAS AUTOMÁTICAS — CHECKSUM")
    print("=" * 62)

    datos_prueba = [
        [0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0,
         1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0] * 2,
        [0] * 32,
    ]

    todos_ok = True
    for datos in datos_prueba:
        # Internet Checksum
        ck, ck_bits, _ = calcular_internet_checksum(datos)
        ok, suma = verificar_internet_checksum(datos, ck_bits)
        assert ok, f"Verificación sin error falló: suma = {hex(suma)}"

        # Error de 1 bit
        datos_err = introducir_error_bit(datos, 5)
        ok_err, suma_err = verificar_internet_checksum(datos_err, ck_bits)
        assert not ok_err, "Error de 1 bit debería detectarse"

    print("  ✅ Internet Checksum: verificación correcta sin error")
    print("  ✅ Internet Checksum: error de 1 bit DETECTADO")
    print("  ✅ Suma en complemento a uno: overflow añadido a LSB")

    # Fletcher
    datos_f = [1, 0, 1, 1, 0, 0, 1, 0] * 4  # 4 bytes
    c0, c1, _ = calcular_fletcher_checksum(datos_f)
    cb0, cb1 = calcular_fletcher_check_bytes(c0, c1)
    ok_f, _, _ = verificar_fletcher_checksum(datos_f, cb0, cb1)
    assert ok_f, "Fletcher sin error debería verificarse"

    datos_f_err = introducir_error_bit(datos_f, 2)
    ok_f_err, _, _ = verificar_fletcher_checksum(datos_f_err, cb0, cb1)
    assert not ok_f_err, "Fletcher: error debería detectarse"

    print("  ✅ Fletcher Checksum: verificación correcta sin error")
    print("  ✅ Fletcher Checksum: error de bit detectado")
    print("  ✅ Operaciones a nivel de bits verificadas")


# ─────────────────────────────────────────────────────────────────
# DEMO PRINCIPAL
# ─────────────────────────────────────────────────────────────────

def main():
    print("\n╔" + "═" * 62 + "╗")
    print("║        CHECKSUM — DETECCIÓN DE ERRORES A NIVEL BITS      ║")
    print("╚" + "═" * 62 + "╝")

    # ─── Internet Checksum
    separador()
    print("  📌 INTERNET CHECKSUM (16 bits, complemento a uno, RFC 791)")
    separador()

    # Ejemplo: "FA" en dos palabras de 16 bits
    word1_int = 0x465C
    word2_int = 0x8973
    bits_datos = entero_a_bits_16(word1_int) + entero_a_bits_16(word2_int)

    print(f"  Datos: 2 palabras de 16 bits")
    print(f"  Palabra 1: {format(word1_int, '016b')} = 0x{word1_int:04X} = {word1_int}")
    print(f"  Palabra 2: {format(word2_int, '016b')} = 0x{word2_int:04X} = {word2_int}")

    checksum, ck_bits, palabras = calcular_internet_checksum(bits_datos)
    mostrar_palabras_16(palabras)

    suma_parcial = sumar_complemento_uno_16(word1_int, word2_int)
    print(f"\n  Suma parcial     : {format(suma_parcial, '016b')} = 0x{suma_parcial:04X}")
    print(f"  Complemento-1   : {format(checksum, '016b')} = 0x{checksum:04X}")
    mostrar_bits(ck_bits, "Checksum (bits)")

    # Verificar sin error
    ok, suma = verificar_internet_checksum(bits_datos, ck_bits)
    suma_verif = sumar_complemento_uno_16(suma_parcial, checksum)
    print(f"\n  Verificación: suma datos+checksum = 0x{suma_verif:04X}")
    print(f"  {'✅ 0xFFFF → Correcto' if ok else '❌ Error detectado'}")

    # Con error
    separador()
    print("  ⚠️  CON ERROR: bit 5 invertido")
    separador()
    bits_err = introducir_error_bit(bits_datos, 5)
    mostrar_bits(bits_datos[:16], "Original palabra 1")
    mostrar_bits(bits_err[:16], "Con error bit 5")

    ok_err, suma_err = verificar_internet_checksum(bits_err, ck_bits)
    print(f"\n  Suma verificación: 0x{suma_err:04X}")
    print(f"  {'✅ Correcto' if ok_err else '❌ ERROR DETECTADO → retransmitir'}")

    # Transposición (debilidad del checksum estándar)
    separador()
    print("  ⚠️  DEBILIDAD: suma de cero no detectada")
    separador()
    cero_bits = [0] * 32
    ck_cero, ck_cero_bits, _ = calcular_internet_checksum(cero_bits)
    ok_cero, _ = verificar_internet_checksum(cero_bits, ck_cero_bits)
    print(f"  Datos: {cero_bits}")
    print(f"  Checksum de ceros: 0x{ck_cero:04X}")
    print(f"  Verificación: {'✅ OK' if ok_cero else '❌'}")
    print(f"  Nota: agregar/quitar datos de valor 0 no cambia el checksum")

    # ─── Fletcher Checksum
    separador()
    print("  📌 FLETCHER'S CHECKSUM (componente posicional)")
    separador()

    texto = "Red"
    bits_texto = []
    for c in texto:
        bits_texto.extend([int(x) for x in format(ord(c), '08b')])

    bytes_vals = [ord(c) for c in texto]
    print(f"  Texto: '{texto}'")
    print(f"  Bytes: {bytes_vals}  ({' '.join(format(b, '08b') for b in bytes_vals)})")
    mostrar_bits(bits_texto, "Bits de datos")

    c0, c1, ck16 = calcular_fletcher_checksum(bits_texto)
    cb0, cb1 = calcular_fletcher_check_bytes(c0, c1)

    print(f"\n  C0 (suma simple)         : {c0} = {format(c0, '08b')}")
    print(f"  C1 (suma posicional)      : {c1} = {format(c1, '08b')}")
    print(f"  Checksum completo 16b     : 0x{ck16:04X} = {format(ck16, '016b')}")
    print(f"  Bytes de verif CB0, CB1   : {cb0}, {cb1}")

    ok_f, c0f, c1f = verificar_fletcher_checksum(bits_texto, cb0, cb1)
    print(f"\n  Verificación: C0={c0f}, C1={c1f}")
    print(f"  {'✅ Ambos cero → correcto' if ok_f else '❌ Error detectado'}")

    # Error
    separador()
    print("  ⚠️  CON ERROR EN BYTE 1")
    separador()
    bits_err_f = introducir_error_bit(bits_texto, 3)  # bit 3 del primer byte
    ok_ferr, c0_err, c1_err = verificar_fletcher_checksum(bits_err_f, cb0, cb1)
    print(f"  C0={c0_err}, C1={c1_err} (debería ser 0,0)")
    print(f"  {'❌ Error detectado por Fletcher!' if not ok_ferr else '⚠️ No detectado'}")

    # Comparación
    separador()
    print("  📊 COMPARACIÓN: Internet Checksum vs Fletcher")
    separador()
    comparaciones = [
        ("Error de 1 bit", "✅ Detecta", "✅ Detecta"),
        ("Transposición de bytes", "⚠️ Puede no detectar", "✅ Detecta"),
        ("Inserción de ceros", "⚠️ Puede no detectar", "✅ Detecta mejor"),
        ("Velocidad de cómputo", "✅ Muy rápido", "✅ Rápido"),
        ("Uso estándar", "IP, TCP, UDP", "Protocolos propietarios"),
    ]
    print(f"  {'Caso':<30} {'Internet':<25} {'Fletcher'}")
    print("  " + "─" * 70)
    for caso, ic, fl in comparaciones:
        print(f"  {caso:<30} {ic:<25} {fl}")

    # ─── Pruebas automáticas
    pruebas_automaticas()

    print("\n" + "═" * 62)
    print("  FIN — Checksum procesado a nivel de bits (complemento a uno)")
    print("═" * 62 + "\n")


if __name__ == "__main__":
    main()
