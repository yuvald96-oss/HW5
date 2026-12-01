# Heat Transfer Simulation

A desktop app that simulates heat conduction between two bodies, built with PySide6.
Course exercise: Practical Programming (Dr. Tal Alon).

## What it does
- Set the temperature of each body (0-200 °C) with a slider, and its mass and heat capacity with number fields.
- Give each body a heater (0-1000 W) that adds heat to it every second.
- Press **Start** to run the simulation: heat flows from the hotter body to the colder one. Without heaters it stops by itself at thermal equilibrium, when the temperatures are within 0.1 °C of each other. With a heater the temperatures keep rising, so it stops when a body reaches 200 °C. You can also press **Stop** at any time.
- Press **Graphs** to plot the temperature of each body over time, clear the graph, or export the run to a CSV file that opens in Excel.
- Press **About** for information about the project.

## The physics
The heat flow between the bodies is `I = σ · (T_other − T_self)`. In every time step `Δt` each body receives `ΔQ = I · Δt`, and its temperature changes by `ΔT = ΔQ / (m · c)`.

A heater with power `P` adds `P · Δt` more heat to its body in each step, so `ΔQ = (I + P) · Δt`.

## Run it
Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

    uv sync
    uv run Main.py

## Project structure
- `Main.py` - the main window and the simulation
- `Body.py` - the physical body class
- `about_window.py`, `graph_window.py` - the other windows
- `style.qss` - the application style
