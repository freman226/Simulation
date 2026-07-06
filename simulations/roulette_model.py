"""
Modelo de una ruleta de casino.

Lógica pura (numpy + biblioteca estándar), sin dependencias de GUI. La vista
(gui/roulette_sim.py) construye un RouletteModel, gira la rueda y resuelve
apuestas, ya sea de forma manual (una ronda) o mediante una simulación masiva
con una estrategia de apuesta automática.

Dos tipos de rueda:
    EUROPEA    37 casillas (0-36), un solo cero  -> ventaja de la casa 2.70 %
    AMERICANA  38 casillas (0-36 y '00'),         -> ventaja de la casa 5.26 %

El '00' de la rueda americana se representa internamente con el entero 37.
"""

import numpy as np

# --------------------------------------------------------------- tipos de rueda
EUROPEAN = "europea"
AMERICAN = "americana"

# Valor interno del doble cero (solo existe en la rueda americana).
DOUBLE_ZERO = 37

# Colores
RED = "red"
BLACK = "black"
GREEN = "green"

# Números rojos en la ruleta estándar; el resto (salvo los ceros) son negros.
RED_NUMBERS = frozenset({
    1, 3, 5, 7, 9, 12, 14, 16, 18,
    19, 21, 23, 25, 27, 30, 32, 34, 36,
})

# Orden físico de las casillas en la rueda, en sentido horario.
EUROPEAN_ORDER = [
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10,
    5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
]
AMERICAN_ORDER = [
    0, 28, 9, 26, 30, 11, 7, 20, 32, 17, 5, 22, 34, 15, 3, 24, 36, 13, 1,
    DOUBLE_ZERO, 27, 10, 25, 29, 12, 8, 19, 31, 18, 6, 21, 33, 16, 4, 23,
    35, 14, 2,
]


def color_of(number):
    """Color de una casilla dada por su valor interno (0-36, o 37 = '00')."""
    if number == 0 or number == DOUBLE_ZERO:
        return GREEN
    return RED if number in RED_NUMBERS else BLACK


def label_of(number):
    """Etiqueta legible de una casilla ('00' para el doble cero)."""
    return "00" if number == DOUBLE_ZERO else str(number)


# ------------------------------------------------------------------- apuestas
# Cada apuesta se define por un id, una etiqueta, el pago (a:1) y un predicado
# que indica si gana con el número que salió. Las apuestas externas (rojo,
# par, docena, ...) nunca ganan con 0 ni 00.

def _is_plain_number(n):
    return n != 0 and n != DOUBLE_ZERO


BET_SPECS = [
    ("red",     "Rojo",        1,  lambda n: color_of(n) == RED),
    ("black",   "Negro",       1,  lambda n: color_of(n) == BLACK),
    ("even",    "Par",         1,  lambda n: _is_plain_number(n) and n % 2 == 0),
    ("odd",     "Impar",       1,  lambda n: _is_plain_number(n) and n % 2 == 1),
    ("low",     "Falta (1-18)", 1, lambda n: _is_plain_number(n) and 1 <= n <= 18),
    ("high",    "Pasa (19-36)", 1, lambda n: _is_plain_number(n) and 19 <= n <= 36),
    ("dozen1",  "1ª docena (1-12)",  2, lambda n: _is_plain_number(n) and 1 <= n <= 12),
    ("dozen2",  "2ª docena (13-24)", 2, lambda n: _is_plain_number(n) and 13 <= n <= 24),
    ("dozen3",  "3ª docena (25-36)", 2, lambda n: _is_plain_number(n) and 25 <= n <= 36),
    ("column1", "Columna 1",   2, lambda n: _is_plain_number(n) and n % 3 == 1),
    ("column2", "Columna 2",   2, lambda n: _is_plain_number(n) and n % 3 == 2),
    ("column3", "Columna 3",   2, lambda n: _is_plain_number(n) and n % 3 == 0),
    ("straight", "Pleno (un número)", 35, None),  # predicado dinámico (ver Bet)
]

# Las apuestas que pagan 1:1 son las únicas válidas para las estrategias de
# progresión (Martingala, etc.), porque su lógica supone una apuesta "a doble".
EVEN_MONEY_BETS = ("red", "black", "even", "odd", "low", "high")


class Bet:
    """Una apuesta concreta: tipo y, para el pleno, el número elegido."""

    def __init__(self, bet_id, straight_number=None):
        spec = next((s for s in BET_SPECS if s[0] == bet_id), None)
        if spec is None:
            raise ValueError(f"Tipo de apuesta desconocido: {bet_id}")
        self.bet_id = bet_id
        self.label = spec[1]
        self.payout = spec[2]
        self._predicate = spec[3]
        self.straight_number = straight_number
        if bet_id == "straight" and straight_number is None:
            raise ValueError("La apuesta a pleno requiere un número.")

    def wins(self, number):
        """¿Gana esta apuesta con el número que salió?"""
        if self.bet_id == "straight":
            return number == self.straight_number
        return self._predicate(number)

    def profit(self, number, amount):
        """Ganancia neta (positiva si gana, -amount si pierde) para una ronda."""
        if self.wins(number):
            return amount * self.payout
        return -amount


# ----------------------------------------------------------------- estrategias
# Una estrategia decide cuánto apostar en la siguiente ronda en función del
# resultado anterior. Todas trabajan sobre apuestas a 1:1 (dinero parejo).

class FlatStrategy:
    """Apuesta plana: siempre el mismo monto base."""
    name = "Plana"

    def __init__(self, base_bet):
        self.base_bet = base_bet

    def next_bet(self):
        return self.base_bet

    def update(self, won):
        pass


