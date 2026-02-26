#!/usr/bin/env python3
"""
PARIDAD — Detección de Errores
================================
Implementación de:
  1. Paridad par e impar (1 bit de paridad)
  2. Paridad bidimensional (matriz n×k)
  3. Paridad entrelazada (interleaving)
Procesamiento a nivel de bits: XOR puro.

Basado en: Tanenbaum - Computer Networks, Sección 3.2
"""


# ─────────────────────────────────────────────────────────────────
# PARIDAD SIMPLE (1D)
# ─────────────────────────────────────────────────────────────────

def calcular_bit_paridad(bits, par=True):
    """
    Calcula el bit de paridad de una lista de bits.

    Args:
        bits: lista de 0s y 1s
        par: True = paridad par, False = paridad impar

    Returns:
        bit de paridad (0 o 1)
    """
    xor_resultado = 0
    for b in bits:
        xor_resultado = xor_resultado ^ b  # XOR bit a bit
    if par:
        return xor_resultado   # paridad par: agrega 1 si hay número impar de 1s
    else:
        return 1 - xor_resultado  # paridad impar: inverso


def codificar_paridad(bits, par=True):
    """
    Añade 1 bit de paridad al final del mensaje.

    Args:
        bits: lista de bits de datos
        par: True = paridad par, False = paridad impar

    Returns:
        lista de bits con el bit de paridad al final
    """
    p = calcular_bit_paridad(bits, par)
    return bits + [p]


def verificar_paridad(bits_recibidos, par=True):
    """
    Verifica si los bits recibidos tienen la paridad correcta.

    Args:
        bits_recibidos: lista de bits (incluyendo el bit de paridad)
        par: True = paridad par esperada, False = paridad impar esperada

    Returns:
        (es_correcto, conteo_unos, paridad_calculada)
    """
    xor_total = 0
    for b in bits_recibidos:
        xor_total = xor_total ^ b
    conteo_unos = sum(bits_recibidos)

    if par:
        es_correcto = (xor_total == 0)  # paridad par: XOR de todos debe ser 0
    else:
        es_correcto = (xor_total == 1)  # paridad impar: XOR de todos debe ser 1

    return es_correcto, conteo_unos, xor_total


# ─────────────────────────────────────────────────────────────────
# PARIDAD BIDIMENSIONAL (2D) — Interleaving
# ─────────────────────────────────────────────────────────────────

def organizar_en_matriz(bits, n_cols):
    """
    Organiza bits en una matriz de n_cols columnas.
    Las filas se llenan de izquierda a derecha.
    """
    n_filas = (len(bits) + n_cols - 1) // n_cols
    # Rellenar con ceros si no es múltiplo exacto
    bits_padded = bits + [0] * (n_filas * n_cols - len(bits))
    return [bits_padded[i * n_cols:(i + 1) * n_cols] for i in range(n_filas)]


def calcular_paridades_columna(matriz):
    """
    Calcula los bits de paridad de cada columna.
    El bit de paridad de columna j = XOR de todos los bits[i][j].
    """
    n_filas = len(matriz)
    n_cols  = len(matriz[0])
    paridades = []
    for j in range(n_cols):
        xor_col = 0
        for i in range(n_filas):
            xor_col = xor_col ^ matriz[i][j]
        paridades.append(xor_col)
    return paridades


def codificar_paridad_entrelazada(bits, n_cols):
    """
    Codificación con paridad entrelazada (interleaving).
    Se transmiten las filas seguidas, más la fila de paridades de columnas.

    Args:
        bits: lista de bits de datos
        n_cols: número de columnas de la matriz

    Returns:
        (bits_transmitidos, paridades_col): secuencia a transmitir y paridades
    """
    matriz = organizar_en_matriz(bits, n_cols)
    paridades = calcular_paridades_columna(matriz)
    # Transmitir en orden: fila 0, fila 1, ..., fila de paridades
    transmitidos = []
    for fila in matriz:
        transmitidos.extend(fila)
    transmitidos.extend(paridades)
    return transmitidos, paridades, matriz


