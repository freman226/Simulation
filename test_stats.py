import random
from algorithms.stats_tests import (
    run_mean_test,
    run_variance_test,
    run_chi_square_test,
    run_ks_test
)

def test_validation():
    # 1. Generar 100 números aleatorios usando random.random() de Python (deberían pasar la mayoría de pruebas)
    print("=== PROBANDO SECUENCIA UNIFORME IDEAL (N=100) ===")
    random.seed(42)  # para reproducibilidad
    uniform_sequence = [random.random() for _ in range(100)]
    
    alpha = 0.05
    
    mean_res = run_mean_test(uniform_sequence, alpha)
    print(f"Prueba de Promedio: Promedio={mean_res['mean']:.4f}, Z={mean_res['z_stat']:.4f}, Z-crítico={mean_res['z_critical']:.4f}, Pasó={mean_res['passed']}")
    
    var_res = run_variance_test(uniform_sequence, alpha)
    print(f"Prueba de Varianza: Varianza={var_res['variance']:.4f}, Chi2={var_res['chi2_stat']:.4f}, Intervalo=[{var_res['chi2_lower']:.4f}, {var_res['chi2_upper']:.4f}], Pasó={var_res['passed']}")
    
    chi2_res = run_chi_square_test(uniform_sequence, alpha)
    print(f"Prueba Chi-Cuadrada: Chi2={chi2_res['chi2_stat']:.4f}, Crítico={chi2_res['chi2_critical']:.4f}, Pasó={chi2_res['passed']}")
    
    ks_res = run_ks_test(uniform_sequence, alpha)
    print(f"Prueba K-S: D={ks_res['d_stat']:.4f}, Crítico={ks_res['d_critical']:.4f}, Pasó={ks_res['passed']}")
    print()
    
    # 2. Generar secuencia no uniforme (por ejemplo, todos constantes) - Deberían fallar
    print("=== PROBANDO SECUENCIA DEGENERADA CONSTANTE (N=100, r_i=0.5) ===")
    degenerate_sequence = [0.5 for _ in range(100)]
    
    mean_res_deg = run_mean_test(degenerate_sequence, alpha)
    print(f"Prueba de Promedio: Promedio={mean_res_deg['mean']:.4f}, Z={mean_res_deg['z_stat']:.4f}, Pasó={mean_res_deg['passed']}")
    
    var_res_deg = run_variance_test(degenerate_sequence, alpha)
    print(f"Prueba de Varianza: Varianza={var_res_deg['variance']:.4f}, Chi2={var_res_deg['chi2_stat']:.4f}, Pasó={var_res_deg['passed']}")
    
    chi2_res_deg = run_chi_square_test(degenerate_sequence, alpha)
    print(f"Prueba Chi-Cuadrada: Chi2={chi2_res_deg['chi2_stat']:.4f}, Pasó={chi2_res_deg['passed']}")
    
    ks_res_deg = run_ks_test(degenerate_sequence, alpha)
    print(f"Prueba K-S: D={ks_res_deg['d_stat']:.4f}, Pasó={ks_res_deg['passed']}")
    print()
    
    # 3. Generar secuencia sesgada (por ejemplo, concentrada en [0, 0.2])
    print("=== PROBANDO SECUENCIA SESGADA EN RANGO [0, 0.2] (N=100) ===")
    skewed_sequence = [random.uniform(0, 0.2) for _ in range(100)]
    
    mean_res_skew = run_mean_test(skewed_sequence, alpha)
    print(f"Prueba de Promedio: Promedio={mean_res_skew['mean']:.4f}, Z={mean_res_skew['z_stat']:.4f}, Pasó={mean_res_skew['passed']}")
    
    var_res_skew = run_variance_test(skewed_sequence, alpha)
    print(f"Prueba de Varianza: Varianza={var_res_skew['variance']:.4f}, Pasó={var_res_skew['passed']}")
    
    chi2_res_skew = run_chi_square_test(skewed_sequence, alpha)
    print(f"Prueba Chi-Cuadrada: Chi2={chi2_res_skew['chi2_stat']:.4f}, Pasó={chi2_res_skew['passed']}")
    
    ks_res_skew = run_ks_test(skewed_sequence, alpha)
    print(f"Prueba K-S: D={ks_res_skew['d_stat']:.4f}, Pasó={ks_res_skew['passed']}")

if __name__ == "__main__":
    test_validation()
