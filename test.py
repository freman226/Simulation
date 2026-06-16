def cuadrados_medios(semilla, cantidad):
    """
    Genera números pseudo-aleatorios usando el método de cuadrados medios.
    :param semilla: Número entero de 4 dígitos.
    :param cantidad: Cuántos números generar.
    """
    numeros_generados = []
    semilla_actual = semilla
    
    # Determinamos la cantidad de dígitos de la semilla original
    d = len(str(semilla))
    
    for _ in range(cantidad):
        # 1. Elevar al cuadrado
        cuadrado = semilla_actual ** 2
        
        # 2. Convertir a string y rellenar con ceros a la izquierda si es necesario
        # (Se requieren 2*d dígitos para extraer el centro correctamente)
        str_cuadrado = str(cuadrado).zfill(2 * d)
        
        # 3. Extraer el centro
        inicio = (len(str_cuadrado) - d) // 2
        centro = str_cuadrado[inicio : inicio + d]
        
        # Guardar y actualizar semilla
        numeros_generados.append(int(centro) / (10**d))
        semilla_actual = int(centro)
        
        # Detener si llegamos a 0 (degeneración)
        if semilla_actual == 0:
            print("El algoritmo ha degenerado a cero.")
            break
            
    return numeros_generados

# Prueba del algoritmo
semilla_inicial = 5735
resultados = cuadrados_medios(semilla_inicial, 10)

print(f"Generando números a partir de la semilla {semilla_inicial}:")
for i, num in enumerate(resultados):
    print(f"Iteración {i+1}: {num}")