def verificar_paridad_entrelazada(bits_recibidos, n_cols, n_filas_datos):
    """
    Verifica la paridad de columna en el bloque recibido.

    Args:
        bits_recibidos: bits recibidos (incluyendo fila de paridades)
        n_cols: número de columnas
        n_filas_datos: número de filas de datos (sin la fila de paridades)

    Returns:
        (es_correcto, errores_col, paridades_calc, paridades_recibidas)
    """
    # Separar datos y paridades recibidas
    datos_recibidos = bits_recibidos[:n_filas_datos * n_cols]
    paridades_recibidas = bits_recibidos[n_filas_datos * n_cols:]

    matriz = organizar_en_matriz(datos_recibidos, n_cols)
    paridades_calc = calcular_paridades_columna(matriz)

    errores_col = []
    for j in range(n_cols):
        if paridades_calc[j] != paridades_recibidas[j]:
            errores_col.append(j)

    es_correcto = len(errores_col) == 0
    return es_correcto, errores_col, paridades_calc, paridades_recibidas


# ─────────────────────────────────────────────────────────────────
# INTRODUCCIÓN DE ERRORES
# ─────────────────────────────────────────────────────────────────

def introducir_error(bits, posicion):
    """Invierte el bit en la posición indicada (0-indexada)."""
    with_error = bits[:]
    if 0 <= posicion < len(with_error):
        with_error[posicion] = 1 - with_error[posicion]
    return with_error


def introducir_rafaga(bits, inicio, longitud):
    """Introduce una ráfaga de error de la longitud dada."""
    with_error = bits[:]
    for i in range(inicio, min(inicio + longitud, len(with_error))):
        # Los extremos de la ráfaga siempre son erróneos
        if i == inicio or i == inicio + longitud - 1:
            with_error[i] = 1 - with_error[i]
        else:
            # Bits intermedios pueden o no estar en error (simular aleatoriedad)
            if (i - inicio) % 2 == 0:
                with_error[i] = 1 - with_error[i]
    return with_error


# ─────────────────────────────────────────────────────────────────
# VISUALIZACIÓN
# ─────────────────────────────────────────────────────────────────

def mostrar_bits(bits, etiqueta=""):
    """Muestra bits con etiqueta."""
    cadena = ' '.join(str(b) for b in bits)
    print(f"  {etiqueta:<30}: {cadena}")


def mostrar_matriz(matriz, etiqueta="", paridades=None, errores_col=None):
    """Muestra la matriz con paridades opcionales."""
    if errores_col is None:
        errores_col = []
    n_cols = len(matriz[0]) if matriz else 0
    print(f"\n  {etiqueta}")
    print("  Col: " + "  ".join(f" {j+1}" for j in range(n_cols)))
    print("  " + "─" * (n_cols * 3 + 6))
    for i, fila in enumerate(matriz):
        fila_str = "  ".join(str(b) for b in fila)
        print(f"  f{i+1}: {fila_str}")
    if paridades is not None:
        sep_line = "  " + "──" * n_cols + "──"
        print(sep_line)
        par_str = "  ".join(str(p) for p in paridades)
        print(f"  PAR: {par_str}")
        if errores_col:
            indicadores = "     " + "".join(
                "  ^" if j in errores_col else "   "
                for j in range(n_cols)
            )
            print(indicadores)
            print(f"       Error en columnas: {[c+1 for c in errores_col]}")


def separador(char="─", ancho=62):
    print("  " + char * ancho)


# ─────────────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ─────────────────────────────────────────────────────────────────

