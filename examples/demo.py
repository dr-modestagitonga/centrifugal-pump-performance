"""Run the example, print the results and save the figure in docs/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from pump_performance import efficiency, efficiency_uncertainty, fit_curve, simulate, total_head

RED, INK, GREY = "#7b1931", "#1a1b1e", "#8a8d93"
plt.rcParams.update(
    {
        "axes.prop_cycle": plt.cycler(color=[RED, INK, GREY]),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "legend.frameon": False,
        "font.size": 10,
    }
)

flow, suction, discharge, power = simulate(seed=1)
head = total_head(flow, suction, discharge, 0.08, 0.065, gauge_height=0.3)
eff = efficiency(flow, head, power)
curve = fit_curve(flow, head, eff)
q, h, e = curve.best_point()
print(f"best efficiency point: {1000 * q:.1f} L/s, {h:.1f} m, {100 * e:.0f}%")
print("pump used in the simulation: 9.0 L/s, 24.7 m, 72%")
qs, hs = curve.operating_point(static_head=10, resistance=1.2e5)
print(f"with the example system it runs at {1000 * qs:.1f} L/s and {hs:.1f} m")
u = efficiency_uncertainty(0.01, 0.01, 0.01, 0.001)
print(f"relative uncertainty of efficiency: {100 * u:.1f}%")
grid = np.linspace(0, flow.max(), 200)
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.plot(1000 * grid, curve.head(grid), color=INK, label="Pump head")
ax.plot(1000 * flow, head, "s", color=INK, mfc="none")
ax.plot(1000 * grid, 10 + 1.2e5 * grid**2, ":", color=GREY, label="System")
ax.plot(1000 * qs, hs, "D", color=GREY, label="Operating point")
ax.set(xlabel="Flow (L/s)", ylabel="Head (m)", ylim=(0, 40))
right = ax.twinx()
right.plot(1000 * grid, 100 * curve.efficiency(grid), color=RED, label="Efficiency")
right.plot(1000 * flow, 100 * eff, "o", color=RED)
right.set_ylabel("Efficiency (%)", color=RED)
right.set_ylim(0, 100)
ax.axvline(1000 * q, color=RED, lw=0.8, ls="--")
ax.set_title("Fitted pump curves (dashed line: best efficiency)")
handles = ax.get_legend_handles_labels()[0] + right.get_legend_handles_labels()[0]
ax.legend(handles=handles, loc="lower center", ncols=2)
out = Path(__file__).resolve().parents[1] / "docs" / "figure.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=150)
