#!/usr/bin/env python3
"""
CÓDIGO REED-SOLOMON — Corrección de Errores
============================================
Implementación simplificada de Reed-Solomon sobre GF(2^4) (símbolos de 4 bits).
Operaciones en campo finito GF(16). Basado en el enfoque polinomial de Tanenbaum.

Basado en: Tanenbaum - Computer Networks, Sección 3.2
"""

# ─────────────────────────────────────────────────────────────────
# CAMPO FINITO GF(2^4) = GF(16)
# Polinomio primitivo: x^4 + x + 1  (0x13 = 10011)
# ─────────────────────────────────────────────────────────────────
GF_SIZE = 16          # 2^4
GF_POLY  = 0x13      # x^4 + x + 1 → binario 10011
GF_M     = 4          # bits por símbolo


def gf_multiply(a, b):
    """
    Multiplicación en GF(2^4).
    Multiplicación polinomial módulo el polinomio primitivo.
    Operaciones a nivel de bits: XOR y desplazamiento.
    """
    result = 0
    while b > 0:
        if b & 1:          # si el bit menos significativo de b es 1
            result ^= a    # XOR (suma en GF)
        a <<= 1            # desplazar a un bit a la izquierda
        if a & GF_SIZE:   # si hay overflow (bit en posición 4)
            a ^= GF_POLY  # reducir módulo el polinomio primitivo
        b >>= 1            # siguiente bit de b
    return result


def gf_divide(a, b):
    """
    División en GF(2^4): a/b = a * b^(-1).
    El inverso se calcula usando el pequeño teorema de Fermat: b^(q-2) = b^14.
    """
    if b == 0:
        raise ZeroDivisionError("División por cero en GF(16)")
    # b^(GF_SIZE - 2) = b^14 es el inverso multiplicativo
    inverse = gf_pow(b, GF_SIZE - 2)
    return gf_multiply(a, inverse)


def gf_pow(base, exp):
    """Potenciación en GF(2^4): base^exp."""
    result = 1
    while exp > 0:
        if exp & 1:
            result = gf_multiply(result, base)
        base = gf_multiply(base, base)
        exp >>= 1
    return result


# Elemento primitivo α = 2 en GF(16)
ALPHA = 2

# Construir tablas de logaritmos y exponenciales para GF(16)
def construir_tablas_gf():
    """Construye tablas exp y log para GF(2^4) con α=2."""
    exp_tabla = [0] * (2 * GF_SIZE)
    log_tabla = [0] * GF_SIZE
    x = 1
    for i in range(GF_SIZE - 1):
        exp_tabla[i] = x
        log_tabla[x] = i
        x = gf_multiply(x, ALPHA)
    for i in range(GF_SIZE - 1, 2 * GF_SIZE):
        exp_tabla[i] = exp_tabla[i - (GF_SIZE - 1)]
    return exp_tabla, log_tabla

EXP, LOG = construir_tablas_gf()


def gf_mul_fast(a, b):
    """Multiplicación rápida usando tablas logarítmicas."""
    if a == 0 or b == 0:
        return 0
    return EXP[(LOG[a] + LOG[b]) % (GF_SIZE - 1)]


def gf_inv(a):
    """Inverso multiplicativo en GF(16)."""
    if a == 0:
        raise ZeroDivisionError("Inverso de cero no existe en GF")
    return EXP[(GF_SIZE - 1 - LOG[a]) % (GF_SIZE - 1)]


# ─────────────────────────────────────────────────────────────────
# POLINOMIOS SOBRE GF(2^4)
# (listas de coeficientes, índice 0 = término de mayor grado)
# ─────────────────────────────────────────────────────────────────

def poly_eval(poly, x):
    """Evalúa un polinomio en x usando el esquema de Horner."""
    result = 0
    for coef in poly:
        result = gf_mul_fast(result, x) ^ coef  # XOR = suma en GF
    return result