def pruebas_automaticas():
    print("\n" + "=" * 62)
    print("  PRUEBAS AUTOMÁTICAS — PARIDAD")
    print("=" * 62)

    # Paridad par: errores de 1 bit siempre detectados
    casos_sin_error = [
        [1, 0, 1, 1, 0, 1, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 1, 1, 1, 1],
    ]

    todos_ok = True
    for datos in casos_sin_error:
        codificado = codificar_paridad(datos, par=True)
        ok, _, _ = verificar_paridad(codificado, par=True)
        assert ok, f"Sin error debería verificarse: {datos}"

        # Error de 1 bit: debe detectarse
        for pos in range(len(codificado)):
            con_error = introducir_error(codificado, pos)
            ok_err, _, _ = verificar_paridad(con_error, par=True)
            assert not ok_err, f"Error de 1 bit en pos {pos} no detectado"

        # Error de 2 bits: NO detectado (por diseño)
        con_2_errores = introducir_error(introducir_error(codificado, 0), 1)
        ok_2, _, _ = verificar_paridad(con_2_errores, par=True)
        assert ok_2, "Error de 2 bits debería pasar desapercibido (por diseño)"

    print("  ✅ Sin error: verificación correcta en todos los casos")
    print("  ✅ Error de 1 bit: SIEMPRE detectado (distancia Hamming = 2)")
    print("  ✅ Error de 2 bits: NO detectado (por diseño, se demostró)")
    print("  ✅ Paridad calculada con XOR puro a nivel de bits")

    # Paridad entrelazada: detecta ráfagas
    datos = [1,0,1,1,1,1,0, 1,1,0,0,1,0,1, 0,1,1,1,1,0,0]
    n_cols = 7
    transmitidos, paridades, _ = codificar_paridad_entrelazada(datos, n_cols)
    ok_e, err_e, _, _ = verificar_paridad_entrelazada(transmitidos, n_cols, 3)
    assert ok_e, "Sin error, paridad entrelazada debe verificarse"

    # Ráfaga de longitud 7 (= n_cols)
    con_rafaga = introducir_rafaga(transmitidos[:len(datos)], 7, 7) + transmitidos[len(datos):]
    ok_r, err_r, _, _ = verificar_paridad_entrelazada(con_rafaga, n_cols, 3)
    assert not ok_r, "Ráfaga debe detectarse con paridad entrelazada"
    print("  ✅ Paridad entrelazada: ráfaga de bits detectada correctamente")


# ─────────────────────────────────────────────────────────────────
# DEMO PRINCIPAL
# ─────────────────────────────────────────────────────────────────

