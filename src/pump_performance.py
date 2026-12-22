"""Head, efficiency and best efficiency point of a centrifugal pump from test readings.

SI units throughout: flow in m^3/s, pressure in Pa, power in W, speed in rev/min.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

G = 9.80665


def total_head(
    flow,
    suction_pa,
    discharge_pa,
    suction_bore: float,
    discharge_bore: float,
    gauge_height: float = 0.0,
    density: float = 998.2,
):
    """Total head (m) from pressures, pipe bores (m) and gauge height difference (m)."""
    if min(suction_bore, discharge_bore, density) <= 0:
        raise ValueError("bores and density must be positive")
    q = np.asarray(flow, dtype=float)
    pressure = (np.asarray(discharge_pa, dtype=float) - np.asarray(suction_pa)) / (density * G)
    speed_in = q / (np.pi * suction_bore**2 / 4)
    speed_out = q / (np.pi * discharge_bore**2 / 4)
    return pressure + (speed_out**2 - speed_in**2) / (2 * G) + gauge_height


def efficiency(flow, head, shaft_power, density: float = 998.2):
    """Water power divided by shaft power."""
    power = np.asarray(shaft_power, dtype=float)
    if np.any(power <= 0):
        raise ValueError("shaft power must be positive")
    result = density * G * np.asarray(flow, dtype=float) * np.asarray(head, dtype=float) / power
    if np.any(result > 1):
        raise ValueError("efficiency above 100%: check the units and the readings")
    return result


@dataclass(frozen=True)
class PumpCurve:
    """Fitted head and efficiency curves. Valid only within the tested flows."""

    head_fit: np.ndarray
    efficiency_fit: np.ndarray
    max_flow: float

    def head(self, flow):
        return np.polyval(self.head_fit, flow)

    def efficiency(self, flow):
        q = np.asarray(flow, dtype=float)
        return q * np.polyval(self.efficiency_fit, q)

    def best_point(self) -> tuple[float, float, float]:
        """Flow, head and efficiency at the best efficiency point."""
        q = np.linspace(0, self.max_flow, 20_001)
        e = self.efficiency(q)
        i = int(np.argmax(e))
        if i in (0, q.size - 1):
            raise ValueError("the best point lies outside the tested range: test at higher flow")
        return float(q[i]), float(self.head(q[i])), float(e[i])

    def operating_point(self, static_head: float, resistance: float) -> tuple[float, float]:
        """Where the pump meets a system needing ``static_head + resistance * flow**2``."""
        a, b, c = self.head_fit
        roots = np.roots([a - resistance, b, c - static_head])
        real = [r.real for r in roots if abs(r.imag) < 1e-12 and 0 < r.real <= self.max_flow]
        if not real:
            raise ValueError("the pump does not meet this system within the tested flows")
        q = float(max(real))
        return q, float(self.head(q))


def fit_curve(flow, head, efficiencies) -> PumpCurve:
    """Fit head as a quadratic, and efficiency as a cubic that is zero at zero flow."""
    q, h, e = (np.asarray(v, dtype=float) for v in (flow, head, efficiencies))
    if not q.shape == h.shape == e.shape or np.unique(q).size < 5:
        raise ValueError("at least five different flows with head and efficiency are needed")
    columns = np.column_stack([q**3, q**2, q])
    # Scaling keeps the least-squares problem well conditioned for small flows in m^3/s.
    scale = columns.max(axis=0)
    coefficients = np.linalg.lstsq(columns / scale, e, rcond=None)[0] / scale
    return PumpCurve(np.polyfit(q, h, 2), coefficients, float(q.max()))


def scale_speed(flow, head, power, speed: float, new_speed: float):
    """Affinity laws: flow, head and power at another speed for the same impeller."""
    if min(speed, new_speed) <= 0:
        raise ValueError("speeds must be positive")
    r = new_speed / speed
    return np.multiply(flow, r), np.multiply(head, r**2), np.multiply(power, r**3)


def efficiency_uncertainty(
    flow_rel: float, head_rel: float, torque_rel: float, speed_rel: float
) -> float:
    """Relative standard uncertainty of efficiency from those of the readings."""
    return float(np.sqrt(flow_rel**2 + head_rel**2 + torque_rel**2 + speed_rel**2))


def simulate(points: int = 10, error: float = 0.01, seed: int = 0):
    """Simulate a pump test. Returns flow, suction, discharge and shaft power readings."""
    rng = np.random.default_rng(seed)
    q = np.linspace(0.001, 0.014, points)
    head = 32 - 9.0e4 * q**2
    eff = 0.72 * (1.5 * (q / 0.009) - 0.5 * (q / 0.009) ** 3)
    power = 998.2 * G * q * head / eff
    speeds = [q / (np.pi * bore**2 / 4) for bore in (0.08, 0.065)]
    suction = np.full(points, -15_000.0)
    lift = head - (speeds[1] ** 2 - speeds[0] ** 2) / (2 * G) - 0.3
    discharge = suction + 998.2 * G * lift
    noisy = [v * (1 + rng.normal(0, error, points)) for v in (q, discharge, power)]
    return noisy[0], suction, noisy[1], noisy[2]
