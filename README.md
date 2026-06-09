# Battery Trading & Arbitrage Optimization

A Python-based Battery Energy Storage System (BESS) arbitrage optimization model using Pyomo and Gurobi.

## Overview

This project optimizes battery charging and discharging decisions to maximize electricity market arbitrage profit under perfect price foresight.

The model determines:

* When to charge the battery
* When to discharge the battery
* State of Charge (SoC) over time
* Maximum achievable arbitrage profit

## Features

* Linear Programming (LP) formulation
* Mixed Integer Linear Programming (MILP) option
* Battery efficiency modeling
* Power and energy constraints
* Terminal SoC constraint
* Visualization of results
* Compatible with Gurobi and other Pyomo solvers

## Technologies Used

* Python
* Pyomo
* Gurobi
* Pandas
* Matplotlib

## Installation

```bash
git clone https://github.com/MohdNematullah/battery-trading-arbitrage.git
cd battery-trading-arbitrage
```

Create virtual environment:

```bash
python -m venv .venv
```

Activate environment:

Windows

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install pyomo pandas matplotlib gurobipy
```

## Run

```bash
python battery_trading.py
```

## Model Formulation

Objective:

Maximize:

Profit = Revenue from Discharging − Cost of Charging

Subject to:

* Battery energy balance
* Power limits
* Energy capacity limits
* Initial SoC
* Terminal SoC

## Output

The model generates:

* Optimal charging schedule
* Optimal discharging schedule
* State of Charge profile
* Total arbitrage profit
* Visualization plots

## Example Use Cases

* Battery Energy Storage Systems (BESS)
* Energy Trading
* Electricity Markets
* Renewable Energy Integration
* Grid Optimization

## Future Improvements

* Day-Ahead Market Optimization
* Real-Time Market Participation
* Rolling Horizon Optimization
* Forecast-Based Dispatch
* Multi-Market Co-Optimization

## License

MIT License
