# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
pip install -r requirements.txt
python main.py
```

Dependencies are declared in `requirements.txt` (`numpy` for the Game of Life and COVID projects, `matplotlib` for the COVID project's embedded plots). Third-party libraries are allowed — add what a project needs and list it in `requirements.txt`. The pseudorandom project (SimulaRand) still relies only on the standard library and Tkinter.

## Architecture

This repo is a **suite of simulation projects**. On launch, `AppShell` shows a home menu (`HomeView`) with one card per project; clicking an enabled card swaps the active view inside a shared `content_frame`, and each project view has a "← Volver al menú" button to return home. Projects are declared in the registry inside `gui/shell.py` (`id`, `name`, `description`, `factory(parent, on_back)`, `enabled`); disabled ones render as "Próximamente" cards.

Four projects are enabled: **SimulaRand** (`gui/app.py`), a Tkinter view for generating and statistically analyzing pseudorandom number sequences; **Juego de la Vida** (`gui/game_of_life.py`), Conway's cellular automaton on a toroidal grid rendered with a native `tk.Canvas` and stepped with numpy; **Simulación de COVID** (`gui/covid_sim.py`), a multi-state cellular automaton modeling epidemic spread, rendered with matplotlib embedded in Tkinter; and **Ruleta de Casino** (`gui/roulette_sim.py`), a roulette simulator with a manual play mode and a mass-simulation mode over automatic betting strategies. The registry has no disabled projects left.

### COVID Simulation (`gui/covid_sim.py` + `simulations/covid_model.py`)

Follows the same view contract as the other projects. The model/view split mirrors the rest of the repo:

- **`simulations/covid_model.py` — `CovidModel`**: Pure numpy logic, no GUI. Cell states `EMPTY/HEALTHY/INFECTED/RECOVERED/DEAD` (ints 0–4) on a toroidal grid, plus parallel `days_infected` and `quarantine_left` matrices. `step()` applies transition rules (Moore neighborhood via `np.roll`, vectorized): healthy→infected with prob `1-(1-p)^infected_neighbors`, infected→dead by `p_death`, infected→recovered after `recovery_time` days, recovered stays immune. Extra feature **quarantine**: newly infected cells may stop being contagious for `quarantine_time` days. `series()` returns per-day counts for the time-evolution chart.
- **`gui/covid_sim.py` — `CovidSimApp`**: Left sidebar with a parameter form (`PARAM_SPECS`), controls (Iniciar/Paso/Reiniciar/velocidad) and live counters; right side has two embedded matplotlib figures (`FigureCanvasTkAgg`) — the grid (`imshow` with a `ListedColormap`) and the SIR-like evolution curve. Animation runs via `container.after()`, like the Game of Life.

### Roulette Simulation (`gui/roulette_sim.py` + `simulations/roulette_model.py`)

Same view contract `(parent, on_back)` and model/view split as COVID.

- **`simulations/roulette_model.py` — `RouletteModel`**: Pure logic (numpy + stdlib). Two wheels, `EUROPEAN` (37 pockets, house edge 2.70%) and `AMERICAN` (38 pockets incl. `00`, represented internally as int `DOUBLE_ZERO=37`, house edge 5.26%), each with the real physical pocket order and red/black/green colors. `BET_SPECS` is the bet catalog with real payouts (pleno 35:1, dozens/columns 2:1, even-money bets 1:1); a `Bet` resolves `wins(number)`/`profit(...)`. Betting **strategies** (`FlatStrategy`, `MartingaleStrategy`, `DAlembertStrategy`, `FibonacciStrategy` in `STRATEGIES`) drive the auto-sim and only apply to `EVEN_MONEY_BETS`. `spin()` draws a pocket; `play_round(bet, amount)` is one manual round; `simulate(...)` runs a mass simulation that stops on bankruptcy.
- **`gui/roulette_sim.py` — `RouletteSimApp`**: Mode toggle (radio) between **Manual** (pick bet + amount, spin once) and **Simulación** (strategy runs N spins via `container.after()` with Paso/velocidad). Sidebar shows mode-specific param frames packed `before=self.ctrl_frame`. Right side: a matplotlib wheel drawing (`Wedge` pockets, winner highlighted) and a chart that shows the capital-evolution curve in sim mode or a per-number frequency histogram in manual mode.

### Shell / Navigation Layer

- **`gui/shell.py` — `AppShell`**: Owns the window (`root`), title, geometry, and applies the ttk theme once. Holds the project registry and swaps views via `show_home()` / `show_project(id)`, destroying the previous view's widgets first.
- **`gui/home.py` — `HomeView`**: 2-column grid of project cards built from the registry, using `styles.py` colors/fonts. Enabled cards are clickable (hover highlight) and call `on_select(id)`.
- A project view is any object whose constructor takes `(parent, on_back)` and packs itself into `parent`. `RandomGenApp` follows this contract: it builds inside its own `self.container` frame and renders the back button when `on_back` is provided.

### Plugin System

Algorithms are self-registering plugins. Adding a new generator requires two steps only:

1. Create `algorithms/<name>.py` subclassing `BaseGenerator`:
   - Class attributes: `name` (str), `description` (str), `inputs` (list of dicts), `columns` (list of tuples)
   - `generate(params: dict) -> (success: bool, rows: list[dict], error_msg: str|None, numbers: list[float])`
   - `inputs` dicts: `{"name", "label", "type": "int"|"float", "default"}`
   - `columns` tuples: `(col_id, display_label)` — `col_id` keys must match keys in `rows` dicts

2. Import and append the class to `ALGORITHMS` in `algorithms/__init__.py`.

The GUI reads `ALGORITHMS` at startup and automatically renders the sidebar button, dynamic form, iteration table, and charts.

### GUI Layer (`gui/`)

- **`app.py` — `RandomGenApp`**: Orchestrator for the pseudorandom project view. Built by `AppShell` with `(parent, on_back)`; owns the layout and wires everything together. On algorithm switch it rebuilds `DynamicForm` and reconfigures `TreeviewTable`. On generate it calls `algo.generate()`, feeds rows to the table and `numbers` to `TabbedRightPanel`.
- **`components.py`**: Self-contained widgets — `Sidebar`, `DynamicForm` (auto-generated from `inputs`), `TreeviewTable` (dynamic columns), `CanvasPlotter` (native tk.Canvas, no matplotlib), `TabbedRightPanel` (switches between plot and stats).
- **`tests_panel.py` — `TestsPanel`**: Renders statistical test results as 2×2 card grid + frequency table. Calls pure functions from `algorithms/stats_tests.py`.
- **`styles.py`**: Single source of truth for the "Deep Slate & Teal" dark theme. All colors, fonts, and the ttk style configuration live here.

### Stats Tests (`algorithms/stats_tests.py`)

Pure functions with no GUI dependency. Four tests: Mean (Z-test), Variance (χ²), Chi-Square Uniformity, Kolmogorov-Smirnov. Each returns a dict with `passed: bool` and the relevant statistics. KS uses exact table values for N ≤ 35 and the asymptotic formula beyond that. Chi-square critical values use Wilson-Hilferty approximation.

### Data Flow

```
ALGORITHMS list
    └─ Sidebar button
         └─ on_algorithm_changed() → rebuilds DynamicForm + TreeviewTable columns
              └─ "Generar" button → DynamicForm.get_values() → algo.generate()
                   ├─ rows → TreeviewTable.populate()
                   └─ numbers → TabbedRightPanel.update_data()
                        ├─ CanvasPlotter (Scatter 2D or Time Series)
                        └─ TestsPanel.set_numbers() → "Ejecutar Pruebas" → stats_tests.*
```