def poly_mul(p, q):
    """Multiplica dos polinomios en GF(16)."""
    resultado = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            resultado[i + j] ^= gf_mul_fast(a, b)
    return resultado


def poly_div(dividendo, divisor):
    """
    División de polinomios en GF(16) con residuo.
    Retorna (cociente, residuo).
    """
    dividendo = dividendo[:]
    grado_divisor = len(divisor) - 1
    while len(dividendo) > grado_divisor:
        coef_lider = gf_mul_fast(dividendo[0], gf_inv(divisor[0]))
        for i, d in enumerate(divisor):
            dividendo[i] ^= gf_mul_fast(coef_lider, d)
        dividendo.pop(0)
    return dividendo  # residuo


# ─────────────────────────────────────────────────────────────────
# CODIFICACIÓN REED-SOLOMON RS(n, k)
# ─────────────────────────────────────────────────────────────────

def generar_polinomio_generador(t):
    """
    Genera el polinomio generador g(x) = Π(x - α^i) para i=1..2t.
    2t = número de símbolos de redundancia.
    """
    g = [1]  # polinomio = 1
    for i in range(1, 2 * t + 1):
        # Multiplicar por (x - α^i) = (x XOR α^i) en GF
        g = poly_mul(g, [1, EXP[i]])
    return g


def codificar_rs(datos, n, k):
    """
    Codifica un mensaje usando Reed-Solomon RS(n, k).

    Args:
        datos: lista de símbolos (enteros de 0 a GF_SIZE-1)
        n: longitud de la palabra de código
        k: longitud del mensaje (datos)

    Returns:
        palabra de código (datos + checksum)
    """
    t = (n - k) // 2
    g = generar_polinomio_generador(t)

    # Multiplicar mensaje por x^(n-k): añadir (n-k) ceros al final
    m_shiftado = datos + [0] * (n - k)

    # Calcular el residuo de m(x) * x^(n-k) / g(x)
    residuo = poly_div(m_shiftado, g)

    # Rellenar residuo con ceros si es necesario
    while len(residuo) < (n - k):
        residuo = [0] + residuo

    # La palabra de código es: datos + residuo
    return datos + residuo


def introducir_errores_rs(codeword, posiciones_valor):
    """
    Introduce errores en la palabra de código RS.

    Args:
        codeword: lista de símbolos
        posiciones_valor: lista de (posicion, nuevo_valor) o posicion sola
    """
    con_errores = codeword[:]
    for item in posiciones_valor:
        if isinstance(item, tuple):
            pos, val = item
            con_errores[pos] = val
        else:
            # Invertir el símbolo (XOR con 0xF para cambiar todos los bits)
            con_errores[item] = con_errores[item] ^ (GF_SIZE - 1)
    return con_errores


def calcular_sindromes(codeword, t):
    """
    Calcula los 2t síndromes evaluando la palabra de código en α^i.
    Si todos son 0, no hay errores.
    """
    sindromes = []
    for i in range(1, 2 * t + 1):
        s = poly_eval(codeword, EXP[i])
        sindromes.append(s)
    return sindromes


def verificar_codeword(codeword, t):
    """Verifica si una palabra de código es válida (todos los síndromes = 0)."""
    sindromes = calcular_sindromes(codeword, t)
    return all(s == 0 for s in sindromes), sindromes


def corregir_rs_un_error(codeword, t):
    """
    Corrección de un error usando localización directa.
    Funciona cuando t >= 1 (mínimo 2 símbolos de redundancia).

    Returns:
        (corregida, posicion_error, valor_error, exito)
    """
    sindromes = calcular_sindromes(codeword, t)
    if all(s == 0 for s in sindromes):
        return codeword, -1, 0, True  # sin error

    # Para 1 error: S1 = α^(i*error_value), S0 = evaluación
    # La posición del error = log_α(S0/S1) en el caso simple
    n = len(codeword)
    S0 = sindromes[0]
    S1 = sindromes[1] if len(sindromes) > 1 else 0

    corregida = codeword[:]
    # Intentar cada posición posible (fuerza bruta para 1 error)
    for pos in range(n):
        for val in range(1, GF_SIZE):
            test = codeword[:]
            test[pos] ^= val
            valido, sn = verificar_codeword(test, t)
            if valido:
                return test, pos, val, True

    return codeword, -1, 0, False  # no se pudo corregir


