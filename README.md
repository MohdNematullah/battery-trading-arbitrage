# 🔋 Battery Trading & Arbitrage Optimization

A Python-based Battery Energy Storage System (BESS) optimization model that maximizes electricity market arbitrage profit using Pyomo and Gurobi.

## Overview

Battery Energy Storage Systems (BESS) create value by charging when electricity prices are low and discharging when prices are high. This project formulates the problem as an optimization model that determines the optimal charging and discharging schedule while respecting battery operational constraints.

The model helps answer:

* When should the battery charge?
* When should the battery discharge?
* How should the State of Charge (SoC) evolve over time?
* What is the maximum achievable arbitrage profit?

## Features

* Linear Programming (LP) formulation
* Optional Mixed Integer Linear Programming (MILP) formulation
* Battery efficiency modeling
* Power and energy capacity constraints
* State of Charge (SoC) tracking
* Terminal SoC constraint
* Optimization result visualization
* Compatible with Gurobi and other Pyomo-supported solvers

## Technologies Used

* Python
* Pyomo
* Gurobi
* Pandas
* Matplotlib

## Installation

Clone the repository:

```bash
git clone https://github.com/MohdNematullah/battery-trading-arbitrage.git
cd battery-trading-arbitrage
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment:

### Windows

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install pyomo pandas matplotlib gurobipy
```

## Run the Project

```bash
python battery_trading.py
```

## Optimization Model

### Objective

Maximize battery arbitrage profit:

**Profit = Revenue from Energy Sales − Cost of Energy Purchases**

### Subject to

* Battery energy balance constraints
* Charging and discharging power limits
* Battery energy capacity limits
* Round-trip efficiency losses
* Initial State of Charge constraints
* Terminal State of Charge constraints

## Output

The model generates:

* Optimal charging schedule
* Optimal discharging schedule
* State of Charge (SoC) profile
* Interval-level cash flows
* Total arbitrage profit
* Visualization of battery operations and market prices

## Example Applications

* Battery Energy Storage Systems (BESS)
* Electricity Market Trading
* Energy Analytics
* Renewable Energy Integration
* Grid Optimization
* Power Market Analysis

## Future Work

This project assumes perfect knowledge of future electricity prices (perfect foresight). In real-world energy markets, future prices are uncertain, making forecasting a critical component of battery trading strategies. A natural extension of this work would be to integrate machine learning-based electricity price forecasting models and optimize battery operations using predicted market conditions.

Additional enhancements could include rolling-horizon optimization for real-time decision making, battery degradation modeling, participation in multiple electricity markets, and integration with renewable energy sources such as solar and wind. These improvements would make the model more representative of real-world Battery Energy Storage System (BESS) operations and energy trading environments.

## License

MIT License
