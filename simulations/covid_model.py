"""
Modelo de autómata celular para la propagación de COVID.

Lógica pura (numpy), sin dependencias de GUI. La vista (gui/covid_sim.py)
construye un CovidModel con los parámetros del usuario, llama a step() en
cada paso de tiempo y lee grid / counts para dibujar.

Estados de cada celda:
    EMPTY      0  Espacio vacío (no hay persona)
    HEALTHY    1  Persona sana (susceptible)
    INFECTED   2  Persona infectada
    RECOVERED  3  Persona recuperada (inmune)
    DEAD       4  Persona fallecida

Reglas de transición aplicadas en cada paso (vecindad de Moore, toroidal):
    - Sana -> Infectada: probabilidad 1 - (1 - p_contagio) ** vecinos_infectados.
    - Infectada -> Fallecida: probabilidad p_fallecimiento cada día.
    - Infectada -> Recuperada: tras t_recuperacion días infectada (si no muere).
    - Recuperada: permanece inmune.

Extra (creatividad): CUARENTENA. Al infectarse, una persona entra en
cuarentena con probabilidad p_cuarentena; mientras dura, no contagia a sus
vecinos (modela aislamiento del caso detectado).
"""

import numpy as np

# Estados
EMPTY = 0
HEALTHY = 1
INFECTED = 2
RECOVERED = 3
DEAD = 4

STATE_NAMES = {
    EMPTY: "Vacío",
    HEALTHY: "Sano",
    INFECTED: "Infectado",
    RECOVERED: "Recuperado",
    DEAD: "Fallecido",
}