class MartingaleStrategy:
    """Martingala: dobla tras perder, vuelve a la base tras ganar."""
    name = "Martingala"

    def __init__(self, base_bet):
        self.base_bet = base_bet
        self.current = base_bet

    def next_bet(self):
        return self.current

    def update(self, won):
        self.current = self.base_bet if won else self.current * 2


class DAlembertStrategy:
    """D'Alembert: +1 unidad tras perder, -1 tras ganar (sin bajar de la base)."""
    name = "D'Alembert"

    def __init__(self, base_bet):
        self.base_bet = base_bet
        self.current = base_bet

    def next_bet(self):
        return self.current

    def update(self, won):
        if won:
            self.current = max(self.base_bet, self.current - self.base_bet)
        else:
            self.current = self.current + self.base_bet


class FibonacciStrategy:
    """Fibonacci: avanza en la secuencia tras perder, retrocede 2 tras ganar."""
    name = "Fibonacci"

    def __init__(self, base_bet):
        self.base_bet = base_bet
        self.idx = 0
        self.seq = [1, 1]

    def _value(self):
        while len(self.seq) <= self.idx:
            self.seq.append(self.seq[-1] + self.seq[-2])
        return self.seq[self.idx] * self.base_bet

    def next_bet(self):
        return self._value()

    def update(self, won):
        if won:
            self.idx = max(0, self.idx - 2)
        else:
            self.idx += 1


STRATEGIES = {
    "flat": FlatStrategy,
    "martingale": MartingaleStrategy,
    "dalembert": DAlembertStrategy,
    "fibonacci": FibonacciStrategy,
}


# --------------------------------------------------------------------- modelo
class RouletteModel:
    """Ruleta de casino: gira la rueda y resuelve apuestas manuales o simuladas."""

    def __init__(self, wheel=EUROPEAN, initial_balance=1000.0, seed=None):
        self.wheel = wheel
        self.initial_balance = float(initial_balance)
        self.balance = float(initial_balance)
        self.rng = np.random.default_rng(seed)

        self.order = EUROPEAN_ORDER if wheel == EUROPEAN else AMERICAN_ORDER
        self.pockets = np.array(self.order, dtype=np.int16)

        # Historial de números que han salido y del capital tras cada giro.
        self.spins = []            # valores internos (0-36, 37='00')
        self.balance_history = [self.balance]

    # ------------------------------------------------------------ propiedades
    @property
    def n_pockets(self):
        return len(self.order)

    def house_edge(self):
        """Ventaja teórica de la casa para esta rueda (en tanto por uno)."""
        # Un cero (europea) -> 1/37; doble cero (americana) -> 2/38.
        zeros = 1 if self.wheel == EUROPEAN else 2
        return zeros / self.n_pockets

    # ---------------------------------------------------------------- giro
    def spin(self):
        """Gira la rueda y devuelve el número ganador (valor interno)."""
        number = int(self.rng.choice(self.pockets))
        self.spins.append(number)
        return number

    def play_round(self, bet, amount):
        """
        Modo manual: gira, resuelve la apuesta, actualiza el capital.
        Devuelve (numero_ganador, ganancia_neta).
        """
        number = self.spin()
        profit = bet.profit(number, amount)
        self.balance += profit
        self.balance_history.append(self.balance)
        return number, profit

    # ----------------------------------------------------------- simulación
    def simulate(self, n_spins, strategy_id, bet_id, base_bet, straight_number=None):
        """
        Corre una simulación masiva con una estrategia automática.

        Se detiene antes de tiempo si el capital no alcanza para la siguiente
        apuesta (quiebra). Devuelve un dict con el resultado para graficar.
        """
        strat_cls = STRATEGIES.get(strategy_id)
        if strat_cls is None:
            raise ValueError(f"Estrategia desconocida: {strategy_id}")
        strategy = strat_cls(base_bet)
        bet = Bet(bet_id, straight_number)

        balances = [self.balance]
        bankrupt_spin = None
        wins = 0
        losses = 0
        longest_loss_streak = 0
        loss_streak = 0
        peak = self.balance
        trough = self.balance

        for i in range(n_spins):
            stake = strategy.next_bet()
            if stake > self.balance:
                bankrupt_spin = i
                break

            number = self.spin()
            won = bet.wins(number)
            profit = bet.profit(number, stake)
            self.balance += profit
            balances.append(self.balance)

            if won:
                wins += 1
                loss_streak = 0
            else:
                losses += 1
                loss_streak += 1
                longest_loss_streak = max(longest_loss_streak, loss_streak)

            peak = max(peak, self.balance)
            trough = min(trough, self.balance)
            strategy.update(won)

        self.balance_history = balances
        total = wins + losses
        return {
            "balances": balances,
            "final_balance": self.balance,
            "peak": peak,
            "trough": trough,
            "wins": wins,
            "losses": losses,
            "win_rate": (wins / total) if total else 0.0,
            "longest_loss_streak": longest_loss_streak,
            "bankrupt_spin": bankrupt_spin,
            "spins_played": total,
        }

    # ----------------------------------------------------------- métricas
    def frequency(self):
        """Frecuencia observada de cada casilla a lo largo de los giros."""
        counts = {n: 0 for n in self.order}
        for n in self.spins:
            counts[n] += 1
        return counts

    def reset(self):
        """Reinicia capital e historial, conservando el tipo de rueda."""
        self.balance = self.initial_balance
        self.spins = []
        self.balance_history = [self.balance]
