from .cuadrados_medios import CuadradosMedios
from .productos_medios import ProductosMedios
from .multiplicador_constante import MultiplicadorConstante
from .congruencial_lineal import CongruencialLineal
from .congruencial_multiplicativo import CongruencialMultiplicativo
from .mersenne_twister import MersenneTwister

# Lista de clases de generadores registrados en el sistema.
# Para agregar un nuevo algoritmo, simplemente impleméntalo y añádelo a esta lista.
ALGORITHMS = [
    CuadradosMedios,
    ProductosMedios,
    MultiplicadorConstante,
    CongruencialLineal,
    CongruencialMultiplicativo,
    MersenneTwister
]
