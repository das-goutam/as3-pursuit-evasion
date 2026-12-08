# as3-pursuit-evasion

This repository contains the simulation code, data, and figures of the paper "Dynamic
Assignment Switching and Singular Surfaces in Multi-Agent Pursuit-Evasion Games" by
G. Das, Y. Lee, A. Von Moll, D. Maity, M. Dorothy, E. Bakolas, and D. Shishika, which is
a manuscript for IEEE Transactions on Automatic Control.

## Problem setting

We consider a pursuit-evasion game between two pursuers and two evaders, where the
pursuers move with unit speed and the evaders move with speed $\nu = 0.7$. The payoff is
the sum of the evaders' $y$-coordinates at capture, which the pursuers try to maximize
while the evaders try to minimize it. The state is
$\mathbf{z} = [\mathbf{x}\_{E_1}^\top, \mathbf{x}\_{E_2}^\top, \mathbf{x}\_{P_1}^\top, \mathbf{x}\_{P_2}^\top]^\top$.
Assignment $a$ pairs $(E_1, P_1)$ and $(E_2, P_2)$, and assignment $b$ pairs
$(E_1, P_2)$ and $(E_2, P_1)$. The assignment switching singular surface (AS3) is the set
of states with $\Delta_S = d_{11} + d_{22} - d_{12} - d_{21} = 0$, i.e., the states at
which both assignments give the same fixed-assignment value.

## Quick start

The code requires Python 3 with NumPy, SciPy, and Matplotlib. All figures and data are
regenerated from the repository root as follows.

```bash
python3 -m pip install -r requirements.txt
./run_all.sh            # all figures and data, about 30 seconds
./run_all.sh --study    # also the 200-configuration study, about 9 more minutes
```

Each script also runs on its own from the repository root, e.g.,
`python3 scripts/fig_as3_flowfield.py`. The code was tested with Python 3.13,
NumPy 2.5, SciPy 1.18, and Matplotlib 3.11.

## Scripts and outputs

The table below lists the script that generates each figure or numerical result of the
paper. Figure numbers follow the current manuscript, and Figs. 1, 3, 6, and 7 are
schematics drawn in TikZ, which are not part of this repository. Each generated figure
has the same file name as in the manuscript, so that it can replace the corresponding
file directly.

| Paper item | Script | Output |
|---|---|---|
| Fig. 2, projection of AS3 | `scripts/fig_as3_projection.py` | `figures/generated/as3_config1.pdf` |
| Fig. 4, local classification of AS3 | `scripts/fig_as3_flowfield.py` | `figures/generated/as3_flowfield.pdf` |
| Fig. 5, angular condition for an inverse-T configuration | `scripts/fig_guaranteed_loss_geometry.py` | `figures/generated/guaranteed_loss_geometry.pdf` |
| Section VIII-A, validation of the sliding analysis | `scripts/sliding_validation.py` | `data/sliding_validation.npz`, `data/sliding_validation.json` |
| Fig. 8, trajectories under the IAS | `scripts/fig_ias_trajectories.py` | `data/ias_trajectory.npz`, `figures/generated/2v2_ias_as3.pdf` |
| Fig. 9, trajectories under the Stackelberg evader strategy | `scripts/fig_stackelberg_trajectories.py` | `data/stackelberg_trajectory.json`, `figures/generated/2v2_stackelberg_as3.pdf` |
| Fig. 10, payoff comparison (data) | `scripts/payoff_sweep.py` | `data/payoff_sweep.csv` |
| Fig. 10, payoff comparison (plot) | `scripts/fig_payoff_comparison.py` | `figures/generated/Comparison_Updated.pdf` |
| Supplementary material, delayed-capture counterexample | `scripts/delayed_capture_counterexample.py` | `data/delayed_capture_counterexample.json` |
| Supplementary material, 200 random configurations | `scripts/delayed_capture_study.py` | `data/delayed_capture_study.csv` |

## Expected results

The scripts print the following numbers, which are the ones reported in the paper.

