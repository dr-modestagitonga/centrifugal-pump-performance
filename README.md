# Centrifugal Pump Performance

[![tests](https://github.com/dr-modestagitonga/centrifugal-pump-performance/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-modestagitonga/centrifugal-pump-performance/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-7b1931.svg)](LICENSE)

**Pump head, efficiency and best efficiency point from test rig measurements.**

A pump test gives pressures, flow and shaft power. This package turns them into the figures an engineer needs: total head, efficiency, the best efficiency point, and where the pump will run in a given system. It refuses impossible readings and will not guess a best point outside the tested flows.

![Result of the example](docs/figure.png)

## Install

```bash
git clone https://github.com/dr-modestagitonga/centrifugal-pump-performance.git
cd centrifugal-pump-performance
pip install -e ".[dev]"
```

Python 3.10 or later.

## Use

```python
from pump_performance import efficiency, fit_curve, simulate, total_head

flow, suction, discharge, power = simulate(seed=1)
head = total_head(flow, suction, discharge, 0.08, 0.065, gauge_height=0.3)
curve = fit_curve(flow, head, efficiency(flow, head, power))
q, h, e = curve.best_point()
print(f"{1000 * q:.1f} L/s, {h:.1f} m, {100 * e:.0f}%")
```

Run `python examples/demo.py` to redraw the figure. It prints:

```text
best efficiency point: 9.0 L/s, 24.6 m, 73%
pump used in the simulation: 9.0 L/s, 24.7 m, 72%
with the example system it runs at 10.2 L/s and 22.6 m
relative uncertainty of efficiency: 1.7%
```

## How it is checked

- Head and efficiency match hand calculations.
- A known pump is recovered within 0.1% from perfect readings, and within 2% on average with 1% reading error.
- The operating point lies on both the pump and system curves.
- Speed scaling keeps efficiency unchanged, as the affinity laws state.

Run the checks with `pytest`.

## Limits

- Curves are valid only within the tested flows.
- The affinity laws assume the same impeller and ignore small efficiency changes with speed.
- Cavitation and suction limits are not assessed.

## Background

This project relates to the pump test rig I built for my BSc at the University of Nairobi, and pump work at Olkaria I. It is new code written in 2026 with simulated examples. It does not contain thesis code, plant records or research data.

## References

- ISO 9906, *Rotodynamic pumps: Hydraulic performance acceptance tests*.

## Author

**Dr. Modesta Gitonga**, Senior Lecturer in Mechanical Engineering, JKUAT, Kenya
[ORCID](https://orcid.org/0009-0000-1687-0674) · [GitHub](https://github.com/dr-modestagitonga) · [LinkedIn](https://www.linkedin.com/in/dr-modesta-nkatha-b49b52457/)

Code, tests and documentation were prepared with help from Claude, an AI assistant by Anthropic. The author is responsible for the work.

To cite it, use the "Cite this repository" button on GitHub or [CITATION.cff](CITATION.cff). Released under the [MIT Licence](LICENSE).
