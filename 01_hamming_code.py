#!/usr/bin/env python3
"""
CÓDIGO DE HAMMING — Corrección de Errores
==========================================
Implementación bit a bit del código de Hamming (n, m).
Corrige errores de 1 bit. Distancia de Hamming = 3.

Basado en: Tanenbaum - Computer Networks, Sección 3.2
"""

# ─────────────────────────────────────────────────────────────────
# UTILIDADES
# ─────────────────────────────────────────────────────────────────

def xor(a, b):
    """XOR a nivel de bit."""
    return a ^ b

def es_potencia_de_2(n):
    """Determina si n es potencia de 2 (posición de bit de paridad)."""
    return n > 0 and (n & (n - 1)) == 0

def calcular_r(m):
    """Calcula el número mínimo de bits de paridad para m bits de datos."""
    r = 0
    while (m + r + 1) > (2 ** r):
        r += 1
    return r

# ─────────────────────────────────────────────────────────────────
# CODIFICACIÓN
# ─────────────────────────────────────────────────────────────────

def codificar_hamming(datos_bits):
    """
    Codifica un mensaje usando el código de Hamming.

    Args:
        datos_bits: lista de 0s y 1s (bits de datos)

    Returns:
        (palabra_codigo, posiciones_paridad): palabra codificada y sus posiciones
    """
    m = len(datos_bits)
    r = calcular_r(m)
    n = m + r  # longitud total de la palabra de código

    # Construir la palabra de código con posiciones vacias (0)
    # Las posiciones van de 1 a n (basadas en 1)
    codeword = [0] * (n + 1)  # índice 0 no se usa

    # Colocar bits de datos en posiciones NO potencia de 2
    datos_idx = 0
    for pos in range(1, n + 1):
        if not es_potencia_de_2(pos):
            codeword[pos] = datos_bits[datos_idx]
            datos_idx += 1

    # Calcular bits de paridad (paridad par)
    posiciones_paridad = []
    for p in range(r):
        pos_paridad = 2 ** p  # posición: 1, 2, 4, 8, ...
        posiciones_paridad.append(pos_paridad)
        paridad = 0
        # Verificar todos los bits que cubre este bit de paridad
        for j in range(1, n + 1):
            if j & pos_paridad:  # si el bit pos_paridad está activado en j
                paridad = xor(paridad, codeword[j])
        codeword[pos_paridad] = paridad

    return codeword[1:], posiciones_paridad  # retornar sin el índice 0


# ─────────────────────────────────────────────────────────────────
# INTRODUCCIÓN DE ERROR
# ─────────────────────────────────────────────────────────────────

def introducir_error(codeword, posicion):
    """
    Invierte el bit en la posición dada (1-indexada).

    Args:
        codeword: lista de bits
        posicion: posición del bit a invertir (1-indexada)

    Returns:
        nueva palabra con el error introducido
    """
    if posicion < 1 or posicion > len(codeword):
        raise ValueError(f"Posición {posicion} fuera de rango [1, {len(codeword)}]")
    with_error = codeword[:]
    with_error[posicion - 1] = 1 - with_error[posicion - 1]  # invertir bit
    return with_error


# ─────────────────────────────────────────────────────────────────
# DETECCIÓN Y CORRECCIÓN
# ─────────────────────────────────────────────────────────────────

def detectar_corregir_hamming(codeword_recibida):
    """
    Detecta y corrige errores de un solo bit en una palabra de código Hamming.

    Args:
        codeword_recibida: lista de bits recibidos

    Returns:
        (corregida, sindrome, posicion_error)
        posicion_error = 0 significa sin error
    """
    n = len(codeword_recibida)
    # Calcular número de bits de paridad (r tal que 2^r >= n+1)
    r = 0
    while 2 ** r < n + 1:
        r += 1

    # Calcular síndrome
    sindrome = 0
    for p in range(r):
        pos_paridad = 2 ** p
        paridad = 0
        for j in range(1, n + 1):
            if j & pos_paridad:
                paridad = xor(paridad, codeword_recibida[j - 1])
        if paridad != 0:
            sindrome += pos_paridad

    corregida = codeword_recibida[:]
    if sindrome != 0:
        # El síndrome indica la posición del bit erróneo
        corregida[sindrome - 1] = 1 - corregida[sindrome - 1]

    return corregida, sindrome, sindrome


# ─────────────────────────────────────────────────────────────────
# EXTRAER BITS DE DATOS
# ─────────────────────────────────────────────────────────────────

def extraer_datos(codeword):
    """Extrae los bits de datos (posiciones que no son potencias de 2)."""
    n = len(codeword)
    datos = []
    for pos in range(1, n + 1):
        if not es_potencia_de_2(pos):
            datos.append(codeword[pos - 1])
    return datos


# ─────────────────────────────────────────────────────────────────
# FUNCIÓN DE DISTANCIA DE HAMMING
# ─────────────────────────────────────────────────────────────────

def distancia_hamming(a, b):
    """Calcula la distancia de Hamming entre dos palabras de bits."""
    if len(a) != len(b):
        raise ValueError("Las palabras deben tener la misma longitud")
    return sum(xor(x, y) for x, y in zip(a, b))


# ─────────────────────────────────────────────────────────────────
# VISUALIZACIÓN
# ─────────────────────────────────────────────────────────────────

def mostrar_bits(bits, etiqueta="", resaltar=None):
    """Muestra bits con posiciones y etiquetas."""
    n = len(bits)
    print(f"\n  {etiqueta}")
    print("  Pos: " + "  ".join(f"{i+1:2}" for i in range(n)))
    print("  Bit: " + "  ".join(f" {b} " for b in bits))
    if resaltar is not None and 1 <= resaltar <= n:
        indicador = "     " + "    " * (resaltar - 1) + "  ^"
        print(indicador + f" ← posición {resaltar}")

