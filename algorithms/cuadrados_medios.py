from .base import BaseGenerator

class CuadradosMedios(BaseGenerator):
    name = "Cuadrados Medios"
    description = (
        "Eleva la semilla de d dígitos al cuadrado, rellena con ceros a la izquierda "
        "para obtener 2*d dígitos, y extrae los d dígitos del centro como la nueva semilla "
        "y base para el número pseudoaleatorio r_i."
    )
    
    inputs = [
        {"name": "semilla", "label": "Semilla (X₀)", "type": "int", "default": "5735"},
        {"name": "iteraciones", "label": "Cantidad (N)", "type": "int", "default": "10"}
    ]
    
    columns = [
        ("iter", "Iteración (i)"),
        ("semilla", "Semilla (Xᵢ)"),
        ("cuadrado", "Cuadrado (Xᵢ²)"),
        ("centro", "Centro (Xᵢ₊₁)"),
        ("ri", "Número (rᵢ)")
    ]

    def generate(self, params):
        try:
            semilla_val = params.get("semilla")
            iteraciones = params.get("iteraciones", 10)
            
            if semilla_val is None or iteraciones is None:
                return False, [], "Parámetros inválidos.", []
            
            semilla_str = str(semilla_val)
            d = len(semilla_str)
            
            if d < 3:
                return False, [], "La semilla debe tener al menos 3 dígitos para un correcto funcionamiento.", []
                
            semilla_actual = semilla_val
            rows = []
            numbers = []
            
            for i in range(1, iteraciones + 1):
                cuadrado = semilla_actual ** 2
                str_cuadrado = str(cuadrado).zfill(2 * d)
                
                # Extraer el centro
                inicio = (len(str_cuadrado) - d) // 2
                centro_str = str_cuadrado[inicio : inicio + d]
                centro_val = int(centro_str)
                
                ri = centro_val / (10 ** d)
                
                rows.append({
                    "iter": str(i),
                    "semilla": str(semilla_actual),
                    "cuadrado": str_cuadrado,
                    "centro": centro_str,
                    "ri": str(ri)
                })
                numbers.append(ri)
                
                semilla_actual = centro_val
                if semilla_actual == 0 and i < iteraciones:
                    # Se degenera a cero, agregamos advertencia en las filas
                    rows.append({
                        "iter": "Info",
                        "semilla": "-",
                        "cuadrado": "-",
                        "centro": "-",
                        "ri": "El algoritmo degeneró a cero."
                    })
                    break
                    
            return True, rows, None, numbers
            
        except Exception as e:
            return False, [], f"Error en el cálculo: {str(e)}", []
