# Gait simulator

A kinematic simulator in Python. Six coupled oscillators, one per leg, set the timing. A foot path and inverse kinematics turn the timing into joint angles. There are no dynamics, contacts or terrain, and this code is not what ran on the robot. Foot contact does not feed back into the oscillators.

## Use it from Python

```python
import numpy as np
from hexapod_cpg import CPGNetwork

cpg = CPGNetwork(omega=5.0, rng=np.random.default_rng(42))
cpg.set_walking(direction_deg=0.0)

for _ in range(250):          # 5 s in steps of 0.02 s
    feet = cpg.step(0.02)

print(f"coherence: {cpg.phase_coherence():.2f}")
print(f"left front foot, mm: {feet['LF']}")
```

## The model

### Oscillators

Each leg has a phase $\varphi_i$ between 0 and $2\pi$. The phases run forward at the same rate $\omega$ and pull on each other:

```math
\dot{\varphi_i} = \omega + \sum_{j} K_{ij}\,\sin(\varphi_j - \varphi_i - \theta_{ij}(\omega)) + \eta_i
```

$K$ is symmetric and links neighbors on the same side, opposite legs and diagonal legs. $\theta_{ij}$ is the phase offset that legs $i$ and $j$ should have. $\eta_i$ is a small random term.

The offsets are designed: the oscillators lock onto them and do not discover them. There are two sets:

- Wave: 60 degrees apart, LF 0, LM 60, LB 120, RF 180, RM 240, RB 300.
- Tripod: LF, LB and RM at 0, and RF, LM and RB at 180.

In between, the target moves from wave to tripod with $\alpha = \mathrm{smoothstep}((\omega - 1)/4)$. It moves along the shorter arc, because -180 and +180 degrees are the same offset. At $\omega = 3$ this gives the ripple gait: LF 0, LM 120, LB 240, RF 180, RM 300, RB 60.

| $\omega$ (rad/s) | Gait | Feet on the ground |
| ---: | --- | --- |
| 1 | Wave | 4 or 5 |
| 3 | Ripple | 3 or 4 |
| 5 | Tripod | 3, and 6 at each change |

The equations are stepped with the explicit midpoint method, which evaluates the right-hand side twice per step.

**Coherence** is 1 when every coupled pair has its target offset. The usual Kuramoto order parameter does not work here: in a perfect tripod the two groups cancel and it reads 0.

### Foot path

For a fraction $\beta$ of the cycle the foot is on the ground and moves backward at a constant rate. For the rest it swings forward along a smoothstep and lifts along a sine:

```math
\beta(\omega) = \mathrm{clamp}(0.70 - 0.08(\omega - 1)/4,\ 0.50,\ 0.72)
```

The stride has a straight part and a turning part, so one network covers walking and turning.

### Leg kinematics

For a foot at $(x, y, z)$ and a leg mounted at $(m_x, m_y)$ with angle $\theta_m$, where $\Delta x = x - m_x$ and $\Delta y = y - m_y$:

```math
\mathrm{coxa} = \mathrm{atan2}(\Delta y, \Delta x) - \theta_m
```

```math
\rho = \sqrt{\Delta x^2 + \Delta y^2} - \ell_c, \qquad D = \sqrt{\rho^2 + z^2}
```

```math
\mathrm{femur} = \arccos\left(\frac{D^2 + \ell_f^2 - \ell_t^2}{2 D \ell_f}\right) + \mathrm{atan2}(z, \rho)
```

```math
\mathrm{tibia} = \arccos\left(\frac{\ell_f^2 + \ell_t^2 - D^2}{2 \ell_f \ell_t}\right) - 90^\circ - \beta_{\mathrm{off}}
```

A target out of reach or outside the servo range is marked invalid. The link lengths are 28, 84 and 127 mm. The firmware uses 51, 65 and 121 mm.

## Tests

`make test` runs 35 tests in under a second. They check that:

- the legs lock onto the tripod from a random start, settle into the wave, and lock again after one leg is pushed half a cycle out of step;
- the ripple gait keeps at least three feet on the ground;
- inverse kinematics followed by forward kinematics gives the same foot point, for three legs;
- targets out of reach are marked invalid;
- the coupling is symmetric and the speed setting stays within its range.

They do not check the direction of the foot during stance, or the firmware.

## Gallery

`make gallery` redraws everything in this section with fixed random seeds. One script can also be run alone, for example `python sim/scripts/render_gait_comparison.py`. The committed files were made with matplotlib 3.10.3. Other versions move a few pixels.

**Wave, ripple and tripod** (`render_3d_walk_animation.py`)

![Animation of the simulated hexapod walking with the wave gait](../animations/walk_wave.gif)

![Animation of the simulated hexapod walking with the ripple gait](../animations/walk_ripple.gif)

![Animation of the simulated hexapod walking with the tripod gait](../animations/walk_tripod.gif)

**Locking** (`render_phase_wheel_animation.py`, `render_oscillator_timeseries.py`). Six random phases settle into two groups of three. Coherence, in green, goes to 1 while the Kuramoto order, in orange, goes to 0.

![Animation of six dots on a circle that gather into two opposite groups](../animations/phase_wheel_lockin.gif)

![Line plot of six leg phases over six seconds, with coherence rising to 1 below](../figures/oscillator_timeseries.png)

**Gait diagrams** (`render_gait_comparison.py`)

![Gait diagrams for wave, ripple and tripod with colored bars where a foot is in the air](../figures/gait_comparison.png)

**Coupling graph** (`render_coupling_graph.py`)

![Top view of the body with lines between the legs that are coupled](../figures/coupling_graph.png)

**Foot paths** (`render_foot_trajectories.py`)

![Three-dimensional foot paths of all six legs for each gait](../figures/foot_trajectories.png)

**Speed sweep** (`render_omega_sweep.py`)

![Fraction of time on the ground, and the wave-to-tripod blend, against drive frequency](../figures/omega_sweep.png)

**Reach of one leg** (`render_workspace_map.py`)

![Region one leg can reach, with the stance line and the swing arc](../figures/leg_workspace.png)

The two dashboard recordings, `animations/cpg_dashboard.mp4` and `cpg_dashboard_teaser.gif`, are not redrawn by any script. They were made before the ripple fix and still show the old pattern.

## Sources

- Y. Kuramoto, *Chemical Oscillations, Waves, and Turbulence*, Springer, 1984.
- A. J. Ijspeert, "Central pattern generators for locomotion control in animals and robots: a review", *Neural Networks* 21(4), 2008.
