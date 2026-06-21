import math

# Valores críticos para la distribución Normal Estándar
# Dos colas (para promedio y varianza)
Z_TWO_TAILED = {
    0.01: 2.5758,
    0.05: 1.9600,
    0.10: 1.6449
}

# Una cola (para Chi-cuadrada y Kolmogorov-Smirnov aproximado)
Z_ONE_TAILED = {
    0.01: 2.3263,
    0.05: 1.6449,
    0.10: 1.2816
}

# Tabla de valores críticos exactos para Kolmogorov-Smirnov (N <= 35)
KS_TABLE = {
    0.01: {
        1: 0.995, 2: 0.929, 3: 0.829, 4: 0.734, 5: 0.669, 6: 0.617, 7: 0.576, 8: 0.542, 9: 0.513, 10: 0.489,
        11: 0.468, 12: 0.449, 13: 0.432, 14: 0.418, 15: 0.404, 16: 0.392, 17: 0.381, 18: 0.371, 19: 0.361, 20: 0.352,
        25: 0.317, 30: 0.290, 35: 0.269
    },
    0.05: {
        1: 0.975, 2: 0.842, 3: 0.708, 4: 0.624, 5: 0.563, 6: 0.519, 7: 0.483, 8: 0.454, 9: 0.430, 10: 0.409,
        11: 0.391, 12: 0.375, 13: 0.361, 14: 0.349, 15: 0.338, 16: 0.327, 17: 0.318, 18: 0.309, 19: 0.301, 20: 0.294,
        25: 0.264, 30: 0.242, 35: 0.224
    },
    0.10: {
        1: 0.950, 2: 0.776, 3: 0.636, 4: 0.565, 5: 0.509, 6: 0.468, 7: 0.436, 8: 0.410, 9: 0.387, 10: 0.369,
        11: 0.352, 12: 0.338, 13: 0.325, 14: 0.314, 15: 0.304, 16: 0.295, 17: 0.286, 18: 0.278, 19: 0.271, 20: 0.265,
        25: 0.238, 30: 0.218, 35: 0.202
    }
}

def normal_cdf(z):
    """
    Función de Distribución Acumulada (CDF) para la distribución Normal Estándar.
    Usa la función de error matemática estándar math.erf.
    """
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

def get_z_critical(alpha):
    """Retorna el valor crítico Z de dos colas para un nivel de significancia dado."""
    return Z_TWO_TAILED.get(alpha, 1.9600)

def get_chi2_critical(df, alpha):
    """
    Calcula el valor crítico de Chi-cuadrada usando la aproximación de Wilson-Hilferty.
    df: grados de libertad (d.f.)
    alpha: nivel de significancia (se asume cola superior para pruebas de uniformidad y dos colas para varianza)
    """
    if df <= 0:
        return 0.0
    # Obtenemos el percentil Z correspondiente
    # Para una cola superior (Chi-cuadrada de uniformidad) o cola superior de varianza
    z_val = Z_ONE_TAILED.get(alpha, 1.6449)
    
    # Fórmula de Wilson-Hilferty
    term = 1.0 - (2.0 / (9.0 * df)) + z_val * math.sqrt(2.0 / (9.0 * df))
    return df * (term ** 3)

def get_chi2_critical_two_tailed(df, alpha):
    """
    Calcula los límites inferior y superior de Chi-cuadrada para la prueba de varianza (dos colas).
    Retorna (chi2_lower, chi2_upper).
    """
    if df <= 0:
        return (0.0, 0.0)
    # Z para alfa/2
    z_val = Z_TWO_TAILED.get(alpha, 1.9600)
    
    # Límite inferior (usa -Z)
    term_lower = 1.0 - (2.0 / (9.0 * df)) - z_val * math.sqrt(2.0 / (9.0 * df))
    chi2_lower = df * (term_lower ** 3) if term_lower > 0 else 0.0
    
    # Límite superior (usa +Z)
    term_upper = 1.0 - (2.0 / (9.0 * df)) + z_val * math.sqrt(2.0 / (9.0 * df))
    chi2_upper = df * (term_upper ** 3)
    
    return chi2_lower, chi2_upper

def get_ks_critical(n, alpha):
    """
    Retorna el valor crítico de Kolmogorov-Smirnov para N elementos y significancia alpha.
    Usa tablas exactas para N <= 35 y la aproximación asintótica para N > 35.
    """
    if alpha not in [0.01, 0.05, 0.10]:
        alpha = 0.05
        
    if n > 35:
        if alpha == 0.01:
            return 1.63 / math.sqrt(n)
        elif alpha == 0.10:
            return 1.22 / math.sqrt(n)
        else:
            return 1.36 / math.sqrt(n)
            
    table = KS_TABLE[alpha]
    if n in table:
        return table[n]
        
    # Interpolación lineal si no está el valor exacto en la tabla (ej. n=22)
    keys = sorted(table.keys())
    for i in range(len(keys) - 1):
        k1, k2 = keys[i], keys[i+1]
        if k1 < n < k2:
            v1, v2 = table[k1], table[k2]
            return v1 + (v2 - v1) * (n - k1) / (k2 - k1)
            
    return 1.36 / math.sqrt(n)


