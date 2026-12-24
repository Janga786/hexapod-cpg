# Wiring: Arduino Mega 2560

Pin map for `hexapod_full`. The sketch reads the pins from
[`config.h`](../firmware/hexapod_full/config.h), so that file wins if the
two ever differ. The gamepad sketches use some of these pins differently, see
[Known issues](../firmware/README.md#known-issues).

## Servos (18 channels, 3 per leg)

| Leg | Position    | Coxa | Femur | Tibia |
| --- | ----------- | ---: | ----: | ----: |
| 1   | front right |   19 |     8 |    23 |
| 2   | mid right   |   25 |    27 |    29 |
| 3   | back right  |   31 |    33 |    35 |
| 4   | back left   |   37 |    39 |    41 |
| 5   | mid left    |   43 |    45 |    47 |
| 6   | front left  |   49 |    51 |    53 |

Legs are numbered clockwise from above, starting at the front right.

All servos are powered through the SBEC, *not* from the Arduino's 5 V
rail.  Servo signal pins go directly to the Mega; servo grounds and
the SBEC ground are common to the Arduino ground.

## IMU (SparkFun ICM-20948)

| ICM pin | Mega pin | Notes |
| ------- | -------- | ----- |
| VDD     | 3V3      | not 5 V |
| GND     | GND      |         |
| SDA     | 20 (SDA) | shared with any other I²C devices |
| SCL     | 21 (SCL) |         |
| AD0     | tied high → I²C address `0x69` | (`IMU_AD0_VAL = 1` in `config.h`) |

## 3-bit binary command + confirm

| Function | Mega pin | Logic |
| -------- | -------- | ----- |
| Confirm  | A2       | falling edge (switch pressed) reads the command |
| Bit 2 (MSB) | A3    | active low |
| Bit 1    | A4       | active low |
| Bit 0 (LSB) | A5    | active low |

All four pins use `INPUT_PULLUP`; tie an external switch to ground to
assert.

## Bump sensors

| Foot   | Mega pin |
| ------ | -------: |
| Front-left  |  3 |
| Front-right |  5 |

Normally-open switches; `INPUT_PULLUP` and pull to ground when pressed.
A press during the walk makes the robot back up and turn. The direction of
that turn is a [known issue](../firmware/README.md#known-issues).

## Battery monitor

A resistor divider drops the LiPo bus voltage to the 0–5 V analog
range.  Read on `A0` and averaged over a 50-sample sliding window in
firmware.  The LED bar is green from 4 lights up and red below that.  The
scale runs from 10.2 to 12.3 V, which fits a 3-cell pack.

## LED bar (8 dual-colour LEDs)

| LED# | Red pin | Green pin |
| ---- | ------: | --------: |
| 1    |     22 |        24 |
| 2    |     26 |        28 |
| 3    |     30 |        32 |
| 4    |     34 |        36 |
| 5    |     38 |        40 |
| 6    |     42 |        44 |
| 7    |     46 |        48 |
| 8    |     50 |        52 |

In `hexapod_full` the bar shows only the battery. `legacy_ps2` also uses it
to show the selected gait and mode.

## Power tree

```
LiPo  ────────┬──► SBEC ──► servos, Arduino
              └──► resistor divider ──► A0 (battery monitor)
```

On the robot the Arduino runs from the LiPo, *not* from USB.  Always
disconnect the LiPo before plugging in USB for firmware uploads.
