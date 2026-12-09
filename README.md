<div align="center">

# Dynamic Assignment Switching and Singular Surfaces in Multi-Agent Pursuit-Evasion Games

**Simulation code, data, and figures of the paper**

Goutam Das, Yoonjae Lee, Alexander Von Moll, Dipankar Maity, Michael Dorothy, Efstathios Bakolas, and Daigo Shishika

[![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)](#quick-start)
[![Dependencies](https://img.shields.io/badge/needs-NumPy%20%7C%20SciPy%20%7C%20Matplotlib-013243?logo=numpy&logoColor=white)](requirements.txt)
[![Reproduction](https://img.shields.io/badge/full%20reproduction-about%204%20min-2ea44f)](#quick-start)
[![Paper](https://img.shields.io/badge/IEEE%20TAC-manuscript-00629B)](#citation)

<img src="docs/images/ias_animation.gif" width="860" alt="Animation of the joint closed loop under the IAS from a state on AS3">

<sub>Two pursuers and two evaders start on the assignment switching singular surface (AS3) and follow the instantaneous assignment strategy (IAS). The assignment switches 6519 times before the first capture, and the value increases from 3.3461 to 4.1492. The inset shows the path of E<sub>1</sub>.</sub>

</div>

---

## Overview

This repository reproduces every simulation figure and numerical result of the paper. We
consider a pursuit-evasion game between two pursuers and two evaders, where the pursuers
move with unit speed and the evaders move with speed $\nu = 0.7$. The payoff is the sum of
the evaders' $y$-coordinates at capture, which the pursuers try to maximize while the
evaders try to minimize it. Assignment $a$ pairs $(E_1, P_1)$ and $(E_2, P_2)$, and
assignment $b$ pairs $(E_1, P_2)$ and $(E_2, P_1)$. The assignment switching singular
surface (AS3) is the set of states at which both assignments give the same
fixed-assignment value, i.e., $\Delta_S = d_{11} + d_{22} - d_{12} - d_{21} = 0$.

| Result | Value |
|---|---|
| Payoff of the joint closed loop from AS3 ($x_{E_2} = 2$) | $4.1492$, with $V_\mathrm{FA} = 3.3461$ |
| Stackelberg bound at the same state | $`V_\mathrm{S}(\mathbf{z}_0) = 3.9408`$ |
| Error of the closed-form sliding rate | $0.32\%$ (mean relative error) |
| Delayed capture above $`V_\mathrm{S}(\mathbf{z}_0)`$ | $3$ of $200$ random configurations |

## Quick start

```bash
git clone https://github.com/das-goutam/as3-pursuit-evasion.git
cd as3-pursuit-evasion
python3 -m pip install -r requirements.txt
./run_all.sh
```

`run_all.sh` regenerates all figures, data files, and README images in about 4 minutes.

> [!TIP]
> `./run_all.sh --study` also reruns the 200-configuration study of the supplementary
> material, which takes about 9 more minutes. Each script also runs on its own from the
> repository root, e.g., `python3 scripts/fig_as3_flowfield.py`.

## Simulations

In each animation, the solid blue and dashed red circles are the Apollonius circles (AC)
of assignments $a$ and $b$, and the stars are their capture points $B_{ij}$. The colored
curve is the set of positions of $E_2$ with $\Delta_S = 0$ when $E_1$, $P_1$, and $P_2$
are fixed at their current positions, and its color shows the local type of AS3. The
state is on AS3 when $E_2$ is on this curve.

### Three types of AS3

The three runs start from the configuration of Figs. 2 and 4, with $E_2$ placed in
$\mathcal{D}_b$ next to an attraction-, transition-, and divergence-type point of AS3
(see Figs. 3 and 4 of the paper). In the first run, the state reaches AS3 and slides along
it. In the second run, the state crosses AS3 with one switch. In the third run, the state
moves away from AS3 without switching.

<p align="center">
<img src="docs/images/as3_types_animation.gif" width="900" alt="Animation of three runs that start next to the three types of AS3">
</p>

### Sliding on attraction-type AS3

This is the run of Section VIII-A. The state reaches AS3 at $t = 0.17$ and slides along it
until $t = 1.93$, when $L_{f_b}V_a$ becomes zero (shaded interval). During sliding, the
fraction of time under assignment $a$ follows $\lambda^\star$ in (40), which decreases
from 0.29 to 0.04. The inset shows the path of $E_2$.

<p align="center">
<img src="docs/images/sliding_animation.gif" width="860" alt="Animation of the sliding run of Section VIII-A">
</p>

### Comparison with the Stackelberg evader strategy

Both runs start from the same state on AS3 with $x_{E_2} = 2$, and the pursuers use the
IAS in both runs. When the evaders also use the IAS (left), the assignment switches every
other step, and the payoff is 4.1492. When the evaders use the Stackelberg headings
$`\boldsymbol{\phi}^* = (-\pi/2, -\pi/2)`$ (right), the assignment does not switch, and
the payoff is 3.8510.

<p align="center">
<img src="docs/images/comparison_animation.gif" width="860" alt="Animation of the IAS run next to the run with the Stackelberg headings">
</p>

## Figure gallery

The gallery shows all figures of the paper, and each image links to its PDF. The PDF files in
`figures/generated/` have the same file names as in the manuscript, so that they can replace
the corresponding files directly.

<table>
<tr>
<td align="center" colspan="3">
<a href="figures/tikz/illustration.pdf"><img src="docs/images/illustration.png" width="260" alt="Fig. 1"></a><br>
<b>Fig. 1</b><br>Two-pursuer two-evader game<br>
<sub><a href="tikz/illustration.tex"><code>illustration.tex</code></a></sub>
</td>
<td align="center" colspan="3">
<a href="figures/generated/as3_config1.pdf"><img src="docs/images/as3_config1.png" width="250" alt="Fig. 2"></a><br>
<b>Fig. 2</b><br>Projection of AS3<br>
<sub><a href="scripts/fig_as3_projection.py"><code>fig_as3_projection.py</code></a></sub>
</td>
</tr>
<tr>
<td align="center" colspan="6">
<a href="figures/tikz/as3_types.pdf"><img src="docs/images/as3_types.png" width="780" alt="Fig. 3"></a><br>
<b>Fig. 3</b><br>Three types of AS3<br>
<sub><a href="tikz/transition.tex"><code>transition.tex</code></a> <a href="tikz/repulsive.tex"><code>repulsive.tex</code></a> <a href="tikz/attractive.tex"><code>attractive.tex</code></a></sub>
</td>
</tr>
<tr>
<td align="center" colspan="2">
<a href="figures/generated/as3_flowfield.pdf"><img src="docs/images/as3_flowfield.png" width="280" alt="Fig. 4"></a><br>
<b>Fig. 4</b><br>Local classification of AS3<br>
<sub><a href="scripts/fig_as3_flowfield.py"><code>fig_as3_flowfield.py</code></a></sub>
</td>
<td align="center" colspan="2">
<a href="figures/generated/guaranteed_loss_geometry.pdf"><img src="docs/images/guaranteed_loss_geometry.png" width="250" alt="Fig. 5"></a><br>
<b>Fig. 5</b><br>Angular condition for an inverse-T configuration<br>
<sub><a href="scripts/fig_guaranteed_loss_geometry.py"><code>fig_guaranteed_loss_geometry.py</code></a></sub>
</td>
<td align="center" colspan="2">
<a href="figures/tikz/phase1.pdf"><img src="docs/images/phase1.png" width="260" alt="Fig. 6"></a><br>
<b>Fig. 6</b><br>Phase-I configuration of P<sub>1</sub> and E<sub>1</sub><br>
<sub><a href="tikz/phase1.tex"><code>phase1.tex</code></a></sub>
</td>
</tr>
<tr>
<td align="center" colspan="2">
<a href="figures/tikz/phase2.pdf"><img src="docs/images/phase2.png" width="250" alt="Fig. 7"></a><br>
<b>Fig. 7</b><br>Phase-I configuration of P<sub>2</sub> and E<sub>2</sub><br>
<sub><a href="tikz/phase2.tex"><code>phase2.tex</code></a></sub>
</td>
<td align="center" colspan="2">
<a href="figures/generated/2v2_ias_as3.pdf"><img src="docs/images/2v2_ias_as3.png" width="220" alt="Fig. 8"></a><br>
<b>Fig. 8</b><br>Trajectories under the IAS<br>
<sub><a href="scripts/fig_ias_trajectories.py"><code>fig_ias_trajectories.py</code></a></sub>
</td>
<td align="center" colspan="2">
<a href="figures/generated/2v2_stackelberg_as3.pdf"><img src="docs/images/2v2_stackelberg_as3.png" width="220" alt="Fig. 9"></a><br>
<b>Fig. 9</b><br>Trajectories under the Stackelberg evader strategy<br>
<sub><a href="scripts/fig_stackelberg_trajectories.py"><code>fig_stackelberg_trajectories.py</code></a></sub>
</td>
</tr>
<tr>
<td align="center" colspan="6">
<a href="figures/generated/Comparison_Updated.pdf"><img src="docs/images/Comparison_Updated.png" width="400" alt="Fig. 10"></a><br>
<b>Fig. 10</b><br>Payoff comparison<br>
<sub><a href="scripts/payoff_sweep.py"><code>payoff_sweep.py</code></a> and <a href="scripts/fig_payoff_comparison.py"><code>fig_payoff_comparison.py</code></a></sub>
</td>
</tr>
</table>

> [!NOTE]
> The folder `figures/paper/` contains the figure files used in the manuscript, and
> `figures/generated/` contains the files written by the scripts. The generated figures
> show the same content as the manuscript figures, but their layout, labels, and insets
> differ in detail since they are redrawn. All text is set in Computer Modern and embedded
> as TrueType fonts, so the PDF files contain no Type 3 fonts. Figs. 1, 3, 6, and 7 are
> drawn in TikZ. Their sources are in `tikz/`, and `tikz/build.sh` compiles them into
> `figures/tikz/`, which needs `pdflatex` with TikZ and pgfplots, and `pdftoppm`.

## Equations used in the code

The table below lists the equations of the paper that the code evaluates, together with
the functions that implement them. Equation numbers follow the current manuscript.

| Quantity | Equation | Paper | Code |
|---|---|:---:|---|
| Dynamics | $`\dot{\mathbf{x}}_{E_i} = \nu\,\mathbf{v}_{E_i}`$, $`\dot{\mathbf{x}}_{P_j} = \mathbf{v}_{P_j}`$, $`\Vert\mathbf{v}\Vert \le 1`$ | (1) | forward Euler in `closed_loop.py`, `stackelberg.py`, `lie.py` |
| Payoff | $`J = \sum_{i \in \mathcal{I}} y_{E_i}(t_f^i)`$ | (4) | returned by every simulation |
| Apollonius circle | $`\mathbf{x}_{C_{ij}} = \alpha\mathbf{x}_{E_i} - \beta\mathbf{x}_{P_j}`$, $`r_{C_{ij}} = \gamma\, d_{ij}`$, with $`\alpha = \tfrac{1}{1-\nu^2}`$, $`\beta = \nu^2\alpha`$, $`\gamma = \nu\alpha`$ | (7) | `model.apollonius` |
| One-versus-one equilibrium | $`\mathbf{v}^*_{E_i} = \hat{\mathbf{x}}_{B_{ij}/E_i}`$, $`\mathbf{v}^*_{P_j} = \hat{\mathbf{x}}_{B_{ij}/P_j}`$, $`\mathbf{x}_{B_{ij}} = \mathbf{x}_{C_{ij}} - r_{C_{ij}}\mathbf{e}_y`$ | (8) | `model.capture_point`, `model.assignment_headings` |
| One-versus-one value | $`V_\mathrm{1v1}(\mathbf{x}_{P_j}, \mathbf{x}_{E_i}) = \alpha\, y_{E_i} - \beta\, y_{P_j} - \gamma\, d_{ij}`$ | (9) | `model.value_1v1` |
| Fixed-assignment values | $`V_a = V_\mathrm{1v1}(\mathbf{x}_{P_1}, \mathbf{x}_{E_1}) + V_\mathrm{1v1}(\mathbf{x}_{P_2}, \mathbf{x}_{E_2})`$, $`V_b = V_\mathrm{1v1}(\mathbf{x}_{P_1}, \mathbf{x}_{E_2}) + V_\mathrm{1v1}(\mathbf{x}_{P_2}, \mathbf{x}_{E_1})`$ | (15) | `model.value_a`, `model.value_b` |
| Fixed-assignment value | $`V_\mathrm{FA} = V_{\max}(\mathbf{z}_0) = \max\{V_a(\mathbf{z}_0), V_b(\mathbf{z}_0)\}`$ | (18) | `model.value_max` |
| IAS | $`k^*(t) \in \arg\max_{k \in \{a, b\}} V_k(\mathbf{z}(t))`$ | (19) | `closed_loop.ias_closed_loop` |
| AS3 | $`V_a - V_b = -\gamma\,\Delta_S`$, with $`\Delta_S = d_{11} + d_{22} - d_{21} - d_{12} = 0`$ on AS3 | (22), (23) | `model.delta_s` |
| AS3 slice in the animations | $`\Vert\mathbf{x}_{E_2} - \mathbf{x}_{P_2}\Vert - \Vert\mathbf{x}_{E_2} - \mathbf{x}_{P_1}\Vert = d_{12} - d_{11}`$ with $E_1$, $P_1$, $P_2$ fixed, i.e., one branch of a hyperbola with foci $P_1$ and $P_2$ | (23) | `model.as3_slice` |
| Normal rates | $`\dot{\Delta}_S^{(a)} = \tfrac{1}{\gamma} L_{f_a}V_b`$, $`\dot{\Delta}_S^{(b)} = -\tfrac{1}{\gamma} L_{f_b}V_a`$ | (37) | `lie.normal_rates`, `lie.as3_type` |
| Sliding vector field | $`f_\mathrm{sl} = \lambda^\star f_a + (1 - \lambda^\star) f_b`$, with $`\lambda^\star = \tfrac{n \cdot f_b}{n \cdot f_b - n \cdot f_a} = \tfrac{L_{f_b}V_a}{L_{f_a}V_b + L_{f_b}V_a}`$ | (39), (40) | `lie.vector_field`, `lie.sliding_fraction` |
| Sliding rate | $`\dot{V}_{\max}\big\vert_\mathrm{slide} = \tfrac{L_{f_a}V_b\, L_{f_b}V_a}{L_{f_a}V_b + L_{f_b}V_a}`$ | (47) | `lie.sliding_rate` |
| Closed-form Lie derivatives | $`L_{f_b}V_a = \gamma\left(\tfrac{N_1}{D_{12}} + \tfrac{N_2}{D_{21}}\right)`$, $`L_{f_a}V_b = \gamma\left(\tfrac{N_3}{D_{11}} + \tfrac{N_4}{D_{22}}\right)`$ | supplement | `lie.lie_derivatives` |
| Phase decomposition | $`J = \mathbf{x}_{E_i}(t_1) \cdot \mathbf{e}_y + V_\mathrm{1v1}\big(\mathbf{x}_{P_j}(t_1), \mathbf{x}_{E_j}(t_1)\big)`$ | (52) | `closed_loop.py`, `stackelberg.py` |
| Interception time | $`t_1^{(i)} = d_{ii}\left(-\gamma\cos\sigma_{ii} + \sqrt{\gamma^2\cos^2\sigma_{ii} + \alpha}\right)`$ | (53), (56) | `stackelberg.interception_time` |
| Phase-II value | $`W_\mathrm{II} = \max_{\phi_{P_j}} V_\mathrm{1v1}\big(\mathbf{x}_{P_j}(0) + t_1\hat{\mathbf{v}}_{\phi_{P_j}},\, \mathbf{x}_{E_j}(t_1)\big)`$ | (63) | `stackelberg.phase2_best` |
| Stackelberg headings | $`V_{\mathrm{S},k} = W_\mathrm{I}^k + W_\mathrm{II}^k`$, $`\boldsymbol{\phi}^* = \arg\min_{\boldsymbol{\phi}} \max\{V_{\mathrm{S},a}, V_{\mathrm{S},b}\}`$ | (58), (63), (67) | `stackelberg.vs_assignment`, `stackelberg.stackelberg_headings` |
| Delayed capture | both captures at a common time $T$, admissible when $`\Vert\mathbf{x}_{E_i}(T) - \mathbf{x}_{P_j}(0)\Vert \le T`$ for both pairs | supplement | `stackelberg.best_delayed_capture` |

## Reproducing the paper

| Paper item | Script | Output | Time |
|---|---|---|---|
| Figs. 1, 3, 6, 7, TikZ schematics | [`tikz/build.sh`](tikz/build.sh) | `figures/tikz/*.pdf` | 5 s |
| Fig. 2, projection of AS3 | [`fig_as3_projection.py`](scripts/fig_as3_projection.py) | `figures/generated/as3_config1.pdf` | 1 s |
| Fig. 4, local classification of AS3 | [`fig_as3_flowfield.py`](scripts/fig_as3_flowfield.py) | `figures/generated/as3_flowfield.pdf` | 1 s |
| Fig. 5, angular condition | [`fig_guaranteed_loss_geometry.py`](scripts/fig_guaranteed_loss_geometry.py) | `figures/generated/guaranteed_loss_geometry.pdf` | 1 s |
| Section VIII-A, sliding analysis | [`sliding_validation.py`](scripts/sliding_validation.py) | `data/sliding_validation.npz`, `.json` | 2 s |
| Fig. 8, IAS trajectories | [`fig_ias_trajectories.py`](scripts/fig_ias_trajectories.py) | `data/ias_trajectory.npz`, `figures/generated/2v2_ias_as3.pdf` | 1 s |
| Fig. 9, Stackelberg trajectories | [`fig_stackelberg_trajectories.py`](scripts/fig_stackelberg_trajectories.py) | `data/stackelberg_trajectory.json`, `figures/generated/2v2_stackelberg_as3.pdf` | 1 s |
| Fig. 10, payoff data | [`payoff_sweep.py`](scripts/payoff_sweep.py) | `data/payoff_sweep.csv` | 11 s |
| Fig. 10, payoff plot | [`fig_payoff_comparison.py`](scripts/fig_payoff_comparison.py) | `figures/generated/Comparison_Updated.pdf` | 1 s |
| Supplement, delayed-capture counterexample | [`delayed_capture_counterexample.py`](scripts/delayed_capture_counterexample.py) | `data/delayed_capture_counterexample.json` | 3 s |
| Supplement, 200 random configurations | [`delayed_capture_study.py`](scripts/delayed_capture_study.py) | `data/delayed_capture_study.csv` | 9 min |
| README images and animations | [`make_readme_media.py`](scripts/make_readme_media.py) | `docs/images/` | 3 min |

<details>
<summary><b>Expected output of every script</b></summary>

<br>

The scripts print the following numbers, which are the ones reported in the paper.

**Validation of the sliding analysis (Section VIII-A).** The initial state gives
$\Delta_S(0) = 0.0331$, $L_{f_a}V_b / L_{f_b}V_a = 2.31$, and $V_\mathrm{FA} = 1.5332$.
The state reaches AS3 at $t = 0.174$ and slides along it until $t = 1.931$, when
$L_{f_b}V_a$ reaches zero. During sliding, the measured rate of $V_{\max}$ matches the
closed-form sliding rate with a mean relative error of $0.32\%$, and $\lambda^\star$
decreases from $0.292$ to $0.039$. Over the sliding interval, $V_{\max}$ increases by
$0.1739$. When $dt$ and $\delta$ are reduced together from $(2\times10^{-3}, 10^{-3})$ to
$(10^{-4}, 10^{-5})$, the mean rate on $[0.3, 1.8]$ changes by $0.78\%$, and the change
is less than $0.1\%$ once $dt \le 5\times10^{-4}$.

**Payoff comparison (Fig. 10).** With $`\mathbf{x}_{E_1} = [2, 3]^\top`$,
$`\mathbf{x}_{E_2} = [x_{E_2}, 5]^\top`$, $`\mathbf{x}_{P_1} = [0, 0]^\top`$, and
$`\mathbf{x}_{P_2} = [4, 0]^\top`$, the sweep over $x_{E_2}$ gives the following payoffs.

| $x_{E_2}$ | $V_\mathrm{FA}$ | Joint closed loop | Stackelberg vs. IAS | $`V_\mathrm{S}(\mathbf{z}_0)`$ |
|:---:|:---:|:---:|:---:|:---:|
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
times before $P_2$ captures $E_1$ at $t_1 = 2.6934$, and the payoff is $4.1492$. Under the
Stackelberg evader strategy, $`\boldsymbol{\phi}^* = (-\pi/2, -\pi/2)`$ and
$`V_\mathrm{S}(\mathbf{z}_0) = 3.9408`$, and $P_2$ intercepts $E_1$ at $y = 1.3219$ at $t_1 = 2.3974$.

**Delayed-capture counterexample (supplementary material).** The headings
$`\boldsymbol{\phi}^* = (-1.14625, -2.25770)`$ give
$`V_{\mathrm{S},a}(\mathbf{z}_0, \boldsymbol{\phi}^*) = V_{\mathrm{S},b}(\mathbf{z}_0, \boldsymbol{\phi}^*) = V_\mathrm{S}(\mathbf{z}_0) = 0.3572`$. Under assignment $a$, the
capture times are $`t_1^{(1)} = 5.0114`$ and $`t_1^{(2)} = 4.3970`$. If $P_2$ delays the
capture of $E_2$ until $t = 5.0114$, then
$`\Vert\mathbf{x}_{E_2}(t) - \mathbf{x}_{P_2}(0)\Vert = 4.0183 < 5.0114`$, and the payoff is
$-2.2657 + 2.6706 = 0.4049$.

**Random study (supplementary material).** Out of 202 sampled configurations, 200 satisfy
the minimum separation of $0.5$. Delayed capture gives a payoff above $`V_\mathrm{S}(\mathbf{z}_0)`$ in
three of them, with differences of $0.039$, $0.048$, and $0.061$, and the two assignments
give the same value at $`\boldsymbol{\phi}^*`$ in all three cases.

</details>

<details>
<summary><b>Data files</b></summary>

<br>

| File | Contents |
|---|---|
| `payoff_sweep.csv` | $x_{E_2}$, $\Delta_S$, $V_\mathrm{FA}$, the payoff of the joint assignment-following closed loop (`joint_closed_loop`), the payoff of the Stackelberg evaders against IAS pursuers (`stackelberg_vs_ias`), $V_\mathrm{S}$, and $`\boldsymbol{\phi}^*`$ |
| `ias_trajectory.npz` | time `t`, positions `E1`, `E2`, `P1`, `P2` at every step, the assignment on each step (0 for $a$, 1 for $b$), the captured pair $[i, j]$ (i.e., $P_j$ captures $E_i$), $t_1$, the phase-II capture point and paths, and the payoff |
| `stackelberg_trajectory.json` | $`\boldsymbol{\phi}^*`$, $V_\mathrm{S}$, $`V_{\mathrm{S},a}`$, $`V_{\mathrm{S},b}`$, the assignment shown in Fig. 9, $t_1$, the initial positions, the positions at the end of phase I, and the phase-II capture point |
| `sliding_validation.npz` | `t`, `ds` ($\Delta_S$), `La` ($L_{f_a}V_b$), `Lb` ($L_{f_b}V_a$), `vmax` ($V_{\max}$), and `mode` (1 under assignment $a$) |
| `sliding_validation.json` | summary numbers of Section VIII-A and the convergence table |
| `delayed_capture_counterexample.json` | numbers of the counterexample in the supplementary material |
| `delayed_capture_study.csv` | one row per configuration with the positions, $`\boldsymbol{\phi}^*`$, $V_\mathrm{S}$, $`V_{\mathrm{S},a}`$, $`V_{\mathrm{S},b}`$, the best payoff `J_delayed` when both captures happen at a common time `T_delayed`, `gap` $= J_\mathrm{delayed} - V_\mathrm{S}$, and the flags `violation` (gap above $10^{-4}$) and `balanced` ($`\lvert V_{\mathrm{S},a} - V_{\mathrm{S},b}\rvert < 10^{-3}`$) |

</details>

<details>
<summary><b>Numerical method</b></summary>

<br>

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
$`V_{\mathrm{S},a} = V_{\mathrm{S},b}`$ at $`\boldsymbol{\phi}^*`$. Fig. 9 shows assignment
$b$ as in the paper, and the mirror image under assignment $a$ gives the same payoff.

</details>

<details>
<summary><b>Repository structure</b></summary>

<br>

```
as3/
  model.py           Apollonius circles, one-versus-one value, V_a, V_b, Delta_S, headings
  closed_loop.py     joint assignment-following closed loop under the IAS
  stackelberg.py     interception time, phase-II value, V_S,a and V_S,b, phi*, delayed capture
  lie.py             f_a, f_b, closed-form Lie derivatives, AS3 type, lambda*, switching runs
  configs.py         initial conditions used in the paper
  plotting.py        figure style with Computer Modern and TrueType fonts
scripts/             one script per figure or numerical result, and the README images
data/                simulation outputs
figures/paper/       figure files used in the manuscript
figures/generated/   figure files written by the scripts
figures/tikz/        TikZ figures compiled by tikz/build.sh
tikz/                TikZ sources of Figs. 1, 3, 6, and 7, and tikz/build.sh
docs/images/         images of this README
tests/               consistency checks of the model
run_all.sh           regenerates all figures, data files, and README images
```

</details>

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
