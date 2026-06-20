from .base import BaseGenerator

class MersenneTwister(BaseGenerator):
    name = "Mersenne Twister (MT19937)"
    description = (
        "Algoritmo estándar de generación de números pseudoaleatorios de 32 bits (MT19937).\n"
        "Inicializa un estado de 624 palabras de 32 bits a partir de la semilla,\n"
        "mezcla periódicamente el estado usando operaciones de bits ('twist'),\n"
        "y extrae cada número aplicando una transformación final de bits ('tempering')."
    )
    
    inputs = [
        {"name": "semilla", "label": "Semilla (X₀)", "type": "int", "default": "5489"},
        {"name": "iteraciones", "label": "Cantidad (N)", "type": "int", "default": "10"}
    ]
    
    columns = [
        ("iter", "Iteración (i)"),
        ("idx", "Índice Estado (index)"),
        ("raw", "Valor Crudo (Estado Xᵢ)"),
        ("tempered", "Valor Templado"),
        ("ri", "Número (rᵢ)")
    ]

    def generate(self, params):
        try:
            x0 = params.get("semilla")
            iteraciones = params.get("iteraciones", 10)
            
            if x0 is None or iteraciones is None:
                return False, [], "Parámetros inválidos.", []
                
            if x0 < 0:
                return False, [], "La semilla (X₀) debe ser un entero no negativo.", []

            if iteraciones <= 0:
                return False, [], "La cantidad de iteraciones (N) debe ser mayor a 0.", []
                
            # Inicializar el estado de 624 enteros de 32 bits
            state = [0] * 624
            state[0] = x0 & 0xffffffff
            for i in range(1, 624):
                state[i] = (1812433253 * (state[i-1] ^ (state[i-1] >> 30)) + i) & 0xffffffff
                
            index = 624
            
            def twist(st):
                for k in range(624):
                    y = (st[k] & 0x80000000) + (st[(k + 1) % 624] & 0x7fffffff)
                    st[k] = st[(k + 397) % 624] ^ (y >> 1)
                    if y & 1:
                        st[k] ^= 0x9908B0DF

            rows = []
            numbers = []
            
            for i in range(1, iteraciones + 1):
                if index >= 624:
                    twist(state)
                    index = 0
                    
                val_raw = state[index]
                
                # Tempering (templado)
                y = val_raw
                y ^= (y >> 11)
                y ^= ((y << 7) & 0x9D2C5680)
                y ^= ((y << 15) & 0xEFC60000)
                y ^= (y >> 18)
                
                # Normalización a [0, 1) dividiendo por 2^32
                ri = y / 4294967296.0
                
                rows.append({
                    "iter": str(i),
                    "idx": str(index),
                    "raw": f"0x{val_raw:08X} ({val_raw})",
                    "tempered": f"0x{y:08X} ({y})",
                    "ri": f"{ri:.6f}"
                })
                numbers.append(ri)
                
                index += 1
                
            return True, rows, None, numbers
            
        except Exception as e:
            return False, [], f"Error en el cálculo: {str(e)}", []
