# SimulaRand - Laboratorio de Números Pseudoaleatorios

**SimulaRand** es una interfaz de usuario interactiva y moderna construida en Python (Tkinter) diseñada para generar, visualizar y analizar estadísticamente secuencias de números pseudoaleatorios a partir de semillas ingresadas por el usuario.

La aplicación está construida sobre una arquitectura de plugin basada en un registro de algoritmos, lo que permite agregar nuevos generadores en cuestión de minutos sin modificar la GUI.

---

## Características Principales

- **Tema Moderno Oscuro ("Deep Slate")**: Interfaz diseñada para reducir la fatiga visual con acentos en verde azulado.
- **Formularios Dinámicos**: Los campos de entrada se generan automáticamente a partir de los metadatos de cada algoritmo.
- **Tabla de Iteraciones Detallada**: Muestra todas las operaciones matemáticas intermedias de cada paso.
- **Visualizaciones Nativas** (sin matplotlib, usando `tk.Canvas`):
  - **Dispersión 2D** ($r_i$ vs $r_{i+1}$): para detectar patrones o correlaciones visuales.
  - **Serie de Tiempo** ($i$ vs $r_i$): para observar la fluctuación secuencial de los valores.
- **Panel de Pruebas Estadísticas**: Ejecuta 4 pruebas de uniformidad e independencia con nivel de significancia configurable (1%, 5%, 10%).

---

## Algoritmos Implementados (6)

### Métodos de Extracción Central

| Algoritmo | Descripción |
|---|---|
| **Cuadrados Medios** | Eleva $X_i$ al cuadrado, rellena a $2d$ dígitos con ceros y extrae los $d$ dígitos centrales. |
| **Productos Medios** | Multiplica $X_i \times X_{i+1}$, rellena a $2d$ dígitos y extrae los $d$ dígitos centrales como $X_{i+2}$. |
| **Multiplicador Constante** | Multiplica $X_i$ por una constante fija $a$, rellena a $d+k$ dígitos y extrae los $d$ dígitos centrales. |

### Métodos Congruenciales

| Algoritmo | Fórmula |
|---|---|
| **Congruencial Lineal** | $X_{i+1} = (a \cdot X_i + c) \mod m$ |
| **Congruencial Multiplicativo** | $X_{i+1} = (a \cdot X_i) \mod m$ |

### Estándar de la Industria

| Algoritmo | Descripción |
|---|---|
| **Mersenne Twister (MT19937)** | Estado de 624 palabras de 32 bits. Inicializa el estado desde la semilla, aplica operaciones de *twist* cada 624 números y una transformación de *tempering* en cada extracción. Normaliza dividiendo por $2^{32}$. |

---

## Pruebas Estadísticas (4)

El panel de pruebas se ejecuta sobre la secuencia generada y reporta **APROBADO / RECHAZADO** para cada hipótesis nula.

| Prueba | Hipótesis Nula | Estadístico |
|---|---|---|
| **Promedio** | $\bar{r} = 0.5$ | $Z_0 = (\bar{r} - 0.5)\sqrt{12n}$ |
| **Varianza** | $S^2 = 1/12$ | $\chi^2 = 12(n-1)S^2$ (dos colas) |
| **Chi-cuadrada de Uniformidad** | Distribución uniforme en $k=10$ intervalos | $\chi^2_0 = \sum (O_i - E_i)^2 / E_i$ |
| **Kolmogorov-Smirnov** | $F(x) = x$ (CDF uniforme) | $D = \max(D^+, D^-)$ |

Los valores críticos usan tablas exactas (KS para $N \leq 35$) y la aproximación de Wilson-Hilferty para Chi-cuadrada.

---

## Requisitos e Instalación

Este proyecto sigue la filosofía de **cero dependencias externas**. Solo requiere Python con Tkinter estándar (incluido en la mayoría de instalaciones de Python).

```bash
python main.py
```

---

## Agregar un Nuevo Algoritmo

1. **Crea el archivo** en `algorithms/nombre_algoritmo.py` heredando de `BaseGenerator`:

```python
from .base import BaseGenerator

class MiAlgoritmo(BaseGenerator):
    name = "Nombre del Algoritmo"
    description = "Descripción de cómo opera matemáticamente."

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
        # Retorna: (success: bool, rows: list[dict], error_msg: str|None, numbers: list[float])
        ...
```

2. **Regístralo** en `algorithms/__init__.py`:

```python
from .mi_algoritmo import MiAlgoritmo

ALGORITHMS = [
    ...,
    MiAlgoritmo
]
```

La GUI generará automáticamente el botón de navegación, el formulario de entrada, la tabla de iteraciones y los gráficos.

---

## Estructura del Proyecto

