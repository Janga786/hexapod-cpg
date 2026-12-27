# Firmware and gait simulator for a six-legged robot

[![CI](https://github.com/Janga786/hexapod-cpg/actions/workflows/ci.yml/badge.svg)](https://github.com/Janga786/hexapod-cpg/actions/workflows/ci.yml)

One loop on an Arduino Mega drives 18 servos, holds a compass heading, and backs up and turns when a front foot hits something. Our four-person team at Fort Lewis College built the robot for NASA Space Grant's Colorado Robotics Challenge (October 2025 to April 2026, advisor Dr. Charles Hakes). I led the team, designed the electrical system and extended the firmware.

![A six-legged robot with gray printed legs, blue feet and exposed wiring on sand, with a low course barrier behind it](figures/hexapod_hero.jpg)

| Part | Whose work |
| --- | --- |
| Chassis design and original firmware | [Mark W](https://www.instructables.com/Hexapod-Robot/) |
| Heading hold, gyro calibration, command input and obstacle recovery in [hexapod_full.ino](firmware/hexapod_full/hexapod_full.ino) | Me, on top of Mark W's sketch |
| Electrical system ([wiring](docs/wiring.md)) | Me |
| Building and running the robot ([parts and CAD](hardware/README.md)) | The team, including me |
| Python gait simulator in [sim/](sim) | Me |

My teammates' code for the challenge is in the team's own repositories. The robot also has a [page on my website](https://janga786.github.io/projects/hexapod-nasa-challenge/).

I also built a Python simulator of six coupled oscillators, one per leg, that produces wave, ripple and tripod gaits. It is a simulation, and its code is not what ran on the robot. The robot firmware in this repository is the Arduino sketch above, which walks a tripod gait and has no oscillator code.

## How the firmware works

After startup [the main loop](firmware/hexapod_full/hexapod_full.ino#L276) never calls `delay()`. The fixed frame timer comes from Mark W's sketch. Every frame the loop does the same things in the same order: read the IMU, read the command pins, read the bump switches, compute the joint angles, write 18 servos, print a status line, and plan the next foot positions. A new frame starts every 21.3 ms on average, or 46.9 times a second, [calculated](firmware/README.md#known-issues) from the code and the Mega's clock, not timed on the robot.

A small state machine decides what the legs do:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Walk: command 010
    Idle --> Routine: six other commands
    Walk --> BackUp: front foot hits something
    BackUp --> Turn: after 40 frames
    Turn --> Walk: after 50 frames
```

A new command replaces whatever is running. During the walk the robot steers toward the heading it had when the walk began, so after a [detour](firmware/hexapod_full/hexapod_full.ino#L412) it turns back to the same heading.

[Commands](firmware/hexapod_full/hexapod_full.ino#L355) arrive on three pins and are read only when a confirm switch is pressed, so the pins can change in any order before that. If the IMU does not answer at startup, the firmware says so on the serial port and walks without heading hold. The IMU needs pin 21, the Mega's I2C clock, so the servo that was on that pin moved to pin 8.

<p align="center">
<img src="figures/hexapod_walking_obstacles.jpg" width="48%" alt="The robot among rocks on rough sand, with one leg lifted over a stone">
<img src="animations/dance_routine.gif" width="48%" alt="The robot on a wood floor, swaying its body and lifting its legs">
</p>

*On rough ground with rocks, and running a dance routine indoors.*

[firmware/README.md](firmware/README.md) has the command table, the heading filter and the known issues.

## Heading drift in the field

In field tests the heading drifted. One known source of drift is that a gyro reads a small rate even when the robot stands still. The firmware averages the gyro for one second at startup, subtracts that value from every reading, and mixes in the compass ([calibration](firmware/hexapod_full/hexapod_full.ino#L195), [filter](firmware/hexapod_full/hexapod_full.ino#L326)).

## A simulated ripple gait with two feet down

The simulator's ripple gait could not have held a robot up. Left and right legs swung together. A third of the time only two feet were down, and for moments none. The slow gait stores the offset between opposite legs as -180 degrees and the fast gait as +180. That is the same angle, but the average of the two is 0. [The blend](sim/hexapod_cpg/cpg.py) now takes the shorter way around, and [a test](sim/tests/test_cpg.py) checks that at least three feet stay down.

![Gait diagrams from the simulator for wave, ripple and tripod: six rows per gait, one per leg, with colored bars where the foot is in the air](figures/gait_comparison.png)

The equations and the animations are in [docs/simulator.md](docs/simulator.md).

## Run it

The simulator needs Python 3.10 or newer and no hardware:

```bash
git clone https://github.com/Janga786/hexapod-cpg.git
cd hexapod-cpg
python3 -m venv .venv && source .venv/bin/activate
make dev        # install the package and the test tools
make test       # 35 tests, under a second
make gallery    # redraw the figures and gait animations, about a minute
```

`make sim` opens a live view with keyboard control. It needs a desktop and tkinter (on Ubuntu: `sudo apt install python3-tk`).

The firmware compiles without a board, using [arduino-cli](https://arduino.github.io/arduino-cli/):

```bash
arduino-cli core update-index
arduino-cli core install arduino:avr@1.8.8
arduino-cli lib install Servo@1.3.0 "SparkFun 9DoF IMU Breakout - ICM 20948 - Arduino Library@1.3.2"
arduino-cli compile --fqbn arduino:avr:mega firmware/hexapod_full
```

CI runs the tests on Python 3.10, 3.11 and 3.12 on Ubuntu and macOS, lints the Python code, draws four of the figures, and compiles all three Arduino sketches. The tests cover the simulator; the firmware is only compiled.

## Not tested, not modeled

- After a bump, the code turns toward the side that was hit, while its comments say away. An IMU that stops answering during a walk is not noticed. Both are in the [known issues](firmware/README.md#known-issues), and neither was checked on the robot.
- The firmware has no automated tests. This repository has no field logs and no placement, time or success rate from the competition.
- The simulator has no weight, contact or terrain, and its legs are 28, 84 and 127 mm long where the firmware's are 51, 65 and 121 mm.

## License

The simulator and my firmware changes are under the [MIT License](LICENSE). Mark W's sketches and printed parts keep their own licenses, and the printed parts are for non-commercial use: see [NOTICE.md](NOTICE.md). Field photographs courtesy of Fort Lewis College, used with permission.
