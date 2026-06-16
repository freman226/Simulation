class BaseGenerator:
    """
    Clase base para todos los generadores de números pseudoaleatorios.
    Cada algoritmo debe heredar de esta clase e implementar sus métodos y atributos.
    """
    name = "Generador Base"
    description = "Descripción del generador."
    
    # Cada entrada es un dict con: name, label, type (int, float), default (str) y tooltip/placeholder
    inputs = []
    
    # Lista de tuplas (identificador, etiqueta de columna)
    columns = []

    def generate(self, params):
        """
        Genera la secuencia de números pseudoaleatorios.
        :param params: Diccionario con los parámetros de entrada validados.
        :return: Tupla (success, result_rows, error_message, numbers)
                 - success: bool
                 - result_rows: lista de diccionarios con las columnas calculadas
                 - error_message: str o None si todo salió bien
                 - numbers: lista de floats (los números r_i en [0, 1])
        """
        raise NotImplementedError("Cada generador debe implementar el método 'generate'")
