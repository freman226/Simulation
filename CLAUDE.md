# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
python main.py
```

Zero external dependencies — only Python's standard library and Tkinter are required. No build step, no `pip install`.

## Architecture

This repo is a **suite of simulation projects**. On launch, `AppShell` shows a home menu (`HomeView`) with one card per project; clicking an enabled card swaps the active view inside a shared `content_frame`, and each project view has a "← Volver al menú" button to return home. Projects are declared in the registry inside `gui/shell.py` (`id`, `name`, `description`, `factory(parent, on_back)`, `enabled`); disabled ones render as "Próximamente" cards.

The first project, **SimulaRand**, is a Tkinter view for generating and statistically analyzing pseudorandom number sequences. The "Juego de la Vida" (Conway) project and two more are planned and currently disabled in the registry.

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
