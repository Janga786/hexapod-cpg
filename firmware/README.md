# Firmware

Three sketches for the Arduino Mega 2560.

| Sketch | What it does | By |
| --- | --- | --- |
| [`hexapod_full/`](hexapod_full/) | Runs the robot: heading hold, obstacle recovery, commands, motion routines | Mark W, extended for this robot |
| [`legacy_ps2/`](legacy_ps2/) | The original gamepad firmware, unchanged: tripod, wave, ripple and tetrapod gaits as fixed step tables | Mark W |
| [`ps2_test/`](ps2_test/) | Prints gamepad input to the serial port, unchanged | Mark W |

Source and license of Mark W's work: [`NOTICE.md`](../NOTICE.md).

## Build

CI compiles all three with the versions in [`ci.yml`](../.github/workflows/ci.yml). For the main sketch:

```bash
arduino-cli core install arduino:avr@1.8.8
arduino-cli lib install Servo@1.3.0 "SparkFun 9DoF IMU Breakout - ICM 20948 - Arduino Library@1.3.2"
arduino-cli compile --fqbn arduino:avr:mega firmware/hexapod_full
```

With these versions it takes 28,796 bytes of flash (11%) and 2,058 bytes of RAM (25%). The two gamepad sketches also need Bill Porter's [PS2X library](https://github.com/madsci1016/Arduino-PS2X), copied into the Arduino `libraries` folder.

## hexapod_full

### Commands

Three pins carry a 3-bit command. A fourth, the confirm switch, says when to read them. The bits are read only at the moment the switch is pressed, so set them first. The pins are active low: a switch to ground reads as 1.

| Code | Behavior |
| --- | --- |
| `000` | Stand still |
| `001` | Wave the front-right leg |
| `010` | **Walk forward** with heading hold and obstacle recovery |
| `011` | Sway side to side |
| `100` | Bounce up and down, about 3 times a second |
| `101` | Twist the body |
| `110` | Stomp, three legs at a time |
| `111` | Play the routines one after another, about 3 s each |

Only the walk uses the sensors. The routines are fixed motions.

### One frame

[`loop()`](hexapod_full/hexapod_full.ino#L276) does the same things in the same order every frame:

1. Read the IMU and update the heading.
2. Read the command pins.
3. Read the two bump switches.
4. Compute the joint angles for six legs and write 18 servos.
5. Update the battery lights and print one status line.
6. Compute the foot positions for the next frame.

### Heading hold

At startup, with the robot still, the firmware averages the gyro for one second. That average is the rate the gyro shows at rest, and it is subtracted from every later reading.

Each frame then does this:

```text
predicted = heading + (gyro rate - rest rate) * 0.02 s
heading   = predicted + 0.05 * (compass - predicted)
turn      = 3.0 * (heading at the start of the walk - heading), limited to +/-127
```

The gyro is smooth but drifts. The compass is noisy but does not add up small errors the way a gyro does. The mix follows the gyro from frame to frame and the compass over about 0.4 s. The two constants are `COMP_ALPHA` and `HEADING_KP` in [`config.h`](hexapod_full/config.h).

If the IMU does not answer at startup, the firmware says so on the serial port and walks without heading hold.

### Obstacle recovery

A new press on a front bump switch during the walk starts this sequence:

```text
walk -> back up (40 frames) -> turn (50 frames) -> walk
```

The heading to hold does not change, so after the turn the robot steers back to its original course. Presses during the sequence are ignored.

### Tuning

[`config.h`](hexapod_full/config.h) holds the pin map, the heading constants, the bump timings, the walking speed, the step height, the geometry and the servo offsets. Some constants are still in the sketch: the stride lengths, the step duration, the servo pulse limits, two leg-angle offsets, the battery scale and the size of every routine.

## Known issues

These come from reading the code, and the numbers follow from its constants. None of them was measured on the robot, and the sketch's code has not been changed. Some of its comments still say something else.

**Walking**

- **The turn after a bump goes toward the side that was hit.** A left hit sets a positive turn ([line 423](hexapod_full/hexapod_full.ino#L423)). With X forward and Y right, as in `config.h`, a positive turn is to the left. The comments and the serial text say right. Either the sign is wrong or the two switches are swapped on the robot.
- **The turn is timed, not measured.** It lasts 50 frames. A step takes 27 frames and turns the robot by at most 35 degrees, so the turn stays below 70 degrees even without slip.
- **An IMU that stops answering is not noticed.** The check runs only at startup. Later, [`update_heading()`](hexapod_full/hexapod_full.ino#L326) returns early when there is no new data, the heading stays frozen, and the last turn command stays in force.
- **A stuck I2C bus would stop the loop.** The timeout of the Arduino Wire library is off by default and the sketch does not use the watchdog timer.
- **One low reading of a bump switch counts as a hit.** The 1.5 s lockout starts after the hit, and the recovery takes longer (90 frames, about 1.9 s), so the lockout does almost nothing. A switch that stays pressed triggers once.
- **The compass is used raw.** [`update_heading()`](hexapod_full/hexapod_full.ino#L326) takes the angle straight from the X and Y readings. Nothing corrects for the body tilting or for magnetic fields on the robot, such as those of 18 servo motors.
- **Small heading errors are not corrected.** Integer division turns any error below 1.33 degrees into zero. Corrections come in steps of 1 degree and reach their limit at 42 degrees.
- **The feet jump between phases.** The walk and the back-up ramp up over 15 frames. The turn does not, and every change of phase puts the feet back to their home position in one frame.

**Timing**

- **The loop runs at 46.9 frames a second, not 50.** The check is "more than 20 ms", and the Mega's millisecond clock moves in steps of 1.024 ms. Five frames of every six last 21 steps and one lasts 20, which is 21.33 ms on average. The heading filter still assumes 20 ms.

**Routines**

- **The wave asks for points the leg cannot reach.** At the inner end of the wave the foot would be 41 mm from the second joint, and the leg cannot fold below 56 mm. [`leg_IK()`](hexapod_full/hexapod_full.ino#L768) skips such a point without a message, so the leg pauses there.
- **The frame counter overflows.** It is a 16-bit integer, so after about 11.6 minutes in one routine it turns negative. The waving leg then stops for another 11.6 minutes, or until the next command.

**Hardware**

- **The battery lights assume a 3-cell pack.** The scale runs from 10.2 to 12.3 V. A 2-cell pack would always show one red light.
- **The gamepad sketches need different wiring.** `legacy_ps2` drives the femur servo of leg 1 on pin 21 and uses pins 3 and 5 for the gamepad. On this robot that servo is on pin 8, because pin 21 is the I2C clock that the IMU needs, and pins 3 and 5 are the bump switches.

There are no automated tests for the firmware, and no logs from the field are kept here.

## Hardware

Pin map: [`docs/wiring.md`](../docs/wiring.md). Parts: [`hardware/README.md`](../hardware/README.md).
