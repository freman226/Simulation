from .base import BaseGenerator

class CongruencialMultiplicativo(BaseGenerator):
    name = "Congruencial Multiplicativo"
    description = (
        "Genera números pseudoaleatorios utilizando la ecuación recursiva:\n"
        "X... = (a * X...) mod m\n"
        "y normaliza el resultado a r... = X... / (m - 1)."
    )
    
    inputs = [
        {"name": "semilla", "label": "Semilla (X₀)", "type": "int", "default": "5"},
        {"name": "multiplicador", "label": "Multiplicador (a)", "type": "int", "default": "5"},
        {"name": "modulo", "label": "Módulo (m)", "type": "int", "default": "32"},
        {"name": "iteraciones", "label": "Cantidad (N)", "type": "int", "default": "10"}
    ]
    
    columns = [
        ("iter", "Iteración (i)"),
        ("xi", "Valor Xᵢ"),
        ("operacion", "Operación: (a×Xᵢ) mod m"),
        ("xip1", "Valor Xᵢ₊₁"),
        ("ri", "Número (rᵢ)")
    ]

    def generate(self, params):
        try:
            x0 = params.get("semilla")
            a = params.get("multiplicador")
            m = params.get("modulo")
            iteraciones = params.get("iteraciones", 10)
            
            if x0 is None or a is None or m is None or iteraciones is None:
                return False, [], "Parámetros inválidos.", []
                
            if m <= 1:
                return False, [], "El módulo (m) debe ser estrictamente mayor que 1 para poder normalizar con (m - 1).", []
                
            if x0 <= 0 or a <= 0:
                return False, [], "La semilla (X₀) y el multiplicador (a) deben ser números enteros positivos mayores a cero.", []

            if iteraciones <= 0:
                return False, [], "La cantidad de iteraciones (N) debe ser mayor a 0.", []
                
            x_actual = x0
            rows = []
            numbers = []
            
            for i in range(1, iteraciones + 1):
                x_siguiente = (a * x_actual) % m
                ri = x_siguiente / (m - 1)
                
                rows.append({
                    "iter": str(i),
                    "xi": str(x_actual),
                    "operacion": f"({a} * {x_actual}) mod {m}",
                    "xip1": str(x_siguiente),
                    "ri": f"{ri:.6f}"
                })
                numbers.append(ri)
                
                x_actual = x_siguiente
                
            return True, rows, None, numbers
            
        except Exception as e:
            return False, [], f"Error en el cálculo: {str(e)}", []
