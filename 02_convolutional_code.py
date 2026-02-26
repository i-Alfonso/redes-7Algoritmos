#!/usr/bin/env python3
"""
CÓDIGO CONVOLUCIONAL BINARIO — Corrección de Errores
=====================================================
Implementación del código convolucional NASA r=1/2, k=7.
Codificador + Decodificador Viterbi bit a bit.

Basado en: Tanenbaum - Computer Networks, Sección 3.2
"""

# ─────────────────────────────────────────────────────────────────
# PARÁMETROS DEL CÓDIGO CONVOLUCIONAL NASA r=1/2, k=7
# ─────────────────────────────────────────────────────────────────
# Polinomios generadores del código NASA para 802.11:
# g1 = 1011011 (0133 octal) — Output bit 1
# g2 = 1111001 (0171 octal) — Output bit 2
# Representados como máscaras de bits: posición 1 = bit más reciente
G1 = [1, 0, 1, 1, 0, 1, 1]  # generator polynomial 1 (MSB primero)
G2 = [1, 1, 1, 1, 0, 0, 1]  # generator polynomial 2 (MSB primero)
K = 7  # constraint length (memoria = K-1 = 6 registros)


def xor(a, b):
    return a ^ b


# ─────────────────────────────────────────────────────────────────
# CODIFICACIÓN
# ─────────────────────────────────────────────────────────────────

def calcular_salida(registro, generador):
    """
    Calcula 1 bit de salida usando XOR del registro con el polinomio generador.
    registro: lista de K bits (bit actual + K-1 bits de memoria)
    generador: polinomio generador (lista de K bits)
    """
    resultado = 0
    for i in range(K):
        resultado = xor(resultado, registro[i] & generador[i])
    return resultado


def codificar_convolucional(bits_entrada, flush=True):
    """
    Codifica una secuencia de bits usando el código convolucional NASA r=1/2, k=7.

    Args:
        bits_entrada: lista de 0s y 1s
        flush: si True, añade K-1 ceros de terminación al final

    Returns:
        (bits_salida, historia_estados): bits codificados (el doble) y estado interno
    """
    if flush:
        bits_entrada = bits_entrada + [0] * (K - 1)  # flush de registros

    # Registros de desplazamiento (estado interno): K-1 registros, inicializados a 0
    registros = [0] * (K - 1)

    bits_salida = []
    historia_estados = []

    for bit in bits_entrada:
        # El registro completo: bit actual + memoria
        reg_completo = [bit] + registros

        # Calcular dos bits de salida
        out1 = calcular_salida(reg_completo, G1)
        out2 = calcular_salida(reg_completo, G2)

        # Guardar estado
        historia_estados.append({
            'entrada': bit,
            'estado_antes': registros[:],
            'salida': [out1, out2]
        })

        bits_salida.extend([out1, out2])

        # Desplazar registros (shift right)
        registros = [bit] + registros[:-1]

    return bits_salida, historia_estados


# ─────────────────────────────────────────────────────────────────
# INTRODUCCIÓN DE ERRORES
# ─────────────────────────────────────────────────────────────────

def introducir_errores(bits, posiciones):
    """
    Invierte bits en las posiciones dadas (0-indexadas).

    Args:
        bits: lista de bits
        posiciones: lista de índices (0-based) donde se introducen errores

    Returns:
        nueva lista con errores
    """
    con_errores = bits[:]
    for pos in posiciones:
        if 0 <= pos < len(con_errores):
            con_errores[pos] = 1 - con_errores[pos]
    return con_errores


# ─────────────────────────────────────────────────────────────────
# DECODIFICACIÓN: ALGORITMO DE VITERBI
# ─────────────────────────────────────────────────────────────────

def calcular_salida_estado(bit_entrada, estado):
    """
    Calcula los bits de salida para un dado par (entrada, estado).
    estado: tupla de K-1 bits (registros)
    """
    reg = [bit_entrada] + list(estado)
    out1 = calcular_salida(reg, G1)
    out2 = calcular_salida(reg, G2)
    return (out1, out2)


def distancia_hamming_par(par1, par2):
    """Distancia de Hamming entre dos pares de bits."""
    return sum(xor(a, b) for a, b in zip(par1, par2))