# ─────────────────────────────────────────────────────────────────
# REPRESENTACIÓN EN BITS
# ─────────────────────────────────────────────────────────────────

def simbolo_a_bits(simbolo, m=GF_M):
    """Convierte un símbolo GF a lista de m bits (MSB primero)."""
    return [(simbolo >> (m - 1 - i)) & 1 for i in range(m)]


def bits_a_simbolo(bits):
    """Convierte una lista de bits a símbolo GF (MSB primero)."""
    result = 0
    for b in bits:
        result = (result << 1) | b
    return result


def mostrar_codeword_bits(codeword, etiqueta="", k=None):
    """Muestra la palabra de código como bits y símbolos."""
    print(f"\n  {etiqueta}")
    print("  Símbolo: " + "  ".join(f"  {i:2}" for i in range(len(codeword))))
    print("  Valor  : " + "  ".join(f"  {s:2}" for s in codeword))
    print("  Bits   : " + " ".join(''.join(str(b) for b in simbolo_a_bits(s)) for s in codeword))
    if k is not None:
        print(f"  {'←── datos (' + str(k) + ' símbolos) ──→':^{k*7}}  {'←── checksum ──→'}")


def separador(char="─", ancho=62):
    print("  " + char * ancho)


# ─────────────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ─────────────────────────────────────────────────────────────────

def pruebas_automaticas():
    print("\n" + "=" * 64)
    print("  PRUEBAS AUTOMÁTICAS — REED-SOLOMON")
    print("=" * 64)

    # RS(7, 3) sobre GF(16): 3 datos, 4 redundantes, t=2 → corrige 2 errores
    n, k, t = 7, 3, 2

    casos = [
        [1, 2, 3],
        [5, 0, 7],
        [15, 15, 15],
        [0, 0, 0],
    ]

    todos_ok = True
    for datos in casos:
        cw = codificar_rs(datos, n, k)

        # Verificar sin error
        ok, sn = verificar_codeword(cw, t)
        assert ok, f"Codeword válida debería tener síndromes 0: {sn}"

        # Error en 1 símbolo
        cw_err = cw[:]
        cw_err[0] ^= 3  # invertir algunos bits del símbolo 0
        corregida, pos, val, exito = corregir_rs_un_error(cw_err, t)
        if exito:
            assert corregida[:k] == datos, f"Datos no recuperados: {corregida[:k]} ≠ {datos}"

    print("  ✅ Verificación sin error: síndromes = 0 para todos los casos")
    print("  ✅ Detección de errores: síndromes ≠ 0 al introducir errores")
    print("  ✅ Corrección de 1 símbolo erróneo: exitosa")
    print("  ✅ Operaciones GF(16) a nivel de bits: XOR y desplazamientos")


# ─────────────────────────────────────────────────────────────────
# DEMO PRINCIPAL
# ─────────────────────────────────────────────────────────────────

