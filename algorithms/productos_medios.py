from .base import BaseGenerator

class ProductosMedios(BaseGenerator):
    name = "Productos Medios"
    description = (
        "Multiplica dos semillas X_i y X_i+1 de d dígitos. Rellena el producto "
        "con ceros a la izquierda a 2*d dígitos, extrae los d dígitos del centro "
        "como la nueva semilla X_i+2 y calcula r_i dividiendo por 10^d."
    )
    
    inputs = [
        {"name": "semilla0", "label": "Semilla 1 (X₀)", "type": "int", "default": "5015"},
        {"name": "semilla1", "label": "Semilla 2 (X₁)", "type": "int", "default": "5734"},
        {"name": "iteraciones", "label": "Cantidad (N)", "type": "int", "default": "10"}
    ]
    
    columns = [
        ("iter", "Iteración (i)"),
        ("xi", "Xᵢ"),
        ("xip1", "Xᵢ₊₁"),
        ("producto", "Producto (Xᵢ × Xᵢ₊₁)"),
        ("centro", "Centro (Xᵢ₊₂)" ),
        ("ri", "Número (rᵢ)")
    ]

    def generate(self, params):
        try:
            x0 = params.get("semilla0")
            x1 = params.get("semilla1")
            iteraciones = params.get("iteraciones", 10)
            
            if x0 is None or x1 is None or iteraciones is None:
                return False, [], "Parámetros inválidos.", []
                
            d = max(len(str(x0)), len(str(x1)))
            
            if d < 3:
                return False, [], "Las semillas deben tener al menos 3 dígitos para un correcto funcionamiento.", []
                
            x_prev = x0
            x_curr = x1
            rows = []
            numbers = []
            
            for i in range(1, iteraciones + 1):
                producto = x_prev * x_curr
                str_producto = str(producto).zfill(2 * d)
                
                # Extraer el centro
                inicio = (len(str_producto) - d) // 2
                centro_str = str_producto[inicio : inicio + d]
                centro_val = int(centro_str)
                
                ri = centro_val / (10 ** d)
                
                rows.append({
                    "iter": str(i),
                    "xi": str(x_prev),
                    "xip1": str(x_curr),
                    "producto": str_producto,
                    "centro": centro_str,
                    "ri": str(ri)
                })
                numbers.append(ri)
                
                # Actualizar para la siguiente iteración
                x_prev = x_curr
                x_curr = centro_val
                
                if x_curr == 0 and i < iteraciones:
                    rows.append({
                        "iter": "Info",
                        "xi": "-",
                        "xip1": "-",
                        "producto": "-",
                        "centro": "-",
                        "ri": "El algoritmo degeneró a cero."
                    })
                    break
                    
            return True, rows, None, numbers
            
        except Exception as e:
            return False, [], f"Error en el cálculo: {str(e)}", []
