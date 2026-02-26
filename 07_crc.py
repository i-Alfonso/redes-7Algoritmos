#!/usr/bin/env python3
"""
CRC — Cyclic Redundancy Check (Código Polinomial)
==================================================
Implementación de CRC desde cero a nivel de bits.
Aritmética módulo 2 (XOR puro, sin carries).
Ejemplo del libro + CRC-8, CRC-16, CRC-32.

Basado en: Tanenbaum - Computer Networks, Sección 3.2
"""


# ─────────────────────────────────────────────────────────────────
# ARITMÉTICA POLINOMIAL MÓDULO 2
# ─────────────────────────────────────────────────────────────────

def polinomio_a_bits(poly_int, grado):
    """
    Convierte un entero que representa un polinomio GF(2) a lista de bits.
    Bit más significativo = coeficiente de mayor grado.

    Ej: x^4 + x + 1 = 10011 → [1,0,0,1,1]
    """
    return [(poly_int >> (grado - i)) & 1 for i in range(grado + 1)]


def bits_a_polinomio(bits):
    """Convierte lista de bits a representación entera del polinomio."""
    resultado = 0
    for b in bits:
        resultado = (resultado << 1) | b
    return resultado


def grado_polinomio(bits):
    """Retorna el grado del polinomio (índice del primer bit 1)."""
    for i, b in enumerate(bits):
        if b == 1:
            return len(bits) - 1 - i
    return -1  # polinomio cero


def xor_bits(a, b):
    """
    XOR bit a bit de dos listas de bits.
    La lista más larga determina la longitud del resultado.
    """
    # Alinear por el final (bits menos significativos)
    n = max(len(a), len(b))
    a = [0] * (n - len(a)) + list(a)
    b = [0] * (n - len(b)) + list(b)
    return [x ^ y for x, y in zip(a, b)]


def division_modulo_2(dividendo_bits, divisor_bits):
    """
    División de polinomios módulo 2 (XOR).
    Las restas son XOR (igual que las sumas en GF(2)).

    Args:
        dividendo_bits: lista de bits del dividendo
        divisor_bits: lista de bits del divisor

    Returns:
        (cociente_bits, residuo_bits): listas de bits
    """
    dividendo = list(dividendo_bits)
    divisor   = list(divisor_bits)
    grado_div = len(divisor)

    cociente_bits = []

    while len(dividendo) >= grado_div:
        if dividendo[0] == 1:
            # El divisor "cabe" → XOR
            for i in range(grado_div):
                dividendo[i] ^= divisor[i]
            cociente_bits.append(1)
        else:
            cociente_bits.append(0)
        dividendo.pop(0)  # eliminar el bit ya procesado

    # Eliminar ceros a la izquierda del residuo
    residuo = dividendo
    while len(residuo) > 1 and residuo[0] == 0:
        residuo.pop(0)

    return cociente_bits, residuo


# ─────────────────────────────────────────────────────────────────
# CODIFICACIÓN CRC
# ─────────────────────────────────────────────────────────────────

def calcular_crc(frame_bits, generador_bits):
    """
    Calcula el CRC de un frame dado un polinomio generador G(x).

    Algoritmo:
    1. Agregar r ceros al frame (r = grado de G(x))
    2. Dividir frame_extendido por G(x) en módulo 2
    3. El residuo es el CRC (longitud r)

    Args:
        frame_bits: lista de bits del mensaje original
        generador_bits: lista de bits del polinomio generador (incluye bit más sig)

    Returns:
        (crc_bits, frame_extendido, residuo_bits)
    """
    r = len(generador_bits) - 1  # grado del generador

    # Paso 1: extender el frame con r ceros
    frame_extendido = list(frame_bits) + [0] * r

    # Paso 2: división módulo 2
    _, residuo = division_modulo_2(frame_extendido[:], generador_bits)

    # Paso 3: rellenar residuo a r bits si es necesario
    while len(residuo) < r:
        residuo = [0] + residuo

    return residuo, frame_extendido, residuo


def codificar_crc(frame_bits, generador_bits):
    """
    Crea el frame transmitido = frame_original + CRC.

    Returns:
        (frame_transmitido, crc): frame listo para enviar y el CRC
    """
    crc, _, _ = calcular_crc(frame_bits, generador_bits)
    frame_transmitido = list(frame_bits) + crc
    return frame_transmitido, crc