def main():
    print("\n╔" + "═" * 62 + "╗")
    print("║      PARIDAD — DETECCIÓN DE ERRORES A NIVEL DE BITS      ║")
    print("╚" + "═" * 62 + "╝")

    # ─── Paridad par simple
    separador()
    print("  📌 PARIDAD PAR SIMPLE (1 bit de control)")
    separador()

    datos = [1, 0, 1, 1, 0, 1, 0]
    print(f"  Datos originales  : {datos}")
    print(f"  Número de unos    : {sum(datos)} (impar)")
    print(f"  XOR de todos bits : {datos[0]}", end="")
    xr = datos[0]
    for b in datos[1:]:
        print(f" XOR {b}", end="")
        xr ^= b
    print(f" = {xr}")

    codificado = codificar_paridad(datos, par=True)
    mostrar_bits(codificado, "Codificado (+ paridad)")
    print(f"  Bit de paridad    : {codificado[-1]} ← añadido")

    # Sin error
    ok, conteo, xr_total = verificar_paridad(codificado, par=True)
    print(f"\n  Verificación sin error:")
    print(f"  XOR de todo: {xr_total} | {'✅ Paridad correcta' if ok else '❌ Error'}")

    # Con 1 error
    separador()
    print("  ⚠️  ERROR DE 1 BIT EN POSICIÓN 3")
    separador()
    pos = 3
    con_error = introducir_error(codificado, pos)
    mostrar_bits(con_error, f"Recibido (bit {pos} invertido)")
    ok_err, conteo_err, xr_err = verificar_paridad(con_error, par=True)
    print(f"  XOR total: {xr_err} | {'✅ OK' if ok_err else '❌ Error detectado!'}")
    print(f"  Resultado: {'✅ Sin error' if ok_err else '❌ ERROR DETECTADO → solicitar retransmisión'}")

    # Con 2 errores (no detectado)
    separador()
    print("  ⚠️  LIMITACIÓN: ERROR DE 2 BITS (no detectado)")
    separador()
    con_2err = introducir_error(introducir_error(codificado, 1), 4)
    mostrar_bits(con_2err, "Recibido (bits 1 y 4 invertidos)")
    ok_2, c2, xr_2 = verificar_paridad(con_2err, par=True)
    print(f"  XOR total: {xr_2} | Paridad: {'✅ correcta (FALSO POSITIVO)' if ok_2 else '❌ error'}")
    print(f"  ⚠️  Distancia 2 = pasa desapercibido (por diseño de paridad simple)")

    # ─── Paridad impar
    separador()
    print("  📌 PARIDAD IMPAR")
    separador()
    datos_impar = [1, 0, 0, 0, 0, 0, 0]
    cod_impar = codificar_paridad(datos_impar, par=False)
    mostrar_bits(datos_impar, "Datos (un 1)")
    mostrar_bits(cod_impar, "Codificado paridad impar")
    ok_i, _, _ = verificar_paridad(cod_impar, par=False)
    print(f"  Verificación: {'✅ correcta' if ok_i else '❌ error'}")

    # ─── Paridad entrelazada
    separador()
    print("  📌 PARIDAD ENTRELAZADA — DETECCIÓN DE RÁFAGAS")
    separador()

    texto = "Net"  # 3 chars ASCII = 3*8 = 24 bits
    bits_texto = []
    for c in texto:
        b = format(ord(c), '08b')
        bits_texto.extend([int(x) for x in b])

    n_cols = 7
    print(f"  Texto: '{texto}'  →  {len(bits_texto)} bits (padded a múltiplo de {n_cols})")

    bits_datos = bits_texto[:21]  # 3 filas × 7 cols
    transmitidos, paridades, matriz = codificar_paridad_entrelazada(bits_datos, n_cols)
    mostrar_matriz(matriz, f"Matriz de datos ({len(matriz)}×{n_cols}):", paridades)

    # Verificar sin error
    ok_e, _, _, _ = verificar_paridad_entrelazada(transmitidos, n_cols, len(matriz))
    print(f"\n  Verificación sin error: {'✅ Correcto' if ok_e else '❌ Error'}")

    # Ráfaga de error longitud 7
    separador()
    print(f"  ⚠️  RÁFAGA DE ERROR (longitud {n_cols} bits, posición 7)")
    separador()
    datos_parte = list(transmitidos[:len(bits_datos)])
    datos_con_rafaga = introducir_rafaga(datos_parte, 7, n_cols)
    transmitidos_err = datos_con_rafaga + list(transmitidos[len(bits_datos):])

    mostrar_bits(bits_datos[:n_cols * 2], "Datos originales (14 bits)")
    mostrar_bits(datos_con_rafaga[:n_cols * 2], "Con ráfaga (14 bits)")

    ok_r, cols_err, par_calc, par_recv = verificar_paridad_entrelazada(transmitidos_err, n_cols, len(matriz))
    nueva_mat = organizar_en_matriz(datos_con_rafaga, n_cols)
    mostrar_matriz(nueva_mat, "Matriz recibida con ráfaga:", par_calc, errores_col=[c for c in cols_err])
    print(f"\n  Columnas con error: {[c+1 for c in cols_err]}")
    print(f"  {'❌ Ráfaga detectada!' if not ok_r else '⚠️ No detectado'}")
    print(f"  La ráfaga afecta max 1 bit por columna → siempre detectado ✓")

    # ─── Pruebas automáticas
    pruebas_automaticas()

    print("\n" + "═" * 62)
    print("  FIN — Paridad procesada a nivel de bits (XOR puro)")
    print("═" * 62 + "\n")


if __name__ == "__main__":
    main()
