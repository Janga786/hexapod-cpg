"""
hexapod_cpg
===========

A central pattern generator (CPG) for hexapod locomotion built on a
network of six Kuramoto-style coupled phase oscillators, paired with a
3-DoF leg kinematic model and a matplotlib visualisation that shows
the phases themselves (phase wheel, gait diagram, coherence) as well as
the motion.  It is a simulation only, not the code that ran on the robot.

The package contains:

- An 18-DoF analytical inverse-kinematics solver for a hexagonal hexapod
  body with 6 × {coxa, femur, tibia} legs, including reach checks and
  servo-limit validation.
- A 6-oscillator Kuramoto network whose target phase-offset matrix
  smoothly interpolates between the **wave**, **ripple** and **tripod**
  gait patterns as a function of the natural frequency :math:`\\omega`.
- A foot trajectory generator that synthesises Cartesian foot poses
  from CPG phases (linear stance, smoothstep swing, sinusoidal
  step lift) with online translation- and rotation-velocity inputs.
- A *gait coherence* metric that
  measures how closely actual phase differences match the target
  offsets across all coupled pairs, and that does not collapse on
  antiphase tripod gaits the way the global Kuramoto :math:`r` does.
- An interactive 3-D visualiser with a phase-wheel, a rolling
  gait-diagram and a live status panel — all driven from one
  ``FuncAnimation`` loop.

Public API
----------

``Geometry & inverse kinematics``
    :data:`COXA_LENGTH`, :data:`FEMUR_LENGTH`, :data:`TIBIA_LENGTH`,
    :data:`MOUNTS`, :data:`NEUTRAL`, :data:`LEGS`, :data:`BODY_POLY`,
    :class:`JointAngles`, :class:`Vec3`, :func:`ik`, :func:`joint_pts`.

``CPG dynamics``
    :class:`CPGNetwork`.

``Visualisation``
    :class:`CPGViz`, :func:`pick_backend`.
"""

from __future__ import annotations

from .colors import BG, GRID_COL, LEG_COLS, PANEL_BG, gait_colour
from .cpg import CPGNetwork
from .gait import gait_label_from_omega
from .geometry import (
    BODY_POLY,
    COXA_LENGTH,
    DEFAULT_Z,
    FEMUR_LENGTH,
    LEGS,
    MAX_REACH,
    MIN_REACH,
    MOUNTS,
    NEUTRAL,
    SERVO_MAX,
    SERVO_MIN,
    STEP_HEIGHT,
    TIBIA_LENGTH,
    TIBIA_OFFSET,
    JointAngles,
    N,
    Vec3,
    ik,
    joint_pts,
)
from .viz import CPGViz, pick_backend

__all__ = [
    # geometry
    "COXA_LENGTH",
    "FEMUR_LENGTH",
    "TIBIA_LENGTH",
    "TIBIA_OFFSET",
    "DEFAULT_Z",
    "STEP_HEIGHT",
    "MAX_REACH",
    "MIN_REACH",
    "SERVO_MIN",
    "SERVO_MAX",
    "MOUNTS",
    "NEUTRAL",
    "LEGS",
    "BODY_POLY",
    "N",
    "JointAngles",
    "Vec3",
    "ik",
    "joint_pts",
    # cpg
    "CPGNetwork",
    # gait
    "gait_label_from_omega",
    # colors
    "LEG_COLS",
    "BG",
    "PANEL_BG",
    "GRID_COL",
    "gait_colour",
    # visualisation
    "CPGViz",
    "pick_backend",
]

__version__ = "1.0.0"
__author__ = "Jangara Bliss"
__license__ = "MIT"
