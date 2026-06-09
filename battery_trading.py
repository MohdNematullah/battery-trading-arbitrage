"""
Battery arbitrage (perfect foresight)

We choose charge/discharge each timestep to maximize arbitrage profit.

Key idea:
- LP version: allow charge and discharge variables, but do NOT enforce exclusivity (fast, simple).
- MILP option: add a binary to forbid simultaneous charge & discharge (more physical realism).

"""

import math
from typing import Sequence, Optional, Dict, Any, Tuple

import pyomo.environ as pyo
import pandas as pd
import matplotlib.pyplot as plt


def solve_battery_arbitrage(
    prices: Sequence[float],
    *,
    e_max_mwh: float = 1.0,
    p_max_mw: float = 0.5,
    roundtrip_eff: float = 0.90,
    soc0_mwh: float = 0.0,
    dt_hours: float = 1.0,
    enforce_terminal_soc: bool = True,
    no_simultaneous: bool = False,     # False => pure LP, True => MILP
    solver_name: str = "gurobi_direct", # or "gurobi", "appsi_highs", ...
    tee: bool = False,
    solver_options: Optional[Dict[str, Any]] = None,
) -> Tuple[pyo.ConcreteModel, Any, pd.DataFrame, float]:
    """
    Solve the perfect-foresight battery arbitrage problem.

    Returns:
      model, results, dataframe, total_profit
    """

    # -----------------------
    # Input validation
    # -----------------------
    prices = [float(p) for p in prices]
    if len(prices) == 0:
        raise ValueError("prices must contain at least 1 timestep.")
    if e_max_mwh <= 0:
        raise ValueError("e_max_mwh must be > 0.")
    if p_max_mw <= 0:
        raise ValueError("p_max_mw must be > 0.")
    if dt_hours <= 0:
        raise ValueError("dt_hours must be > 0.")
    if not (0 < roundtrip_eff <= 1.0):
        raise ValueError("roundtrip_eff must be in (0, 1].")
    if not (0 <= soc0_mwh <= e_max_mwh):
        raise ValueError("soc0_mwh must be within [0, e_max_mwh].")

    n = len(prices)

    # Common simplification: split round-trip eff into symmetric charge/discharge eff
    eta_c = math.sqrt(roundtrip_eff)
    eta_d = math.sqrt(roundtrip_eff)

    # -----------------------
    # Build Pyomo model
    # -----------------------
    m = pyo.ConcreteModel(name="battery_arbitrage")

    # Dispatch intervals: 0..n-1; SoC boundaries: 0..n
    m.T = pyo.RangeSet(0, n - 1)
    m.S = pyo.RangeSet(0, n)

    # Price parameter: mutable is nice for later modules (rolling horizon)
    m.price = pyo.Param(m.T, initialize={t: prices[t] for t in range(n)}, mutable=True)

    # Decision variables (grid-side power)
    m.p_charge = pyo.Var(m.T, domain=pyo.NonNegativeReals, bounds=(0.0, p_max_mw))
    m.p_discharge = pyo.Var(m.T, domain=pyo.NonNegativeReals, bounds=(0.0, p_max_mw))

    # State variable (energy in battery)
    m.soc = pyo.Var(m.S, domain=pyo.NonNegativeReals, bounds=(0.0, e_max_mwh))

    # Initial SoC
    m.soc[0].fix(soc0_mwh)

    # SoC dynamics: MW * h = MWh
    def soc_balance_rule(m, t):
        return m.soc[t + 1] == m.soc[t] + dt_hours * (
            eta_c * m.p_charge[t] - (1.0 / eta_d) * m.p_discharge[t]
        )
    m.soc_balance = pyo.Constraint(m.T, rule=soc_balance_rule)

    # Optional terminal SoC to avoid end-of-horizon artifacts
    if enforce_terminal_soc:
        m.terminal_soc = pyo.Constraint(expr=m.soc[n] == soc0_mwh)

    # Optional physical realism: forbid simultaneous charge/discharge (MILP)
    if no_simultaneous:
        m.is_charging = pyo.Var(m.T, domain=pyo.Binary)
        m.charge_gate = pyo.Constraint(
            m.T, rule=lambda m, t: m.p_charge[t] <= p_max_mw * m.is_charging[t]
        )
        m.discharge_gate = pyo.Constraint(
            m.T, rule=lambda m, t: m.p_discharge[t] <= p_max_mw * (1 - m.is_charging[t])
        )

    # Objective: maximize arbitrage revenue (sell - buy)
    m.profit = pyo.Objective(
        expr=sum(dt_hours * m.price[t] * (m.p_discharge[t] - m.p_charge[t]) for t in m.T),
        sense=pyo.maximize,
    )

    # -----------------------
    # Solve
    # -----------------------
    solver_kwds = {}
    # For gurobi_direct, manage_env=True lets us explicitly release the license afterward
    if solver_name == "gurobi_direct":
        solver_kwds["manage_env"] = True

    opt = pyo.SolverFactory(solver_name, **solver_kwds)
    if opt is None or not opt.available():
        raise RuntimeError(f"Requested solver '{solver_name}' is not available via Pyomo.")

    if solver_options:
        for k, v in solver_options.items():
            opt.options[k] = v

    try:
        results = opt.solve(m, tee=tee)
    finally:
        # Release resources if supported (especially helpful for gurobi_direct with manage_env=True)
        if hasattr(opt, "close"):
            try:
                opt.close()
            except Exception:
                pass

    # -----------------------
    # Extract solution
    # -----------------------
    rows = []
    for t in range(n):
        p_c = pyo.value(m.p_charge[t])
        p_d = pyo.value(m.p_discharge[t])
        soc_start = pyo.value(m.soc[t])
        soc_end = pyo.value(m.soc[t + 1])
        price = pyo.value(m.price[t])

        net_mw = p_d - p_c
        cash = dt_hours * price * net_mw


