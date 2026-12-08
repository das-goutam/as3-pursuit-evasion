"""Validation of the sliding analysis on attraction-type AS3 (Section VIII-A).

From the initial state z(0) = [-2.44, 5.16, -1.17, 2.07, 1.55, 0.16, -1.92, -1.99] with
nu = 0.7, the joint assignment-following closed loop is integrated with the forward
Euler method (dt = 2e-4) and the IAS switching threshold delta = 1e-9. The script
reports when the state reaches and leaves AS3, compares the measured rate of V_max with
the closed-form sliding rate L_{f_a}V_b L_{f_b}V_a / (L_{f_a}V_b + L_{f_b}V_a), tracks
lambda*, and repeats the run for smaller (dt, delta) to check convergence. The script
runs in a few seconds and writes data/sliding_validation.npz and
data/sliding_validation.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402

from as3.configs import SLIDING_Z0  # noqa: E402
from as3.lie import lie_derivatives, simulate_switching  # noqa: E402
from as3.model import delta_s, unpack  # noqa: E402
from as3.plotting import data_path  # noqa: E402

ON_AS3 = 2e-3       # |Delta_S| below this counts as having reached AS3
WINDOW = 0.10       # half-width (time) of the centered difference for dV_max/dt


def trapezoid(y, t):
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(t)))


def main():
    z0 = SLIDING_Z0
    La0, Lb0 = lie_derivatives(z0)
    out = dict(z0=z0.tolist(), Delta_S0=float(delta_s(*unpack(z0))),
               LfaVb0=float(La0), LfbVa0=float(Lb0), ratio0=float(La0 / Lb0))

    d = simulate_switching(z0, dt=2e-4, delta=1e-9, T=2.2)
    np.savez(data_path("sliding_validation.npz"), **d)
    t, ds, La, Lb, vmax = d["t"], d["ds"], d["La"], d["Lb"], d["vmax"]
    i_on = int(np.argmax(np.abs(ds) < ON_AS3))
    leave = np.where((t > t[i_on]) & ((La <= 0) | (Lb <= 0)))[0]
    i_off = int(leave[0]) if len(leave) else len(t) - 1
    w = int(round(WINDOW / (t[1] - t[0])))
    meas = np.full_like(vmax, np.nan)
    meas[w:-w] = (vmax[2 * w:] - vmax[:-2 * w]) / (t[2 * w:] - t[:-2 * w])
    pred = La * Lb / (La + Lb)
    S = slice(i_on + w, i_off - w)
    rel = np.abs(meas[S] - pred[S]) / pred[S]
    lam = Lb / (La + Lb)
    frac_a = np.convolve(d["mode"], np.ones(2 * w) / (2 * w), mode="same")
    out.update(V_FA=float(vmax[0]), t_reach=float(t[i_on]), t_leave=float(t[i_off]),
               rate_mean_rel_error=float(np.nanmean(rel)), rate_max_rel_error=float(np.nanmax(rel)),
               lambda_start=float(lam[S][0]), lambda_end=float(lam[S][-1]),
               time_fraction_vs_lambda_mean_abs=float(np.mean(np.abs(frac_a[S] - lam[S]))),
               Vmax_increase=float(vmax[i_off] - vmax[0]),
               integral_of_closed_form_rate=trapezoid(pred[i_on:i_off], t[i_on:i_off]))

    conv = []
    for dt, delta in [(2e-3, 1e-3), (5e-4, 1e-4), (2e-4, 3e-5), (1e-4, 1e-5)]:
        r = simulate_switching(z0, dt=dt, delta=delta, T=1.85)
        win = np.where((r["t"] >= 0.3) & (r["t"] <= 1.8))[0]
        i0, i1 = win[0], win[-1]
        rate = (r["vmax"][i1] - r["vmax"][i0]) / (r["t"][i1] - r["t"][i0])
        conv.append(dict(dt=dt, delta=delta, mean_rate_0p3_to_1p8=float(rate)))
    fine = conv[-1]["mean_rate_0p3_to_1p8"]
    for c in conv:
        c["rel_diff_from_finest"] = abs(c["mean_rate_0p3_to_1p8"] - fine) / fine
    out["convergence"] = conv
    with open(data_path("sliding_validation.json"), "w") as f:
        json.dump(out, f, indent=1)

    print("Delta_S(0) = %.4f, L_fa V_b / L_fb V_a = %.2f at t = 0" % (out["Delta_S0"], out["ratio0"]))
    print("V_FA = %.4f" % out["V_FA"])
    print("reaches AS3 at t = %.3f and slides until t = %.3f (L_fb V_a = %.1e there)"
          % (out["t_reach"], out["t_leave"], Lb[i_off]))
    print("measured vs closed-form rate of V_max: mean relative error %.2f %% (max %.2f %%)"
          % (100 * out["rate_mean_rel_error"], 100 * out["rate_max_rel_error"]))
    print("lambda* from %.3f to %.3f; time fraction under a differs from lambda* by %.4f on average"
          % (out["lambda_start"], out["lambda_end"], out["time_fraction_vs_lambda_mean_abs"]))
    print("V_max increase over the sliding interval = %.4f" % out["Vmax_increase"])
    for c in conv:
        print("dt = %.0e, delta = %.0e: mean rate on [0.3, 1.8] = %.5f (%.3f %% from finest)"
              % (c["dt"], c["delta"], c["mean_rate_0p3_to_1p8"], 100 * c["rel_diff_from_finest"]))


if __name__ == "__main__":
    main()