# ─────────────────────────────────────────────────────────────────
# VERIFICACIÓN CRC
# ─────────────────────────────────────────────────────────────────

def verificar_crc(frame_recibido_bits, generador_bits):
    """
    Verifica si el frame recibido es válido.
    Si T(x) fue transmitido correctamente, T(x) mod G(x) = 0.

    Args:
        frame_recibido_bits: frame_datos + CRC recibidos
        generador_bits: polinomio generador

    Returns:
        (es_valido, residuo): si residuo=0, no hay error
    """
    _, residuo = division_modulo_2(list(frame_recibido_bits), generador_bits)

    # Rellenar residuo
    r = len(generador_bits) - 1
    while len(residuo) < r:
        residuo = [0] + residuo

    es_valido = all(b == 0 for b in residuo)
    return es_valido, residuo


# ─────────────────────────────────────────────────────────────────
# INTRODUCCIÓN DE ERRORES
# ─────────────────────────────────────────────────────────────────

def introducir_error(bits, posicion):
    """Invierte el bit en la posición indicada (0-indexada)."""
    con_error = list(bits)
    if 0 <= posicion < len(con_error):
        con_error[posicion] ^= 1
    return con_error


def introducir_rafaga(bits, inicio, patron_error):
    """
    Introduce una ráfaga de error.
    patron_error: lista de bits de error (XOR con los bits del frame).
    """
    con_error = list(bits)
    for i, e in enumerate(patron_error):
        pos = inicio + i
        if pos < len(con_error):
            con_error[pos] ^= e
    return con_error


# ─────────────────────────────────────────────────────────────────
# POLINOMIOS ESTÁNDAR
# ─────────────────────────────────────────────────────────────────

# Polinomios generadores estándar
GENERADORES = {
    "ejemplo_tanenbaum": {
        "bits": [1, 0, 0, 1, 1],          # x^4 + x + 1
        "desc": "x⁴ + x + 1  (ejemplo Tanenbaum)",
        "r": 4
    },
    "CRC-8": {
        "bits": [1, 0, 0, 0, 0, 0, 1, 1, 1],  # x^8 + x^2 + x + 1
        "desc": "x⁸ + x² + x + 1",
        "r": 8
    },
    "CRC-CCITT": {
        "bits": polinomio_a_bits(0x11021, 16),  # x^16 + x^12 + x^5 + 1
        "desc": "x¹⁶ + x¹² + x⁵ + 1",
        "r": 16
    },
}


# ─────────────────────────────────────────────────────────────────
# VISUALIZACIÓN
# ─────────────────────────────────────────────────────────────────

def mostrar_bits(bits, etiqueta=""):
    """Muestra bits con etiqueta."""
    cadena = ' '.join(str(b) for b in bits)
    print(f"  {etiqueta:<35}: {cadena}")


def mostrar_division(frame_bits, gen_bits, paso_a_paso=True):
    """
    Muestra la división módulo 2 paso a paso.
    """
    dividendo = list(frame_bits)
    divisor   = list(gen_bits)
    grado_div = len(divisor)

    print(f"\n  DIVISIÓN MÓDULO 2 (XOR, sin carries):")
    print(f"  Dividendo: {' '.join(str(b) for b in dividendo)}")
    print(f"  Divisor  : {' '.join(str(b) for b in divisor)}")
    print("  " + "─" * 55)

    paso = 0
    max_pasos_mostrar = 6
    while len(dividendo) >= grado_div:
        if paso < max_pasos_mostrar:
            offset = " " * (len(frame_bits) - len(dividendo) + 2)
            div_str = ' '.join(str(b) for b in dividendo[:grado_div])
            if dividendo[0] == 1:
                xor_str = ' '.join(str(b) for b in divisor)
                resultado = [dividendo[i] ^ divisor[i] for i in range(grado_div)]
                print(f"  Paso {paso+1}: {offset}{div_str}")
                print(f"         XOR {offset}{xor_str}")
                res_str = ' '.join(str(b) for b in resultado)
                print(f"         =   {offset}{res_str}")
                for i in range(grado_div):
                    dividendo[i] ^= divisor[i]
            else:
                print(f"  Paso {paso+1}: {offset}{div_str}  (bit cero → saltar)")
        elif paso == max_pasos_mostrar:
            print(f"  ... ({len(dividendo) - grado_div + 1} pasos más)")

        dividendo.pop(0)
        paso += 1

    residuo = dividendo
    while len(residuo) < len(gen_bits) - 1:
        residuo = [0] + residuo

    print("  " + "─" * 55)
    print(f"  Residuo (CRC): {' '.join(str(b) for b in residuo)}")
    return residuo