```
Calculadora/
├── main.py                          # Punto de entrada
├── algorithms/
│   ├── base.py                      # Clase BaseGenerator
│   ├── __init__.py                  # Registro ALGORITHMS
│   ├── cuadrados_medios.py
│   ├── productos_medios.py
│   ├── multiplicador_constante.py
│   ├── congruencial_lineal.py
│   ├── congruencial_multiplicativo.py
│   ├── mersenne_twister.py
│   └── stats_tests.py               # Pruebas estadísticas
└── gui/
    ├── app.py                       # Lógica principal (RandomGenApp)
    ├── components.py                # Sidebar, DynamicForm, TreeviewTable, TabbedRightPanel
    ├── styles.py                    # Tema "Deep Slate"
    └── tests_panel.py               # Panel de pruebas estadísticas
```

---

# Proyecto 4 — Simulación de COVID (Autómata Celular)

> Esta aplicación funciona como una **suite**: al iniciar se muestra un menú con
> una tarjeta por proyecto. Selecciona **Simulación de COVID** para abrir este
> proyecto y usa **← Volver al menú** para regresar.

Modela la propagación de una enfermedad sobre una cuadrícula donde **cada celda
es una persona**. En cada paso de tiempo (día) las celdas cambian de estado
según reglas simples aplicadas localmente, haciendo emerger la dinámica de una
epidemia.

![Simulación de COVID](docs/covid_sim.png)

## Estados de cada celda

| Estado | Color | Significado |
|--------|-------|-------------|
| Vacío | gris oscuro | No hay persona en la celda |
| Sano | teal | Persona susceptible de contagiarse |
| Infectado | rojo | Persona contagiada (contagia a sus vecinos) |
| En cuarentena | morado | Persona infectada y aislada (no contagia) |
| Recuperado | azul | Persona inmune |
| Fallecido | gris | Persona que murió por la enfermedad |

## Reglas de transición

Se usa la **vecindad de Moore** (8 vecinos) sobre una cuadrícula **toroidal**
(los bordes se enlazan). En cada día:

1. **Sano → Infectado**: una persona sana se contagia con probabilidad
   `1 − (1 − p_contagio) ^ (nº de vecinos infectados)`. A más vecinos
   infectados, mayor probabilidad de contagio.
2. **Infectado → Fallecido**: cada día una persona infectada puede morir con
   probabilidad `p_fallecimiento`.
3. **Infectado → Recuperado**: si no muere, tras `tiempo_de_recuperación` días
   pasa a recuperada.
4. **Recuperado**: permanece inmune (no vuelve a contagiarse).

**Extra — Cuarentena:** al infectarse, una persona entra en cuarentena con
probabilidad `prob_cuarentena` durante `duración_cuarentena` días. Mientras está
en cuarentena **no contagia** a sus vecinos, modelando el aislamiento del caso
detectado. Subir esta probabilidad reduce notablemente el pico de contagios.

## Parámetros configurables

Tamaño de la cuadrícula (N×N), densidad de población, número inicial de
infectados, probabilidad de contagio, tiempo de recuperación, probabilidad de
fallecimiento, probabilidad y duración de la cuarentena, y número de días a
simular.

## Selección de infectados con el mouse

Antes de iniciar la simulación (día 0) puedes elegir manualmente el foco inicial
haciendo clic sobre la cuadrícula:

- **Clic izquierdo** marca una celda como infectada.
- **Clic derecho** la devuelve a sana.

Una vez iniciada la simulación la edición se bloquea; usa **🔄 Reiniciar** para
volver a marcar.

## Resultados

- Contadores en vivo de personas sanas, infectadas, **en cuarentena**,
  recuperadas y fallecidas, más el día actual.
- **Curva de evolución temporal** con la cantidad de personas en cada estado a
  lo largo de los días.

## Controles

- **▶ Iniciar / ⏸ Pausar** — corre o detiene la animación.
- **⏭ Paso** — avanza un solo día.
- **🔄 Reiniciar** — vuelve a sembrar la población con los parámetros actuales.
- **Velocidad** — ajusta los días por segundo de la animación.

## Instalación y ejecución

Requiere **Python 3.10+**. La simulación de COVID añade dos dependencias
(`numpy` y `matplotlib`), declaradas en `requirements.txt`:

```bash
python -m venv .venv
.venv\Scripts\activate         # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python main.py
```

## Librerías utilizadas

- **numpy** — cuadrícula y aplicación vectorizada de las reglas de transición.
- **matplotlib** — render de la cuadrícula (`imshow`) y de la curva de evolución,
  embebido en Tkinter con `FigureCanvasTkAgg`.
- **tkinter** — interfaz gráfica (biblioteca estándar de Python).

## Archivos del proyecto 4

```
simulations/
  covid_model.py     # Lógica pura del autómata celular (numpy), sin GUI
gui/
  covid_sim.py       # Vista: parámetros, controles y gráficas matplotlib
```