**Validation of the sliding analysis (Section VIII-A).** The initial state gives
$\Delta_S(0) = 0.0331$, $L_{f_a}V_b / L_{f_b}V_a = 2.31$, and $V_\mathrm{FA} = 1.5332$.
The state reaches AS3 at $t = 0.174$ and slides along it until $t = 1.931$, when
$L_{f_b}V_a$ reaches zero. During sliding, the measured rate of $V_{\max}$ matches the
closed-form sliding rate with a mean relative error of 0.32%, and $\lambda^\star$
decreases from 0.292 to 0.039. Over the sliding interval, $V_{\max}$ increases by 0.1739.
When $dt$ and $\delta$ are reduced together from $(2\times10^{-3}, 10^{-3})$ to
$(10^{-4}, 10^{-5})$, the mean rate on $[0.3, 1.8]$ changes by 0.78%, and the change is
less than 0.1% once $dt \le 5\times10^{-4}$.

**Payoff comparison (Fig. 10).** With $\mathbf{x}\_{E_1} = [2, 3]^\top$,
$\mathbf{x}\_{E_2} = [x_{E_2}, 5]^\top$, $\mathbf{x}\_{P_1} = [0, 0]^\top$, and
$\mathbf{x}\_{P_2} = [4, 0]^\top$, the sweep over $x_{E_2}$ gives the following payoffs.

| $x_{E_2}$ | $V_\mathrm{FA}$ | Joint closed loop | Stackelberg vs. IAS | $V_\mathrm{S}$ |
|---|---|---|---|---|
| 2.0 | 3.3461 | 4.1492 | 3.8510 | 3.9408 |
| 2.2 | 3.4436 | 4.1415 | 3.8566 | 3.9363 |
| 2.4 | 3.5319 | 4.1227 | 3.8530 | 3.9235 |
| 2.6 | 3.6108 | 4.0938 | 3.8443 | 3.9047 |
| 2.8 | 3.6799 | 4.0554 | 3.8333 | 3.8778 |
| 3.0 | 3.7388 | 4.0053 | 3.8281 | 3.8556 |
| 3.2 | 3.7874 | 3.9374 | 3.8290 | 3.8426 |
| 3.5 | 3.8405 | 3.8407 | 3.8441 | 3.8452 |
| 4.0 | 3.8747 | 3.8749 | 3.8749 | 3.8747 |
| 4.5 | 3.8405 | 3.8407 | 3.8407 | 3.8405 |
| 5.0 | 3.7388 | 3.7391 | 3.7391 | 3.7388 |

**Trajectories (Figs. 8 and 9).** For $x_{E_2} = 2$, the IAS switches the assignment 6519
times before $P_2$ captures $E_1$ at $t_1 = 2.6934$, and the payoff is 4.1492. Under the
Stackelberg evader strategy, $\boldsymbol{\phi}^* = (-\pi/2, -\pi/2)$ and
$V_\mathrm{S} = 3.9408$, and $P_2$ intercepts $E_1$ at $y = 1.3219$ at $t_1 = 2.3974$.

**Delayed-capture counterexample (supplementary material).** The headings
$\boldsymbol{\phi}^* = (-1.14625, -2.25770)$ give
$V_{\mathrm{S},a} = V_{\mathrm{S},b} = V_\mathrm{S} = 0.3572$. Under assignment $a$, the
capture times are $t_1^{(1)} = 5.0114$ and $t_1^{(2)} = 4.3970$. If $P_2$ delays the
capture of $E_2$ until $t = 5.0114$, then
$\Vert\mathbf{x}\_{E_2}(t) - \mathbf{x}\_{P_2}(0)\Vert = 4.0183 < 5.0114$, and the payoff
is $-2.2657 + 2.6706 = 0.4049$.

**Random study (supplementary material).** Out of 202 sampled configurations, 200 satisfy
the minimum separation of 0.5. Delayed capture gives a payoff above $V_\mathrm{S}$ in three
of them, with differences of 0.039, 0.048, and 0.061, and the two assignments give the
same value at $\boldsymbol{\phi}^*$ in all three cases.

## Repository structure

```
as3/
  model.py           Apollonius circles, one-versus-one value, V_a, V_b, Delta_S, headings
  closed_loop.py     joint assignment-following closed loop under the IAS
  stackelberg.py     interception time, phase-II value, V_S,a and V_S,b, phi*, delayed capture
  lie.py             f_a, f_b, closed-form Lie derivatives, AS3 type, lambda*, switching runs
  configs.py         initial conditions used in the paper
  plotting.py        figure style with Computer Modern and TrueType fonts
scripts/             one script per figure or numerical result
data/                simulation outputs
figures/paper/       figure files used in the manuscript
figures/generated/   figure files written by the scripts
tests/               consistency checks of the model
run_all.sh           regenerates all figures and data
```

## Data files