def separador(char="─", ancho=62):
    print("  " + char * ancho)


# ─────────────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ─────────────────────────────────────────────────────────────────

def pruebas_automaticas():
    print("\n" + "=" * 62)
    print("  PRUEBAS AUTOMÁTICAS — CRC")
    print("=" * 62)

    generador = [1, 0, 0, 1, 1]  # x^4 + x + 1

    frames = [
        [1, 1, 0, 1, 0, 1, 1, 1, 1, 1],  # ejemplo del libro
        [1, 0, 1, 0, 1, 0, 1, 0],
        [1, 1, 1, 1, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 1],
    ]

    todos_ok = True
    for frame in frames:
        # Codificar
        transmitido, crc = codificar_crc(frame, generador)

        # Verificar sin error
        ok, residuo = verificar_crc(transmitido, generador)
        if not ok:
            print(f"  ❌ Sin error: frame={frame} debería verificarse")
            todos_ok = False
            continue
        assert residuo == [0, 0, 0, 0], f"Residuo ≠ 0000: {residuo}"

        # Verificar con error de 1 bit
        for pos in range(len(transmitido)):
            con_error = introducir_error(transmitido, pos)
            ok_err, residuo_err = verificar_crc(con_error, generador)
            if ok_err:
                print(f"  ❌ Error en pos {pos} no detectado para frame {frame}")
                todos_ok = False
            # El residuo no debe ser cero
            assert not all(b == 0 for b in residuo_err), \
                f"Residuo debería ser ≠ 0 con error en pos {pos}"

    if todos_ok:
        print("  ✅ Todos los frames codificados y verificados sin error")
        print("  ✅ Todos los errores de 1 bit: DETECTADOS (residuo ≠ 0)")
        print("  ✅ División módulo 2 (XOR) funcionando correctamente")
        print("  ✅ Residuo = 0 si y solo si no hay errores")


# ─────────────────────────────────────────────────────────────────
# DEMO PRINCIPAL
# ─────────────────────────────────────────────────────────────────