def separador(char="─", ancho=60):
    print(char * ancho)


# ─────────────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ─────────────────────────────────────────────────────────────────

def pruebas_automaticas():
    print("\n" + "=" * 60)
    print("  PRUEBAS AUTOMÁTICAS — CÓDIGO DE HAMMING")
    print("=" * 60)

    casos = [
        [1, 0, 1, 1],       # 4 bits
        [1, 0, 0, 0, 0, 1], # 6 bits
        [0, 0, 0, 0],       # todo ceros
        [1, 1, 1, 1],       # todo unos
    ]

    todos_ok = True
    for datos in casos:
        codeword, _ = codificar_hamming(datos)
        # Probar sin error
        corregida, sindrome, _ = detectar_corregir_hamming(codeword)
        datos_recuperados = extraer_datos(corregida)
        assert sindrome == 0, f"Síndrome debería ser 0 sin error"
        assert datos_recuperados == datos, "Error: datos no coinciden sin error"

        # Probar con error en cada posición
        for pos_error in range(1, len(codeword) + 1):
            con_error = introducir_error(codeword, pos_error)
            corregida, sindrome, pos = detectar_corregir_hamming(con_error)
            datos_recuperados = extraer_datos(corregida)
            assert sindrome == pos_error, f"Síndrome {sindrome} ≠ posición real {pos_error}"
            assert datos_recuperados == datos, f"No se recuperaron los datos correctamente con error en pos {pos_error}"

    if todos_ok:
        print("  ✅ Todas las pruebas pasaron correctamente")
        print("  ✅ Corrección funciona para errores en CADA posición")
        print("  ✅ Procesamiento a nivel de bits verificado")


# ─────────────────────────────────────────────────────────────────
# DEMO PRINCIPAL
# ─────────────────────────────────────────────────────────────────

def main():
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║   CÓDIGO DE HAMMING — CORRECCIÓN DE ERRORES A NIVEL BIT  ║")
    print("╚" + "═" * 58 + "╝")

    # ─── Ejemplo principal: ASCII 'A' = 1000001 (7 bits)
    mensaje_original = [1, 0, 0, 0, 0, 0, 1]
    m = len(mensaje_original)
    r = calcular_r(m)

    print(f"\n{'─' * 60}")
    print("  📌 EJEMPLO: Codificar 'A' = 1000001 (7 bits)")
    print(f"{'─' * 60}")
    print(f"  Bits de datos (m)   : {m}")
    print(f"  Bits de paridad (r) : {r}  → satisface (m+r+1) ≤ 2^r")
    print(f"  Longitud total (n)  : {m + r}")
    print(f"  Tasa de código      : {m}/{m+r} = {m/(m+r):.3f}")

    print(f"\n  Mensaje original bits: {mensaje_original}")

    # Codificar
    codeword, pos_paridad = codificar_hamming(mensaje_original)
    mostrar_bits(codeword, f"Palabra codificada ({m+r} bits):")
    print(f"\n  Posiciones de paridad: {pos_paridad} (potencias de 2)")
    print(f"  Posiciones de datos  : {[i+1 for i in range(len(codeword)) if not es_potencia_de_2(i+1)]}")

    # ─── Sin error
    separador()
    print("  📡 TRANSMISIÓN SIN ERROR")
    separador()
    mostrar_bits(codeword, "Recibido (idéntico):")
    corregida, sindrome, _ = detectar_corregir_hamming(codeword)
    print(f"\n  Síndrome calculado: {sindrome}")
    print(f"  → {'✅ Sin errores detectados' if sindrome == 0 else '❌ Error detectado'}")

    # ─── Con error
    separador()
    posicion_error = 5
    print(f"  ⚠️  TRANSMISIÓN CON ERROR EN POSICIÓN {posicion_error}")
    separador()
    con_error = introducir_error(codeword, posicion_error)
    mostrar_bits(con_error, "Recibido con error:", resaltar=posicion_error)

    corregida, sindrome, pos_detectada = detectar_corregir_hamming(con_error)
    print(f"\n  Síndrome = {sindrome} = {bin(sindrome)[2:]}₂ → bit erróneo en posición {pos_detectada}")
    mostrar_bits(corregida, "Después de corrección:")

    datos_recuperados = extraer_datos(corregida)
    print(f"\n  Datos recuperados : {datos_recuperados}")
    print(f"  Datos originales  : {mensaje_original}")
    print(f"  ✅ Corrección exitosa: {datos_recuperados == mensaje_original}")

    # ─── Distancia de Hamming
    separador()
    print("  📏 DISTANCIA DE HAMMING")
    separador()
    cw1 = [1, 0, 0, 0, 1, 0, 0, 1]
    cw2 = [1, 0, 1, 1, 0, 0, 0, 1]
    d = distancia_hamming(cw1, cw2)
    xor_result = [xor(a, b) for a, b in zip(cw1, cw2)]
    print(f"  Palabra 1 : {cw1}")
    print(f"  Palabra 2 : {cw2}")
    print(f"  XOR       : {xor_result}")
    print(f"  Distancia : {d}  (número de 1s en XOR)")

    # ─── Pruebas automáticas
    pruebas_automaticas()

    print("\n" + "═" * 60)
    print("  FIN — Código de Hamming procesado a nivel de bits")
    print("═" * 60 + "\n")


if __name__ == "__main__":
    main()