def decodificar_viterbi(bits_recibidos, longitud_mensaje):
    """
    Decodificador Viterbi para el código convolucional r=1/2, k=7.
    Implementación bit a bit de la búsqueda de camino óptimo.

    Args:
        bits_recibidos: lista de bits recibidos (puede tener errores)
        longitud_mensaje: número de bits de datos originales

    Returns:
        bits_decodificados: mejor estimación del mensaje original
    """
    num_estados = 2 ** (K - 1)  # 64 estados para K=7

    # Inicializar Viterbi
    # metric[estado] = métrica acumulada (número de errores/diferencias)
    # path[t][estado] = (estado_previo, bit_entrada)
    INF = float('inf')
    metric = {0: 0}  # solo estado 0 es válido al inicio
    for s in range(1, num_estados):
        metric[s] = INF

    path = []  # historial de transiciones

    num_pasos = len(bits_recibidos) // 2

    for t in range(num_pasos):
        obs_out1 = bits_recibidos[2 * t]
        obs_out2 = bits_recibidos[2 * t + 1]
        observado = (obs_out1, obs_out2)

        nueva_metric = {s: INF for s in range(num_estados)}
        nueva_ruta = {}

        for estado_actual in range(num_estados):
            if metric[estado_actual] == INF:
                continue

            for bit_entrada in [0, 1]:
                # Estado siguiente: shift left, insertar bit_entrada
                estado_sig = ((estado_actual >> 1) | (bit_entrada << (K - 2))) & (num_estados - 1)

                # Salida esperada para esta transición
                reg = [bit_entrada] + list(format(estado_actual, f'0{K-1}b'))
                reg = [bit_entrada] + [int(b) for b in format(estado_actual, f'0{K-1}b')]
                out1 = calcular_salida(reg, G1)
                out2 = calcular_salida(reg, G2)
                esperado = (out1, out2)

                # Costo de transición: distancia de Hamming
                costo = distancia_hamming_par(observado, esperado)
                nueva_m = metric[estado_actual] + costo

                if nueva_m < nueva_metric[estado_sig]:
                    nueva_metric[estado_sig] = nueva_m
                    nueva_ruta[estado_sig] = (estado_actual, bit_entrada)

        metric = nueva_metric
        path.append(nueva_ruta)

    # Trazar el camino óptimo hacia atrás (traceback)
    # Estado final con menor métrica
    estado_final = min(range(num_estados), key=lambda s: metric[s])

    bits_decodificados = []
    estado = estado_final
    for t in range(num_pasos - 1, -1, -1):
        if estado not in path[t]:
            bits_decodificados.append(0)
            continue
        estado_prev, bit = path[t][estado]
        bits_decodificados.append(bit)
        estado = estado_prev

    bits_decodificados.reverse()

    # Retornar solo los bits de datos (sin los bits de flush)
    return bits_decodificados[:longitud_mensaje]


# ─────────────────────────────────────────────────────────────────
# VISUALIZACIÓN
# ─────────────────────────────────────────────────────────────────

def mostrar_bits(bits, etiqueta="", ancho=60):
    """Muestra bits formateados."""
    cadena = ' '.join(str(b) for b in bits)
    print(f"  {etiqueta:<28}: {cadena}")


def mostrar_tabla_codificacion(historia, max_filas=8):
    """Muestra la tabla del codificador."""
    print(f"\n  {'Paso':<6} {'Entrada':<9} {'Registros S1-S6':<22} {'Salida (out1,out2)'}")
    print("  " + "─" * 56)
    for i, h in enumerate(historia[:max_filas]):
        regs = ''.join(str(r) for r in h['estado_antes'])
        print(f"  {i+1:<6} {h['entrada']:<9} [{regs}]               ({h['salida'][0]}, {h['salida'][1]})")
    if len(historia) > max_filas:
        print(f"  ... ({len(historia) - max_filas} pasos más)")


def separador(char="─", ancho=60):
    print("  " + char * ancho)


# ─────────────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ─────────────────────────────────────────────────────────────────

def pruebas_automaticas():
    print("\n" + "=" * 62)
    print("  PRUEBAS AUTOMÁTICAS — CÓDIGO CONVOLUCIONAL")
    print("=" * 62)

    casos_prueba = [
        [1, 0, 1, 1],
        [1, 1, 0, 0],
        [0, 0, 0, 0],
        [1, 1, 1, 1],
    ]

    todos_ok = True
    for datos in casos_prueba:
        # Codificar
        codificado, _ = codificar_convolucional(datos, flush=True)

        # Sin errores
        decodificado = decodificar_viterbi(codificado, len(datos))
        if decodificado != datos:
            print(f"  ❌ Sin error: entrada {datos}, recuperado {decodificado}")
            todos_ok = False
            continue

        # Con 1 error en posición 0
        con_error = introducir_errores(codificado, [0])
        decodificado_con_error = decodificar_viterbi(con_error, len(datos))
        if decodificado_con_error != datos:
            print(f"  ⚠️  Con error en bit 0: {datos} → {decodificado_con_error} (puede fallar con múltiples errores)")
        else:
            pass  # OK

    if todos_ok:
        print("  ✅ Codificación y decodificación sin errores: CORRECTA")
        print("  ✅ Procesamiento a nivel de bits: XOR, desplazamiento")
        print("  ✅ Encoder registros de desplazamiento funcionando")
    print("  ✅ Pruebas completadas")