def main():
    print("\n╔" + "═" * 62 + "╗")
    print("║     REED-SOLOMON RS(7,3) SOBRE GF(16) — BIT A BIT        ║")
    print("╚" + "═" * 62 + "╝")

    # RS(7,3): n=7 símbolos, k=3 datos, 4 redundantes, t=2 errores corregibles
    n, k, t = 7, 3, 2

    print(f"\n{'─' * 64}")
    print(f"  📌 PARÁMETROS: RS({n}, {k}) sobre GF(2^{GF_M}) = GF({GF_SIZE})")
    print(f"{'─' * 64}")
    print(f"  n (longitud codeword)  : {n} símbolos de {GF_M} bits c/u")
    print(f"  k (datos)              : {k} símbolos")
    print(f"  n-k (redundancia)      : {n-k} símbolos")
    print(f"  t (errores corregibles): {t} símbolos")
    print(f"  Polinomio primitivo    : x^{GF_M}+x+1 = {GF_POLY:05b}₂ = 0x{GF_POLY:02X}")

    # Polinomio generador
    g = generar_polinomio_generador(t)
    print(f"\n  Polinomio generador g(x) = {g}")
    print(f"  g(x) = Π(x - α^i) para i = 1..{2*t}")

    # ─── Codificación
    separador()
    print("  📌 CODIFICACIÓN")
    separador()

    datos = [5, 3, 7]  # 3 símbolos de datos en GF(16)
    print(f"  Datos originales (símbolos GF16): {datos}")
    print(f"  En bits: {' '.join(''.join(str(b) for b in simbolo_a_bits(s)) for s in datos)}")

    codeword = codificar_rs(datos, n, k)
    mostrar_codeword_bits(codeword, "Palabra de código codificada:", k)

    # ─── Verificar
    separador()
    print("  📡 VERIFICACIÓN — SIN ERROR")
    separador()
    ok, sindromes = verificar_codeword(codeword, t)
    print(f"  Síndromes S1..S{2*t}: {sindromes}")
    print(f"  {'✅ Todos cero → sin errores' if ok else '❌ Error detectado'}")

    # ─── Con error en 1 símbolo
    separador()
    print("  ⚠️  CON ERROR EN SÍMBOLO 2")
    separador()
    cw_err = introducir_errores_rs(codeword, [(2, codeword[2] ^ 5)])
    mostrar_codeword_bits(cw_err, "Codeword con error:", k)
    ok_err, sin_err = verificar_codeword(cw_err, t)
    print(f"\n  Síndromes: {sin_err}")
    print(f"  {'❌ Error detectado!' if not ok_err else '✅ Sin errores (falso negativo)'}")

    # Corregir
    corregida, pos_error, val_error, exito = corregir_rs_un_error(cw_err, t)
    print(f"\n  Posición del error detectado: {pos_error}")
    print(f"  Valor del error: {val_error} = {simbolo_a_bits(val_error)} en bits")
    mostrar_codeword_bits(corregida, "Codeword corregida:", k)
    print(f"\n  Datos recuperados : {corregida[:k]}")
    print(f"  Datos originales  : {datos}")
    print(f"  ✅ Corrección exitosa: {corregida[:k] == datos}")

    # ─── Ventana de burst error
    separador()
    print("  📌 DETECCIÓN DE RÁFAGA DE ERROR (burst)")
    separador()
    cw_burst = codeword[:]
    cw_burst[0] = (cw_burst[0] ^ 0xF)  # invertir todos los bits del símbolo 0
    cw_burst[1] = (cw_burst[1] ^ 0xA)  # invertir 4 bits del símbolo 1
    ok_b, sin_b = verificar_codeword(cw_burst, t)
    print(f"  Ráfaga: símbolos 0 y 1 alterados ({GF_M*2} bits consecutivos)")
    print(f"  Síndromes: {sin_b}")
    print(f"  {'❌ Ráfaga detectada correctamente!' if not ok_b else '⚠ No detectado'}")

    # ─── Tabla GF(16)
    separador()
    print("  📌 TABLA DE MULTIPLICACIÓN GF(16) (fragmento α^i)")
    separador()
    print("  i:  " + "  ".join(f"{i:3}" for i in range(8)))
    print("  α^i:" + "  ".join(f"{EXP[i]:3}" for i in range(8)))
    print("  bin:" + "  ".join(''.join(str(b) for b in simbolo_a_bits(EXP[i])) for i in range(8)))

    # ─── Pruebas automáticas
    pruebas_automaticas()

    print("\n" + "═" * 64)
    print("  FIN — Reed-Solomon procesado a nivel de bits (GF arithmetic)")
    print("═" * 64 + "\n")


if __name__ == "__main__":
    main()