class CovidModel:
    """Autómata celular de propagación de COVID sobre una cuadrícula toroidal."""

    def __init__(
        self,
        rows=60,
        cols=60,
        density=0.6,
        initial_infected=5,
        p_contagion=0.25,
        recovery_time=14,
        p_death=0.02,
        quarantine_prob=0.0,
        quarantine_time=7,
        seed=None,
    ):
        self.rows = int(rows)
        self.cols = int(cols)
        self.density = float(density)
        self.initial_infected = int(initial_infected)
        self.p_contagion = float(p_contagion)
        self.recovery_time = int(recovery_time)
        self.p_death = float(p_death)
        self.quarantine_prob = float(quarantine_prob)
        self.quarantine_time = int(quarantine_time)

        self.rng = np.random.default_rng(seed)
        self.day = 0
        self.history = []  # lista de dicts con el recuento por estado y día

        self.grid = None
        self.days_infected = None      # días que lleva infectada cada celda
        self.quarantine_left = None    # días de cuarentena restantes (0 = no aislada)
        self.reset()

    # ------------------------------------------------------------------ setup
    def reset(self):
        """Reinicia la cuadrícula: distribuye población y siembra infectados."""
        self.day = 0
        self.history = []

        # Distribuir personas sanas según la densidad; el resto queda vacío.
        occupied = self.rng.random((self.rows, self.cols)) < self.density
        self.grid = np.where(occupied, HEALTHY, EMPTY).astype(np.int8)

        self.days_infected = np.zeros((self.rows, self.cols), dtype=np.int32)
        self.quarantine_left = np.zeros((self.rows, self.cols), dtype=np.int32)

        self._seed_infections()
        self._record()

    def _seed_infections(self):
        """Convierte en infectadas a 'initial_infected' personas sanas al azar."""
        healthy_idx = np.argwhere(self.grid == HEALTHY)
        if len(healthy_idx) == 0:
            return
        n = min(self.initial_infected, len(healthy_idx))
        chosen = self.rng.choice(len(healthy_idx), size=n, replace=False)
        for i in chosen:
            r, c = healthy_idx[i]
            self.grid[r, c] = INFECTED
            self.days_infected[r, c] = 0
            if self.rng.random() < self.quarantine_prob:
                self.quarantine_left[r, c] = self.quarantine_time

    # ----------------------------------------------------------------- lógica
    def _infected_neighbor_count(self):
        """Vecinos infectados (Moore, toroidal) que NO están en cuarentena."""
        contagious = ((self.grid == INFECTED) & (self.quarantine_left == 0)).astype(np.int16)
        neighbors = sum(
            np.roll(np.roll(contagious, dr, axis=0), dc, axis=1)
            for dr in (-1, 0, 1) for dc in (-1, 0, 1)
            if not (dr == 0 and dc == 0)
        )
        return neighbors

    def step(self):
        """Avanza un día aplicando las reglas de transición. Devuelve el recuento."""
        if self.is_finished():
            return self.counts()

        grid = self.grid
        new_grid = grid.copy()

        infected_mask = grid == INFECTED
        healthy_mask = grid == HEALTHY

        # --- Contagio: sanas con vecinos infectados ---
        neighbors = self._infected_neighbor_count()
        prob_infect = 1.0 - (1.0 - self.p_contagion) ** neighbors
        becomes_infected = healthy_mask & (self.rng.random(grid.shape) < prob_infect)

        # --- Evolución de las ya infectadas: muerte o recuperación ---
        dies = infected_mask & (self.rng.random(grid.shape) < self.p_death)
        recovers = infected_mask & (~dies) & (self.days_infected >= self.recovery_time)

        new_grid[dies] = DEAD
        new_grid[recovers] = RECOVERED
        new_grid[becomes_infected] = INFECTED

        # --- Actualizar contadores de tiempo ---
        # Las que siguen infectadas suman un día; las nuevas arrancan en 0.
        still_infected = infected_mask & (~dies) & (~recovers)
        self.days_infected = np.where(still_infected, self.days_infected + 1, 0).astype(np.int32)

        # Cuarentena: descontar un día a las aisladas y asignar a las nuevas.
        self.quarantine_left = np.maximum(self.quarantine_left - 1, 0)
        if self.quarantine_prob > 0:
            new_quarantine = becomes_infected & (self.rng.random(grid.shape) < self.quarantine_prob)
            self.quarantine_left = np.where(new_quarantine, self.quarantine_time, self.quarantine_left)

        self.grid = new_grid
        self.day += 1
        self._record()
        return self.counts()

    def is_finished(self):
        """La epidemia terminó cuando ya no quedan personas infectadas."""
        return not np.any(self.grid == INFECTED)

    # --------------------------------------------------------------- métricas
    def counts(self):
        return {
            "day": self.day,
            HEALTHY: int(np.count_nonzero(self.grid == HEALTHY)),
            INFECTED: int(np.count_nonzero(self.grid == INFECTED)),
            RECOVERED: int(np.count_nonzero(self.grid == RECOVERED)),
            DEAD: int(np.count_nonzero(self.grid == DEAD)),
        }

    def quarantine_count(self):
        """Número de personas infectadas que están actualmente en cuarentena."""
        return int(np.count_nonzero((self.grid == INFECTED) & (self.quarantine_left > 0)))

    def set_cell(self, r, c, state, quarantine=False):
        """Fija el estado de una celda (usado para marcar infectados con el mouse)."""
        self.grid[r, c] = state
        self.days_infected[r, c] = 0
        self.quarantine_left[r, c] = self.quarantine_time if quarantine else 0
        # Las ediciones manuales ocurren en el día 0; reescribe el registro inicial.
        self.history = [self.counts()]

    def _record(self):
        self.history.append(self.counts())

    def series(self):
        """Devuelve las series temporales por estado para graficar la evolución."""
        days = [h["day"] for h in self.history]
        return {
            "days": days,
            HEALTHY: [h[HEALTHY] for h in self.history],
            INFECTED: [h[INFECTED] for h in self.history],
            RECOVERED: [h[RECOVERED] for h in self.history],
            DEAD: [h[DEAD] for h in self.history],
        }
