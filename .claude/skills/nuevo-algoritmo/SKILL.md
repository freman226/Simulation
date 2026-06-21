# Skill: Nuevo Algoritmo

Guía al usuario para implementar un nuevo generador de números pseudoaleatorios
en el proyecto SimulaRand (D:\USFA\Simulaciones\Calculadora).

## Cuándo se activa
Cuando el usuario escribe `/nuevo-algoritmo` o pide agregar un nuevo algoritmo generador.

## Pasos a seguir

### 1. Recopilar información
Antes de escribir código, pregunta al usuario:
- ¿Cuál es el nombre del algoritmo?
- ¿Cuál es la fórmula matemática que lo define?
- ¿Qué parámetros de entrada necesita (semilla, módulo, etc.)?

Si el usuario ya dio esa información en el mensaje, no preguntes de nuevo — úsala directamente.

### 2. Crear el archivo del algoritmo
Crea `algorithms/<nombre_snake_case>.py` heredando de `BaseGenerator`.

**Estructura obligatoria:**
```python
from .base import BaseGenerator

class NombreClase(BaseGenerator):
    name = "Nombre Legible"
    description = (
        "Descripción breve de la fórmula y normalización."
    )

    inputs = [
        # Cada entrada es un dict con: name, label, type ("int" o "float"), default (str)
        {"name": "semilla",     "label": "Semilla (X₀)",   "type": "int", "default": "..."},
        {"name": "iteraciones", "label": "Cantidad (N)",    "type": "int", "default": "10"},
        # ... más parámetros según el algoritmo
    ]

    columns = [
        # Lista de tuplas (id_columna, "Encabezado visible")
        ("iter",  "Iteración (i)"),
        ("xi",    "Valor Xᵢ"),
        # ... columnas intermedias relevantes
        ("ri",    "Número (rᵢ)")   # siempre la última
    ]

    def generate(self, params):
        try:
            # 1. Extraer parámetros
            x0         = params.get("semilla")
            iteraciones = params.get("iteraciones", 10)
            # ...

            # 2. Validaciones (devolver False con mensaje claro si falla)
            if iteraciones <= 0:
                return False, [], "N debe ser mayor a 0.", []

            # 3. Bucle de generación
            rows = []
            numbers = []
            x_actual = x0

            for i in range(1, iteraciones + 1):
                # Calcular siguiente valor con la fórmula del algoritmo
                x_siguiente = ...          # fórmula aquí
                ri = x_siguiente / ...     # normalización a [0, 1]

                rows.append({
                    "iter": str(i),
                    "xi":   str(x_actual),
                    # ... columnas intermedias
                    "ri":   f"{ri:.6f}"
                })
                numbers.append(ri)
                x_actual = x_siguiente

            return True, rows, None, numbers

        except Exception as e:
            return False, [], f"Error en el cálculo: {str(e)}", []
```

**Reglas importantes:**
- `ri` siempre debe ser un float en el rango [0, 1].
- `numbers` es la lista de esos floats — la usa el gráfico y las pruebas estadísticas.
- Las claves de `rows` deben coincidir exactamente con los ids de `columns`.
- Las validaciones deben retornar `(False, [], "mensaje", [])` con mensajes claros en español.

### 3. Registrar el algoritmo
Abrir `algorithms/__init__.py` y:
1. Agregar el import de la nueva clase.
2. Agregar la clase a la lista `ALGORITHMS`.

```python
from .nuevo_archivo import NombreClase   # añadir este import

ALGORITHMS = [
    ...,
    NombreClase   # añadir al final de la lista
]
```

### 4. Verificar
Después de crear los archivos, indicarle al usuario que puede ejecutar la app con:
```
python main.py
```
Y que el nuevo algoritmo aparecerá automáticamente en la barra lateral izquierda.

## Referencia rápida — algoritmos existentes
| Archivo | Clase | Fórmula |
|---|---|---|
| `cuadrados_medios.py` | `CuadradosMedios` | Xᵢ² → dígitos centrales |
| `productos_medios.py` | `ProductosMedios` | Xᵢ × Xᵢ₋₁ → dígitos centrales |
| `multiplicador_constante.py` | `MultiplicadorConstante` | Xᵢ × k → dígitos centrales |
| `congruencial_lineal.py` | `CongruencialLineal` | (a·Xᵢ + c) mod m |
| `congruencial_multiplicativo.py` | `CongruencialMultiplicativo` | (a·Xᵢ) mod m |
| `mersenne_twister.py` | `MersenneTwister` | MT19937 (stdlib random) |
