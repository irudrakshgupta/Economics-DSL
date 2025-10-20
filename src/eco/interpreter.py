from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List
import math
import pandas as pd
import matplotlib.pyplot as plt

from . import ast as A
from .runtime.units import Quantity, ONE
from .runtime import builtins as B


@dataclass
class RuntimeEnv:
    scalars: Dict[str, float]
    series: Dict[str, List[float]]
    datasets: Dict[str, pd.DataFrame]
    time: List[int]


class Interpreter:
    def __init__(self):
        self.env = RuntimeEnv(scalars={}, series={}, datasets={}, time=[])

    def eval_models(self, models: List[A.Model]) -> None:
        for m in models:
            self.eval_model(m)

    def eval_model(self, model: A.Model) -> None:
        simulate_years = 0
        plots: List[A.Plot] = []
        report: A.GenerateReport | None = None

        # First pass: gather directives and initial assignments
        for stmt in model.body:
            if isinstance(stmt, A.Simulate):
                simulate_years = stmt.years
            elif isinstance(stmt, A.Plot):
                plots.append(stmt)
            elif isinstance(stmt, A.GenerateReport):
                report = stmt
            elif isinstance(stmt, A.ImportDataset):
                df = pd.read_csv(stmt.path)
                self.env.datasets[stmt.alias] = df
            elif isinstance(stmt, A.Assignment):
                # initial scalar value
                val = self.eval_expr(stmt.expr)
                if isinstance(val, Quantity):
                    val = val.to_float()
                self.env.scalars[stmt.name] = float(val)

        # Simulation loop
        if simulate_years > 0:
            self.env.time = list(range(simulate_years))
            for t in range(simulate_years):
                # every assignment is re-evaluated per step, producing a series
                for stmt in model.body:
                    if isinstance(stmt, A.Assignment):
                        val = self.eval_expr(stmt.expr, t)
                        if isinstance(val, Quantity):
                            val = val.to_float()
                        series = self.env.series.setdefault(stmt.name, [])
                        series.append(float(val))
                        self.env.scalars[stmt.name] = float(val)

        # Plotting
        for pl in plots:
            if pl.variable in self.env.series:
                plt.figure()
                plt.plot(self.env.time, self.env.series[pl.variable], label=pl.variable)
                plt.xlabel("time")
                plt.ylabel(pl.variable)
                plt.legend()
                plt.tight_layout()
                plt.savefig(f"{pl.variable}.png")
                plt.close()

        # Report
        if report is not None:
            lines = [f"Model: {model.name}"]
            for k, v in self.env.scalars.items():
                lines.append(f"{k}: {v:.4f}")
            B.generate_report("report.pdf", f"EconomicsDSL Report: {model.name}", lines)

    def eval_expr(self, node: Any, t: int | None = None) -> Any:
        if isinstance(node, A.Number):
            return node.value
        if isinstance(node, A.Identifier):
            if t is not None and node.name in self.env.series and len(self.env.series[node.name]) > t:
                return self.env.series[node.name][t]
            return self.env.scalars.get(node.name, 0.0)
        if isinstance(node, A.BinaryOp):
            l = self.eval_expr(node.left, t)
            r = self.eval_expr(node.right, t)
            if node.op == "+":
                return l + r
            if node.op == "-":
                return l - r
            if node.op == "*":
                return l * r
            if node.op == "/":
                return l / r
            if node.op == "^":
                return l ** r
        if isinstance(node, A.UnaryOp):
            v = self.eval_expr(node.operand, t)
            return +v if node.op == "+" else -v
        if isinstance(node, A.IndexAccess):
            series = self.env.series.get(node.name, [])
            idx = (t or 0) + node.offset
            if 0 <= idx < len(series):
                return series[idx]
            # default to scalar if series not populated
            return self.env.scalars.get(node.name, 0.0)
        if isinstance(node, A.FunctionCall):
            name = node.name
            args = [self.eval_expr(a, t) for a in node.args]
            kwargs = {k: self.eval_expr(v, t) if isinstance(v, (A.Number, A.Identifier, A.BinaryOp, A.UnaryOp)) else v for k, v in node.kwargs.items()}
            # Builtins subset
            if name == "regress":
                # expects string formula and dataset name
                formula = node.args[0].value if isinstance(node.args[0], A.Number) else node.args[0]
                # simple interface: regress("y ~ x1 + x2", data=IMF)
                df = self.env.datasets[kwargs.get("data")]
                return B.regress(formula, df, method=str(kwargs.get("method", "OLS")))
            if name == "equilibrium":
                # not fully integrated into DSL expressions in MVP
                raise NotImplementedError("equilibrium callable in expressions not yet implemented")
            if name == "shock":
                return B.shock(float(args[0]), float(args[1]))
            if name == "optimize_policy":
                raise NotImplementedError("optimize_policy callable in expressions not yet implemented")
        return 0.0