# Use curly braces {} so you can use strings with '$' as keys
        rows.append({
            "t": t,
            "price_$perMWh": price,
            "p_charge_MW": p_c,
            "p_discharge_MW": p_d,
            "soc_start_MWh": soc_start,
            "soc_end_MWh": soc_end,
            "net_MW": net_mw,
            "cashflow_$": cash,
        })

    df = pd.DataFrame(rows).set_index("t")
    total_profit = float(df["cashflow_$"].sum())

    return m, results, df, total_profit


def plot_solution(df: pd.DataFrame, title: str = "Battery arbitrage (perfect foresight)"):
    fig, ax = plt.subplots(3, 1, sharex=True, figsize=(10, 7))

    ax[0].plot(df.index, df["price_$perMWh"], marker="o")
    ax[0].set_ylabel("Price ($/MWh)")
    ax[0].set_title(title)

    ax[1].bar(df.index, df["p_charge_MW"], alpha=0.6, label="Charge (MW)")
    ax[1].bar(df.index, -df["p_discharge_MW"], alpha=0.6, label="Discharge (MW)")
    ax[1].axhline(0, linewidth=0.8)
    ax[1].set_ylabel("Power (MW)")
    ax[1].legend()

    soc_series = [df.loc[t, "soc_start_MWh"] for t in df.index] + [df.iloc[-1]["soc_end_MWh"]]
    ax[2].step(range(len(soc_series)), soc_series, where="post")
    ax[2].set_ylabel("SoC (MWh)")
    ax[2].set_xlabel("Timestep")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    #  24h price curve 
    prices = [
        15, 10, 20, 10, 18, 28, 55, 70, 60, 28, 20, 15,
        23, 17, 14, 30, 60, 70, 55, 40, 35, 30, 25, 20
    ]

    _, _, df, profit = solve_battery_arbitrage(
        prices,
        e_max_mwh=1.0,
        p_max_mw=0.5,
        roundtrip_eff=0.90,
        soc0_mwh=0.0,
        dt_hours=1.0,
        enforce_terminal_soc=True,
        no_simultaneous=False,        # set True to make it MILP
        solver_name="gurobi_direct",  # or "gurobi"
        tee=False,
    )

    print(df.round(3))
    print(f"\nTotal arbitrage profit: ${profit:,.2f}")

    plot_solution(df)