from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Callable
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


def regress(formula: str, data: pd.DataFrame, method: str = "OLS") -> Dict[str, Any]:
    y_name, x_part = formula.split("~")
    y_name = y_name.strip()
    x_names = [x.strip() for x in x_part.split("+")]
    y = data[y_name]
    X = sm.add_constant(data[x_names])
    if method.upper() == "OLS":
        model = sm.OLS(y, X).fit()
        return {"params": model.params.to_dict(), "summary": str(model.summary())}
    raise ValueError(f"Unsupported regression method: {method}")


def equilibrium(prices: List[float], demand_fn: Callable[[float], float], supply_fn: Callable[[float], float]) -> Dict[str, float]:
    # Simple bisection to find p where demand(p) ~= supply(p)
    lo, hi = min(prices), max(prices)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if demand_fn(mid) > supply_fn(mid):
            lo = mid
        else:
            hi = mid
    p_star = 0.5 * (lo + hi)
    q_star = 0.5 * (demand_fn(p_star) + supply_fn(p_star))
    return {"price": p_star, "quantity": q_star}


def shock(value: float, percent_change: float) -> float:
    return value * (1.0 + percent_change / 100.0)


def optimize_policy(target_fn: Callable[[Dict[str, float]], float], constraints: Dict[str, tuple[float, float]], initial: Dict[str, float]) -> Dict[str, Any]:
    # Very simple coordinate descent for MVP
    current = dict(initial)
    step = {k: 0.1 * (constraints[k][1] - constraints[k][0]) for k in constraints}
    best_val = target_fn(current)
    for _ in range(100):
        improved = False
        for k, (lo, hi) in constraints.items():
            for direction in (+1, -1):
                trial = dict(current)
                trial[k] = min(hi, max(lo, trial[k] + direction * step[k]))
                val = target_fn(trial)
                if val < best_val:
                    current, best_val = trial, val
                    improved = True
        if not improved:
            break
        for k in step:
            step[k] *= 0.9
    return {"policy": current, "objective": best_val}


def simulate_expectations(series: List[float], agent_type: str, horizon: int) -> List[float]:
    if agent_type.lower() == "adaptive":
        out = []
        alpha = 1.0 / max(1, horizon)
        prev = series[0]
        for v in series:
            prev = prev + alpha * (v - prev)
            out.append(prev)
        return out
    elif agent_type.lower() == "rational":
        # naive proxy: future expectation equals last observed value
        return [series[-1]] * len(series)
    else:
        raise ValueError("Unknown agent_type")


def generate_report(pdf_path: str, title: str, summary_lines: List[str]) -> None:
    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica", 16)
    c.drawString(72, height - 72, title)
    c.setFont("Helvetica", 10)
    y = height - 100
    for line in summary_lines:
        c.drawString(72, y, line)
        y -= 14
        if y < 72:
            c.showPage()
            y = height - 72
    c.save()








