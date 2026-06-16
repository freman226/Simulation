from .base import BaseGenerator

class MultiplicadorConstante(BaseGenerator):
    name = "Multiplicador Constante"
    description = (
        "Multiplica una semilla X_i de d dígitos por una constante fija (a) de k dígitos. "
        "El producto resultante se rellena con ceros a la izquierda a (d+k) dígitos, "
        "y se extraen los d dígitos del centro como la siguiente semilla X_i+1 para calcular r_i."
    )
    
    inputs = [
        {"name": "semilla", "label": "Semilla (X₀)", "type": "int", "default": "5735"},
        {"name": "constante", "label": "Multiplicador (a)", "type": "int", "default": "2654"},
        {"name": "iteraciones", "label": "Cantidad (N)", "type": "int", "default": "10"}
    ]
    
    columns = [
        ("iter", "Iteración (i)"),
        ("constante", "Constante (a)"),
        ("xi", "Semilla (Xᵢ)"),
        ("producto", "Producto (a × Xᵢ)"),
        ("centro", "Centro (Xᵢ₊₁)"),
        ("ri", "Número (rᵢ)")
    ]

    def generate(self, params):
        try:
            semilla_val = params.get("semilla")
            constante_val = params.get("constante")
            iteraciones = params.get("iteraciones", 10)
            
            if semilla_val is None or constante_val is None or iteraciones is None:
                return False, [], "Parámetros inválidos.", []
                
            d = len(str(semilla_val))
            k = len(str(constante_val))
            
            if d < 3 or k < 3:
                return False, [], "La semilla y el multiplicador deben tener al menos 3 dígitos.", []
                
            L = d + k
            semilla_actual = semilla_val
            rows = []
            numbers = []
            
            for i in range(1, iteraciones + 1):
                producto = constante_val * semilla_actual
                str_producto = str(producto).zfill(L)
                
                # Extraer el centro
                inicio = (len(str_producto) - d) // 2
                centro_str = str_producto[inicio : inicio + d]
                centro_val = int(centro_str)
                
                ri = centro_val / (10 ** d)
                
                rows.append({
                    "iter": str(i),
                    "constante": str(constante_val),
                    "xi": str(semilla_actual),
                    "producto": str_producto,
                    "centro": centro_str,
                    "ri": str(ri)
                })
                numbers.append(ri)
                
                semilla_actual = centro_val
                
                if semilla_actual == 0 and i < iteraciones:
                    rows.append({
                        "iter": "Info",
                        "constante": "-",
                        "xi": "-",
                        "producto": "-",
                        "centro": "-",
                        "ri": "El algoritmo degeneró a cero."
                    })
                    break
                    
            return True, rows, None, numbers
            
        except Exception as e:
            return False, [], f"Error en el cálculo: {str(e)}", []
