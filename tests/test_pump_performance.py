import numpy as np
import pytest

from pump_performance import (
    efficiency,
    efficiency_uncertainty,
    fit_curve,
    scale_speed,
    simulate,
    total_head,
)


def fitted(error, seed=0, points=10):
    q, suction, discharge, power = simulate(points, error, seed)
    h = total_head(q, suction, discharge, 0.08, 0.065, 0.3)
    return fit_curve(q, h, efficiency(q, h, power))


def test_head_by_hand():
    # 998.2 * 9.80665 * 10 Pa is ten metres of water; equal bores add no velocity head.
    assert total_head(0.01, 0, 97_890, 0.08, 0.08) == pytest.approx(10.0, abs=1e-3)
    v1, v2 = 0.01 / (np.pi * 0.1**2 / 4), 0.01 / (np.pi * 0.05**2 / 4)
    assert total_head(0.01, 0, 0, 0.1, 0.05) == pytest.approx((v2**2 - v1**2) / (2 * 9.80665))


def test_efficiency_by_hand():
    assert efficiency(0.01, 20, 2797.0) == pytest.approx(0.7, abs=1e-3)


def test_impossible_efficiency_is_refused():
    with pytest.raises(ValueError, match="100%"):
        efficiency(10, 20, 2797)


def test_known_pump_is_recovered_without_error():
    q, h, e = fitted(0).best_point()
    assert (q, h, e) == pytest.approx((0.009, 32 - 9e4 * 0.009**2, 0.72), rel=1e-3)


def test_best_point_survives_one_percent_reading_error():
    flows = [fitted(0.01, seed).best_point()[0] for seed in range(100)]
    assert np.mean(flows) == pytest.approx(0.009, rel=0.02)
    assert np.std(flows) / 0.009 < 0.05


def test_operating_point_lies_on_both_curves():
    curve = fitted(0)
    q, h = curve.operating_point(10, 1.2e5)
    assert h == pytest.approx(10 + 1.2e5 * q**2)
    assert h == pytest.approx(curve.head(q))
    with pytest.raises(ValueError):
        curve.operating_point(50, 1e5)


def test_speed_scaling_keeps_efficiency():
    q, h, p = scale_speed(0.01, 20, 2797, 2900, 1450)
    assert (q, h, p) == pytest.approx((0.005, 5, 349.625))
    assert efficiency(q, h, p) == pytest.approx(efficiency(0.01, 20, 2797))


def test_best_point_outside_the_test_is_not_guessed():
    q = np.linspace(0.001, 0.005, 6)
    with pytest.raises(ValueError, match="higher flow"):
        fit_curve(q, 30 - q, 80 * q).best_point()


def test_uncertainty():
    assert efficiency_uncertainty(0.03, 0.04, 0, 0) == pytest.approx(0.05)