- `payoff_sweep.csv` contains $x_{E_2}$, $\Delta_S$, $V_\mathrm{FA}$, the payoff of the
  joint assignment-following closed loop (`joint_closed_loop`), the payoff of the
  Stackelberg evaders against IAS pursuers (`stackelberg_vs_ias`), $V_\mathrm{S}$, and
  $\boldsymbol{\phi}^*$.
- `ias_trajectory.npz` contains the time `t`, the positions `E1`, `E2`, `P1`, and `P2` at
  every step, the assignment applied on each step (`assignment`, where 0 is $a$ and 1 is
  $b$), the captured pair $[i, j]$ (i.e., $P_j$ captures $E_i$), $t_1$, the phase-II
  capture point, the phase-II paths of the remaining pair, and the payoff.
- `stackelberg_trajectory.json` contains $\boldsymbol{\phi}^*$, $V_\mathrm{S}$,
  $V_{\mathrm{S},a}$, $V_{\mathrm{S},b}$, the assignment shown in Fig. 9, $t_1$, the
  initial positions, the positions at the end of phase I, and the phase-II capture point.
- `sliding_validation.npz` contains `t`, `ds` ($\Delta_S$), `La` ($L_{f_a}V_b$), `Lb`
  ($L_{f_b}V_a$), `vmax` ($V_{\max}$), and `mode` (1 under assignment $a$), and
  `sliding_validation.json` contains the summary numbers and the convergence table.
- `delayed_capture_counterexample.json` contains the numbers of the counterexample.
- `delayed_capture_study.csv` contains one row per configuration with the positions,
  $\boldsymbol{\phi}^*$, $V_\mathrm{S}$, $V_{\mathrm{S},a}$, $V_{\mathrm{S},b}$, the best
  payoff `J_delayed` when both captures happen at a common time `T_delayed`, the
  difference `gap` $= J_\mathrm{delayed} - V_\mathrm{S}$, the flag `violation`
  (gap larger than $10^{-4}$), and the flag `balanced`
  ($|V_{\mathrm{S},a} - V_{\mathrm{S},b}| < 10^{-3}$).

## Numerical method

All trajectories are integrated with the forward Euler method with $dt = 2\times10^{-4}$,
and a capture occurs when an evader-pursuer distance becomes smaller than $3\,dt$. After
the first capture, the remaining pair plays the one-versus-one game, whose value is the
$y$-coordinate of the lowest point of its Apollonius circle. The IAS selects the
assignment with the larger value, and a tie is broken toward assignment $a$. In the
validation of the sliding analysis, the switching threshold $\delta$ keeps the current
assignment until the other assignment is better by more than $\delta$.

The Stackelberg headings are obtained by a grid search over $[-\pi, 0]^2$ followed by the
Nelder-Mead method. The setting `stackelberg.DEFAULT` (a 25 by 25 grid with one start) is
used for the payoff sweep, and `stackelberg.FINE` (a 61 by 61 grid with six starts and a
finer phase-II search) is used for the counterexample and the random study. The
closed-form Lie derivatives in the supplementary material agree with the finite-difference
derivatives of $V_a$ and $V_b$ to about $10^{-8}$, which is checked in
`tests/test_identities.py`.

Note that the configuration with $x_{E_2} = 2$ is symmetric about $x = 2$, and thus
$V_{\mathrm{S},a} = V_{\mathrm{S},b}$ at $\boldsymbol{\phi}^*$. Fig. 9 shows assignment $b$
as in the paper, and the mirror image under assignment $a$ gives the same payoff.

## Figures

The folder `figures/paper/` contains the figure files used in the manuscript. Figs. 2, 8,
and 9 were made in OmniGraffle, and the text of Figs. 4 and 10 was converted to outlines
to remove Type 3 fonts. The folder `figures/generated/` contains the figure files written
by the scripts, in which all text is set in Computer Modern and embedded as TrueType
fonts. The generated figures show the same content as the manuscript figures, but their
layout, labels, and insets differ in detail since they are redrawn.

## Citation

```bibtex
@article{das_as3,
  author  = {Das, Goutam and Lee, Yoonjae and Von Moll, Alexander and Maity, Dipankar and
             Dorothy, Michael and Bakolas, Efstathios and Shishika, Daigo},
  title   = {Dynamic Assignment Switching and Singular Surfaces in Multi-Agent
             Pursuit-Evasion Games},
  journal = {IEEE Transactions on Automatic Control},
  note    = {Manuscript}
}
```
