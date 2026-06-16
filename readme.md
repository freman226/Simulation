# SimulaRand - Laboratorio de Números Pseudoaleatorios

**SimulaRand** es una interfaz de usuario interactiva y moderna construida en Python (Tkinter) diseñada para probar, calcular y visualizar la distribución de números pseudoaleatorios generados a partir de semillas insertadas por el usuario. 

La aplicación cuenta con una arquitectura desacoplada y basada en un registro de algoritmos, lo que permite escalarla y agregar nuevos generadores en cuestión de minutos.

---

## 🚀 Características Principales

*   **Tema Moderno Oscuro ("Deep Slate")**: Interfaz diseñada para reducir la fatiga visual con un diseño estilizado y acentos en verde azulado.
*   **Formularios Dinámicos**: Los campos de entrada se renderizan automáticamente en función de los parámetros requeridos por el algoritmo seleccionado.
*   **Visualizaciones Interactivas Nativas**: Gráficos integrados directamente en la UI utilizando `tk.Canvas` para evitar dependencias pesadas:
    *   **Dispersión 2D ($r_i$ vs $r_{i+1}$)**: Ideal para analizar la independencia visual y detectar patrones o correlaciones entre los números generados.
    *   **Serie de Tiempo ($i$ vs $r_i$)**: Permite observar secuencialmente cómo fluctúan los valores a lo largo del tiempo.
*   **Tabla de Resultados Detallada**: Muestra de forma tabular todos los pasos y operaciones matemáticas intermedias que se utilizaron para llegar a cada número.

---

## 🧮 Algoritmos Implementados

Actualmente, el laboratorio incluye soporte para:
1.  **Algoritmo de Cuadrados Medios**: Eleva la semilla de $d$ dígitos al cuadrado, la rellena con ceros a la izquierda a $2d$ dígitos y toma los $d$ dígitos del centro.
2.  **Algoritmo de Productos Medios**: Multiplica dos semillas $X_i$ y $X_{i+1}$ de $d$ dígitos y extrae la parte central del producto resultante para generar $X_{i+2}$.
3.  **Algoritmo de Multiplicador Constante**: Multiplica una semilla de $d$ dígitos por una constante $a$ de $k$ dígitos, extrayendo la sección central de longitud $d$ del producto.

---

## 🛠️ Requisitos e Instalación

Este proyecto fue desarrollado bajo la filosofía de **cero dependencias externas**, por lo que no es necesario instalar `matplotlib` ni otras librerías pesadas de graficado. Únicamente requiere de Python con Tkinter estándar (incluido por defecto en la mayoría de las instalaciones de Python).

### Cómo Ejecutar
Puedes arrancar la aplicación ejecutando cualquiera de los siguientes archivos:

```bash
python main.py
```


---

## 📈 Cómo Agregar un Nuevo Algoritmo (Escalabilidad)

Para agregar un nuevo algoritmo generador (por ejemplo, *Congruencial Lineal* o *Multiplicativo*):

1.  **Crea el archivo en la carpeta de algoritmos** (`algorithms/nombre_algoritmo.py`) heredando de `BaseGenerator`:
    ```python
    from .base import BaseGenerator

    class MiAlgoritmo(BaseGenerator):
        name = "Nombre del Algoritmo"
        description = "Descripción corta de cómo opera matemáticamente."
        
        inputs = [
            {"name": "semilla", "label": "Semilla (X₀)", "type": "int", "default": "1234"},
            {"name": "iteraciones", "label": "Cantidad (N)", "type": "int", "default": "10"}
        ]
        
        columns = [
            ("iter", "Iteración (i)"),
            ("formula", "Operación"),
            ("ri", "Número (rᵢ)")
        ]

        def generate(self, params):
            # Implementar lógica y retornar (success, rows_list, error_msg, numbers_list)
            ...
    ```
2.  **Regístralo en el archivo** `algorithms/__init__.py`:
    ```python
    from .mi_algoritmo import MiAlgoritmo

    ALGORITHMS = [
        ...
        MiAlgoritmo
    ]
    ```

¡La interfaz gráfica se encargará de crear el botón de navegación, generar el formulario con sus entradas validadas, estructurar la tabla y proyectar los gráficos de forma 100% automática!