def run_mean_test(numbers, alpha=0.05):
    """
    Prueba de Promedio (Z-test de la media)
    H0: promedio = 0.5
    H1: promedio != 0.5
    """
    n = len(numbers)
    if n == 0:
        return {"passed": False, "error": "No hay números para analizar"}
        
    mean_val = sum(numbers) / n
    z_crit = get_z_critical(alpha)
    
    # Desviación estándar de la media teórica es 1 / sqrt(12 * n)
    z_stat = (mean_val - 0.5) * math.sqrt(12.0 * n)
    
    # Calcular p-valor exacto
    # CDF de |z_stat| es normal_cdf(abs(z_stat)). El p-valor a dos colas es 2 * (1 - CDF)
    p_val = 2.0 * (1.0 - normal_cdf(abs(z_stat)))
    
    passed = abs(z_stat) < z_crit
    
    return {
        "n": n,
        "mean": mean_val,
        "z_stat": z_stat,
        "z_critical": z_crit,
        "p_value": p_val,
        "passed": passed,
        "lower_limit": 0.5 - (z_crit / math.sqrt(12.0 * n)),
        "upper_limit": 0.5 + (z_crit / math.sqrt(12.0 * n))
    }


def run_variance_test(numbers, alpha=0.05):
    """
    Prueba de Varianza (Chi-cuadrada de dos colas para S^2 = 1/12)
    H0: varianza = 1/12 (aprox. 0.08333)
    H1: varianza != 1/12
    """
    n = len(numbers)
    if n < 2:
        return {"passed": False, "error": "Se requieren al menos 2 números para la varianza"}
        
    mean_val = sum(numbers) / n
    variance_val = sum((x - mean_val) ** 2 for x in numbers) / (n - 1)
    
    df = n - 1
    # Estadístico de prueba: chi2 = (n-1)*S^2 / (1/12) = 12 * df * S^2
    chi2_stat = 12.0 * df * variance_val
    
    chi2_lower, chi2_upper = get_chi2_critical_two_tailed(df, alpha)
    
    passed = chi2_lower <= chi2_stat <= chi2_upper
    
    return {
        "n": n,
        "variance": variance_val,
        "expected_variance": 1.0 / 12.0,
        "chi2_stat": chi2_stat,
        "chi2_lower": chi2_lower,
        "chi2_upper": chi2_upper,
        "passed": passed,
        "lower_limit": chi2_lower / (12.0 * df),
        "upper_limit": chi2_upper / (12.0 * df)
    }


def run_chi_square_test(numbers, alpha=0.05, k=10):
    """
    Prueba Chi-cuadrada de Uniformidad
    Divide el rango [0, 1) en k intervalos y compara las frecuencias.
    """
    n = len(numbers)
    if n == 0:
        return {"passed": False, "error": "No hay números para analizar"}
        
    expected_freq = n / k
    observed_freqs = [0] * k
    
    for num in numbers:
        # Forzar a caer dentro de [0, k-1]
        idx = min(int(num * k), k - 1)
        # Evitar negativos por si acaso
        idx = max(0, idx)
        observed_freqs[idx] += 1
        
    chi2_stat = 0.0
    bins_data = []
    
    for i in range(k):
        obs = observed_freqs[i]
        diff = obs - expected_freq
        diff_sq = diff ** 2
        contribution = diff_sq / expected_freq
        chi2_stat += contribution
        
        bins_data.append({
            "interval": f"[{i/k:.1f}, {(i+1)/k:.1f})",
            "observed": obs,
            "expected": expected_freq,
            "contribution": contribution
        })
        
    df = k - 1
    # Para chi-cuadrada de uniformidad, usamos la cola superior de la prueba de una cola
    chi2_crit = get_chi2_critical(df, alpha)
    passed = chi2_stat < chi2_crit
    
    return {
        "n": n,
        "k": k,
        "df": df,
        "chi2_stat": chi2_stat,
        "chi2_critical": chi2_crit,
        "passed": passed,
        "bins": bins_data
    }


def run_ks_test(numbers, alpha=0.05):
    """
    Prueba de Uniformidad Kolmogorov-Smirnov (K-S)
    Compara CDF empírica contra CDF teórica F(x) = x.
    """
    n = len(numbers)
    if n == 0:
        return {"passed": False, "error": "No hay números para analizar"}
        
    sorted_numbers = sorted(numbers)
    
    d_plus = 0.0
    d_minus = 0.0
    
    details = []
    for i, r in enumerate(sorted_numbers):
        i_1indexed = i + 1
        dp_i = (i_1indexed / n) - r
        dm_i = r - (i / n)
        
        if dp_i > d_plus:
            d_plus = dp_i
        if dm_i > d_minus:
            d_minus = dm_i
            
        # Guardar solo los primeros 10 y últimos 10 detalles para evitar saturar la memoria/UI en muestras grandes
        if n <= 20 or i < 10 or i >= n - 10:
            details.append({
                "index": i_1indexed,
                "r": r,
                "i_over_n": i_1indexed / n,
                "i_minus_1_over_n": i / n,
                "d_plus_i": dp_i,
                "d_minus_i": dm_i
            })
            
    d_stat = max(d_plus, d_minus)
    d_crit = get_ks_critical(n, alpha)
    passed = d_stat < d_crit
    
    return {
        "n": n,
        "d_plus": d_plus,
        "d_minus": d_minus,
        "d_stat": d_stat,
        "d_critical": d_crit,
        "passed": passed,
        "details": details
    }