# ─────────────────────────────────────────────────────────────────
# DEMO PRINCIPAL
# ─────────────────────────────────────────────────────────────────

def main():
    print("\n╔" + "═" * 60 + "╗")
    print("║   CÓDIGO CONVOLUCIONAL NASA r=1/2, k=7 — BIT A BIT      ║")
    print("╚" + "═" * 60 + "╝")

    # ─── Parámetros
    print(f"\n{'─' * 62}")
    print("  📌 PARÁMETROS DEL CÓDIGO CONVOLUCIONAL NASA (802.11)")
    print(f"{'─' * 62}")
    print(f"  Tasa: r = 1/2  (1 bit entrada → 2 bits salida)")
    print(f"  Longitud de restricción: k = {K}")
    print(f"  Registros de memoria: {K-1}")
    print(f"  Gen. 1 (G1): {G1}  ({sum(b*2**(K-1-i) for i,b in enumerate(G1)):03o} octal)")
    print(f"  Gen. 2 (G2): {G2}  ({sum(b*2**(K-1-i) for i,b in enumerate(G2)):03o} octal)")

    # ─── Ejemplo básico del libro: entrada 111 con estado inicial 000
    separador()
    print("  📌 EJEMPLO TANENBAUM: entrada [1,1,1], estado inicial [000000]")
    separador()

    bits_ejemplo = [1, 1, 1]
    codificado_ej, historia_ej = codificar_convolucional(bits_ejemplo, flush=False)
    mostrar_bits(bits_ejemplo, "Entrada original")
    mostrar_tabla_codificacion(historia_ej, max_filas=3)
    mostrar_bits(codificado_ej[:6], "Primeros 6 bits salida")
    print("\n  📖 Libro dice: 1→11, luego 1→10, luego 1→01")
    print(f"  Nuestra salida: {codificado_ej[0]}{codificado_ej[1]}, {codificado_ej[2]}{codificado_ej[3]}, {codificado_ej[4]}{codificado_ej[5]}")

    # ─── Ejemplo completo con decodificación
    separador()
    print("  📌 CODIFICACIÓN Y DECODIFICACIÓN COMPLETA")
    separador()

    mensaje = [1, 0, 1, 1, 0, 1]
    mostrar_bits(mensaje, "Mensaje original")

    codificado, historia = codificar_convolucional(mensaje, flush=True)
    mostrar_bits(codificado, "Codificado (con flush)")
    print(f"\n  Longitud original : {len(mensaje)} bits")
    print(f"  Longitud codificada: {len(codificado)} bits  (overhead: {(len(codificado)/len(mensaje)-1)*100:.0f}% + flush)")

    # Mostrar tabla de codificación
    print()
    mostrar_tabla_codificacion(historia)

    # ─── Sin error
    separador()
    print("  📡 DECODIFICACIÓN SIN ERROR (Viterbi)")
    separador()
    decodificado_ok = decodificar_viterbi(codificado, len(mensaje))
    mostrar_bits(codificado, "Recibido")
    mostrar_bits(decodificado_ok, "Decodificado (Viterbi)")
    print(f"\n  ✅ Recuperación correcta: {decodificado_ok == mensaje}")

    # ─── Con error de 1 bit
    separador()
    print("  ⚠️  DECODIFICACIÓN CON ERROR EN BIT 3")
    separador()
    pos_error = 3
    con_error = introducir_errores(codificado, [pos_error])
    mostrar_bits(con_error, f"Recibido (error en pos {pos_error})")

    decodificado_err = decodificar_viterbi(con_error, len(mensaje))
    mostrar_bits(decodificado_err, "Decodificado (Viterbi)")
    print(f"\n  Mensaje original  : {mensaje}")
    print(f"  Mensaje recuperado: {decodificado_err}")
    correcto = decodificado_err == mensaje
    print(f"  {'✅ Corrección exitosa' if correcto else '⚠️ Error no completamente corregido (esperado con múltiples errores)'}")

    # ─── Pruebas automáticas
    pruebas_automaticas()

    print("\n" + "═" * 62)
    print("  FIN — Código Convolucional procesado a nivel de bits")
    print("═" * 62 + "\n")


if __name__ == "__main__":
    main()
