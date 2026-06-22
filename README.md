# 🔋 Battery Trading & Arbitrage Optimization


A deterministic Battery Energy Storage System (BESS) optimization model that maximizes electricity-market arbitrage profit using Python, Pyomo, and Gurobi.

The battery charges during lower-price periods, stores energy, and discharges during higher-price periods. The optimization determines the most profitable dispatch schedule while respecting battery power limits, energy capacity, efficiency losses, State of Charge constraints, and an optional charge/discharge exclusivity constraint.

<p align="center">
  <img src="assets/battery_arbitrage_results.png" alt="Electricity prices, optimized battery charging and discharging, and State of Charge" width="950">
</p>

## Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Example Configuration](#example-configuration)
- [Optimization Model](#optimization-model)
- [LP and MILP Options](#lp-and-milp-options)
- [Installation](#installation)
- [Running the Project](#running-the-project)
- [Using the Model as a Python Function](#using-the-model-as-a-python-function)
- [Function Parameters](#function-parameters)
- [Outputs](#outputs)
- [Assumptions and Scope](#assumptions-and-scope)
- [Roadmap](#roadmap)
- [License](#license)

## Project Overview

Battery arbitrage captures value from differences in electricity prices over time:

1. Buy electricity and charge the battery when prices are relatively low.
2. Store the energy subject to battery efficiency and capacity constraints.
3. Discharge and sell electricity when prices are relatively high.
4. Maximize total gross trading profit over the optimization horizon.

This project uses perfect foresight, which means that all electricity prices are assumed to be known before dispatch decisions are made. The current implementation is therefore a deterministic benchmark for studying battery arbitrage logic and operational constraints.

## Key Features

- Linear Programming formulation for fast optimization
- Optional Mixed Integer Linear Programming formulation
- Grid-side charging and discharging decisions
- Battery energy-capacity and power-rating constraints
- State of Charge tracking at every interval boundary
- Round-trip efficiency losses
- Initial and optional terminal State of Charge constraints
- Interval-level cash-flow calculation
- Tabular results using Pandas
- Dispatch visualization using Matplotlib
- Gurobi solver integration through Pyomo
- Flexible solver selection through the function interface

## Example Configuration

The included 24-hour example uses the following battery and market assumptions:

| Parameter | Value |
|---|---:|
| Optimization horizon | 24 hours |
| Dispatch interval | 1 hour |
| Energy capacity | 1.0 MWh |
| Maximum charging power | 0.5 MW |
| Maximum discharging power | 0.5 MW |
| Round-trip efficiency | 90% |
| Initial State of Charge | 0.0 MWh |
| Terminal State of Charge | 0.0 MWh |
| Electricity-price representation | Single price signal |
| Forecast assumption | Perfect foresight |
| Default formulation | Linear Programming |

The 90% round-trip efficiency is divided symmetrically between charging and discharging:

$$
\eta_c = \eta_d = \sqrt{0.90} \approx 0.9487
$$

For the supplied price profile, the model produces a gross arbitrage profit of approximately **$100.68** before battery degradation, market fees, taxes, and other trading costs. The 24-interval problem solves in well under one second on the development machine.

## Optimization Model

### Sets and indices

- $t \in \{0, \ldots, T-1\}$: dispatch intervals
- $t \in \{0, \ldots, T\}$: State of Charge boundaries

### Parameters

| Symbol | Description | Unit |
|---|---|---|
| $\pi_t$ | Electricity price during interval $t$ | USD/MWh |
| $\Delta t$ | Interval duration | h |
| $E^{\max}$ | Battery energy capacity | MWh |
| $P^{\max}$ | Maximum charging or discharging power | MW |
| $\eta_c$ | Charging efficiency | p.u. |
| $\eta_d$ | Discharging efficiency | p.u. |

### Decision variables

| Symbol | Description | Unit |
|---|---|---|
| $P_t^{ch}$ | Grid-side charging power | MW |
| $P_t^{dis}$ | Grid-side discharging power | MW |
| $E_t$ | Battery State of Charge | MWh |
| $z_t$ | Optional binary charging-mode variable | binary |

### Objective function

The objective maximizes gross arbitrage profit:

$$
\max \sum_{t=0}^{T-1} \Delta t \cdot \pi_t
\left(P_t^{dis} - P_t^{ch}\right)
$$

Energy purchases are represented as a cost and energy sales are represented as revenue.

### State of Charge balance

$$
E_{t+1} = E_t + \Delta t
\left(\eta_c P_t^{ch} - \frac{P_t^{dis}}{\eta_d}\right)
$$

Charging adds energy after charging losses. Discharging removes more stored energy than the grid receives because of discharging losses.

### Power limits

$$
0 \leq P_t^{ch} \leq P^{\max}
$$

$$
0 \leq P_t^{dis} \leq P^{\max}
$$

### Energy-capacity limits

$$
0 \leq E_t \leq E^{\max}
$$

### Initial State of Charge

$$
E_0 = E^{initial}
$$

### Optional terminal State of Charge

When enabled, the final State of Charge is fixed to the initial value:

$$
E_T = E^{initial}
$$

This prevents artificial end-of-horizon profit from emptying energy that was not economically replenished within the modeled period.

## LP and MILP Options

The model supports two formulations through the `no_simultaneous` argument.

### Linear Programming

```python
no_simultaneous=False
```

The LP formulation allows both charging and discharging variables to be positive in the same interval. With positive prices and efficiency losses, simultaneous charging and discharging is generally uneconomic, but it is not explicitly prohibited by the model.

The LP option is fast, simple, and useful for initial analysis.

### Mixed Integer Linear Programming

```python
no_simultaneous=True
```

The MILP formulation introduces a binary variable and applies the following constraints:

$$
P_t^{ch} \leq P^{\max}z_t
$$

$$
P_t^{dis} \leq P^{\max}(1-z_t)
$$

This explicitly prevents simultaneous charging and discharging. It is the more physical option, particularly when modeling negative prices, additional market products, or operating conditions that could otherwise create artificial cycling.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/MohdNematullah/battery-trading-arbitrage.git
cd battery-trading-arbitrage
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install the Python dependencies

```bash
python -m pip install --upgrade pip
pip install pyomo==6.10.1 pandas matplotlib gurobipy
```

### 4. Confirm that Gurobi is available to Pyomo

A valid Gurobi installation and license are required for the default solver configuration. An academic license can be used by eligible users.

```bash
python -c "import pyomo.environ as pyo; print(pyo.SolverFactory('gurobi_direct').available())"
```

A successful configuration should print:

```text
True
```

PyCharm Community Edition was used as the development environment, but it is not required to run the project.

## Running the Project

Run the included example from the repository root:

```bash
python battery_trading.py
```

The script will:

1. Build the Pyomo optimization model.
2. Solve it with Gurobi.
3. Print the interval-level dispatch table.
4. Print total gross arbitrage profit.
5. Display the electricity-price, power-dispatch, and State of Charge plots.

Example terminal output ends with:

```text
Total arbitrage profit: $100.68
```

## Using the Model as a Python Function

The solver can also be imported into another Python script or notebook:

```python
from battery_trading import solve_battery_arbitrage, plot_solution

prices = [
    15, 10, 20, 10, 18, 28, 55, 70, 60, 28, 20, 15,
    23, 17, 14, 30, 60, 70, 55, 40, 35, 30, 25, 20,
]

model, results, dispatch, profit = solve_battery_arbitrage(
    prices,
    e_max_mwh=1.0,
    p_max_mw=0.5,
    roundtrip_eff=0.90,
    soc0_mwh=0.0,
    dt_hours=1.0,
    enforce_terminal_soc=True,
    no_simultaneous=False,
    solver_name="gurobi_direct",
    tee=False,
)

print(dispatch.round(3))
print(f"Total arbitrage profit: ${profit:,.2f}")
plot_solution(dispatch)
```

To enforce mutually exclusive charging and discharging, change:

```python
no_simultaneous=True
```

## Function Parameters

| Parameter | Default | Description |
|---|---:|---|
| `prices` | Required | Sequence of electricity prices in USD/MWh |
| `e_max_mwh` | `1.0` | Maximum battery energy capacity in MWh |
| `p_max_mw` | `0.5` | Maximum charging and discharging power in MW |
| `roundtrip_eff` | `0.90` | Round-trip efficiency in the interval `(0, 1]` |
| `soc0_mwh` | `0.0` | Initial battery State of Charge in MWh |
| `dt_hours` | `1.0` | Duration of each dispatch interval in hours |
| `enforce_terminal_soc` | `True` | Fix final State of Charge to its initial value |
| `no_simultaneous` | `False` | Use binary constraints to prevent simultaneous charging and discharging |
| `solver_name` | `"gurobi_direct"` | Pyomo solver interface |
| `tee` | `False` | Display detailed solver output |
| `solver_options` | `None` | Optional dictionary of solver-specific settings |

The function returns:

```python
model, results, dataframe, total_profit
```

## Outputs

### Dispatch DataFrame

The returned Pandas DataFrame contains one row per dispatch interval:

| Column | Description |
|---|---|
| `price_$perMWh` | Electricity price during the interval |
| `p_charge_MW` | Grid-side charging power |
| `p_discharge_MW` | Grid-side discharging power |
| `soc_start_MWh` | State of Charge at the start of the interval |
| `soc_end_MWh` | State of Charge at the end of the interval |
| `net_MW` | Discharging power minus charging power |
| `cashflow_$` | Interval sales revenue minus purchase cost |

### Visualization

The generated figure contains three panels:

1. Electricity price by timestep
2. Charging and discharging power
3. Battery State of Charge

In the dispatch chart, charging is plotted above zero and discharging is plotted below zero for visual clarity. Both optimization variables are nonnegative inside the mathematical model.

## Assumptions and Scope

The current version intentionally uses a compact formulation to focus on the core battery-arbitrage logic.

- Electricity prices are known perfectly in advance.
- All model inputs are deterministic.
- The battery interacts with one electricity-price signal.
- The market is represented using a single-bus assumption.
- Charging and discharging power limits are symmetric.
- Round-trip efficiency is fixed and split symmetrically.
- Battery capacity and power capability do not degrade over time.
- Battery cycling costs and degradation costs are excluded.
- Market fees, bid restrictions, taxes, and settlement rules are excluded.
- Ancillary services and reserve products are excluded.
- Network congestion, transmission losses, and nodal power flows are excluded.
- The objective represents gross energy-arbitrage profit, not total project profitability.

These assumptions make the project suitable as a transparent benchmark and a foundation for more advanced BESS trading models.

## Roadmap

Planned and potential extensions include:

- Sensitivity analysis for efficiency, energy capacity, and power rating
- Machine learning-based electricity-price forecasting
- Rolling-horizon optimization for real-time decision making
- Forecast-error evaluation and stochastic optimization
- Battery degradation and cycle-cost modeling
- Solar, wind, and behind-the-meter self-consumption integration
- Participation in energy, balancing, reserve, and ancillary-service markets
- Multi-market revenue stacking
- Negative-price and curtailment scenarios
- Multi-bus network and locational-price modeling
- Longer horizons with representative days or full-year simulations

## Technologies Used

- Python 3.14.2
- Pyomo 6.10.1
- Gurobi
- Pandas
- Matplotlib
- PyCharm Community Edition

## License

This project is licensed under the [MIT License].