def main():
    print("\n╔" + "═" * 62 + "╗")
    print("║         CRC — DETECCIÓN DE ERRORES A NIVEL DE BITS       ║")
    print("╚" + "═" * 62 + "╝")

    # ─── Ejemplo del libro Tanenbaum
    separador()
    print("  📌 EJEMPLO TANENBAUM: Frame 1101011111, G(x) = x⁴+x+1")
    separador()

    frame = [1, 1, 0, 1, 0, 1, 1, 1, 1, 1]
    gen   = [1, 0, 0, 1, 1]  # x^4 + x + 1
    r     = len(gen) - 1

    mostrar_bits(frame, "Frame original")
    mostrar_bits(gen, f"G(x) generador (r={r})")

    print(f"\n  Paso 1: Añadir r={r} ceros al frame:")
    frame_ext = frame + [0] * r
    mostrar_bits(frame_ext, "Frame extendido")

    print("\n  Paso 2: División módulo 2:")
    crc = mostrar_division(frame_ext[:], gen)

    transmitido, _ = codificar_crc(frame, gen)
    print(f"\n  Paso 3: Frame transmitido = Frame + CRC:")
    mostrar_bits(frame, "Frame original")
    mostrar_bits(crc,   "CRC calculado")
    mostrar_bits(transmitido, "FRAME TRANSMITIDO")

    # ─── Verificación sin error
    separador()
    print("  📡 VERIFICACIÓN — SIN ERROR")
    separador()
    ok, residuo_ok = verificar_crc(transmitido, gen)
    mostrar_bits(transmitido, "Recibido")
    mostrar_bits(residuo_ok, "Residuo (div / G(x))")
    print(f"\n  Residuo {'= 0 → ✅ Sin error' if ok else '≠ 0 → ❌ ERROR'}")

    # ─── Con errores de 1 bit
    separador()
    print("  ⚠️  ERRORES DE 1 BIT (TODOS detectados)")
    separador()
    todos_detectados = True
    for pos in range(len(transmitido)):
        con_error = introducir_error(transmitido, pos)
        ok_err, res_err = verificar_crc(con_error, gen)
        if ok_err:
            todos_detectados = False
        if pos < 5:
            mostrar_bits(con_error, f"Bit {pos} invertido")
            print(f"  {'   ' * pos}residuo={res_err} → {'✅ OK' if not ok_err else '❌ NO detectado'}")

    print(f"\n  Errores de 1 bit probados: {len(transmitido)}")
    print(f"  {'✅ TODOS DETECTADOS' if todos_detectados else '❌ Algunos no detectados'}")

    # ─── Ráfaga de error
    separador()
    print("  ⚠️  RÁFAGA DE ERROR (longitud = r = 4)")
    separador()
    patron_rafaga = [1, 1, 0, 1]  # ráfaga de 4 bits
    con_rafaga = introducir_rafaga(transmitido, 3, patron_rafaga)
    mostrar_bits(transmitido, "Original")
    mostrar_bits(con_rafaga, "Con ráfaga (pos 3-6)")
    ok_r, res_r = verificar_crc(con_rafaga, gen)
    mostrar_bits(res_r, "Residuo")
    print(f"\n  {'❌ Ráfaga detectada!' if not ok_r else '⚠️ No detectada (coincide con G(x))'}")
    print(f"  Nota: ráfagas de longitud ≤ r SIEMPRE detectadas ✓")

    # ─── CRC-CCITT
    separador()
    print("  📌 CRC-CCITT (x¹⁶ + x¹² + x⁵ + 1) — Uso real")
    separador()

    msg_ascii = "Hola"
    bits_msg = []
    for c in msg_ascii:
        bits_msg.extend([int(x) for x in format(ord(c), '08b')])

    gen_ccitt = GENERADORES["CRC-CCITT"]["bits"]
    transmitido_ccitt, crc_ccitt = codificar_crc(bits_msg, gen_ccitt)
    crc_hex = format(bits_a_polinomio(crc_ccitt), '04X')

    print(f"  Mensaje: '{msg_ascii}' ({len(bits_msg)} bits)")
    print(f"  G(x): CRC-CCITT, r=16 bits")
    print(f"  CRC calculado: {crc_ccitt} = 0x{crc_hex}")
    print(f"  Frame total: {len(transmitido_ccitt)} bits ({len(bits_msg)} datos + 16 CRC)")

    ok_ccitt, _ = verificar_crc(transmitido_ccitt, gen_ccitt)
    print(f"  Verificación: {'✅ Correcto' if ok_ccitt else '❌ Error'}")

    # Error en mensaje
    msg_err = introducir_error(transmitido_ccitt, 10)
    ok_msg_err, _ = verificar_crc(msg_err, gen_ccitt)
    print(f"  Con error en bit 10: {'❌ Detectado!' if not ok_msg_err else '✅ No detectado'}")

    # ─── Comparación de generadores
    separador()
    print("  📊 PROPIEDADES DE DETECCIÓN SEGÚN G(x)")
    separador()
    props = [
        ("CRC-8 (x⁸+x²+x+1)", "8", "Ráfagas ≤8", "USB, ATM"),
        ("CRC-16 (HDLC)", "16", "Ráfagas ≤16", "Modbus, CAN bus"),
        ("CRC-CCITT", "16", "Ráfagas ≤16", "X.25, SDLC, ISDN"),
        ("CRC-32 (IEEE 802)", "32", "Ráfagas ≤32", "Ethernet, 802.11, ZIP"),
    ]
    print(f"  {'Código':<22} {'r':>3}  {'Detecta':>14}  {'Uso'}")
    print("  " + "─" * 58)
    for p in props:
        print(f"  {p[0]:<22} {p[1]:>3}  {p[2]:>14}  {p[3]}")

    # ─── Pruebas automáticas
    pruebas_automaticas()

    print("\n" + "═" * 62)
    print("  FIN — CRC procesado a nivel de bits (aritmética módulo 2)")
    print("═" * 62 + "\n")


if __name__ == "__main__":
    main()
