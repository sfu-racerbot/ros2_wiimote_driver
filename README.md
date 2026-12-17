# Wiimote driver

> **Who this is for:** someone running the Wiimote driver, or reading or changing its code.
> **Read first:** [docs/wiimote.md](https://github.com/sfu-racerbot/Racerbot-Car-Workspace/blob/main/docs/wiimote.md) in the car workspace for one-time setup and driving the car with a Wiimote.
> **What's in it:** the one command to start it, what each package and file does, and how to test it.

ROS 2 Jazzy driver for a Nintendo Wiimote (MIT, see `LICENSE`). The car
workspace, [sfu-racerbot/Racerbot-Car-Workspace](https://github.com/sfu-racerbot/Racerbot-Car-Workspace),
builds it as the git submodule `src/racerbot_wiimote`. Change it here, then
move the workspace's submodule pointer.

## Start it

```bash
ros2 launch racerbot_wiimote_driver wiimote_driver_launch.py    # driver only
ros2 launch racerbot_wiimote_driver wiimote_teleop_launch.py    # drive the car (see docs/wiimote.md)
```

Either command checks Bluetooth, then tells you on screen what to press:

- **A Wiimote this computer has paired before:** press any button on it (or 1 and 2 together if it was paired with 1+2).
- **No Wiimote paired yet:** open the battery cover and press the small red **SYNC** button once.

It pairs or reconnects the Wiimote, prints `Wiimote <address> connected`,
and keeps it connected: if the Wiimote sleeps or goes out of range it says
so, and a button press brings it back. If something on the computer is
missing (Bluetooth off, no `hid-wiimote` kernel driver, no xwiimote), it
prints a `[FAIL]` line with the fix instead. `connect:=false` leaves
Bluetooth alone.

Once this computer knows a Wiimote, the launch never pairs a new one by
itself, so another team's Wiimote in pairing mode nearby is never taken. To
add a second Wiimote, run `ros2 run racerbot_wiimote_driver wiimote_connect`
once.

## Highlights

- `racerbot_wiimote_msgs`: buttons, battery, accelerometer, LED and rumble messages.
- `racerbot_wiimote_driver`: `wiimote_driver_node` publishes `sensor_msgs/Joy` on `/wiimote/joy`, raw `/wiimote/buttons`, `/wiimote/accel`, `/wiimote/battery`, and takes `/wiimote/led` and `/wiimote/rumble`.
- `wiimote_teleop_launch.py`: the Wiimote as a control layer (driver + `joy_teleop` → `/teleop`).
- `wiimote_connect`: Bluetooth pair/trust/connect, the guided `--wait` mode the launch files run, a status check, and an auto-reconnect service.
- It never publishes a drive command itself, and never on `/joy`.

## What was fixed from the original driver

| Problem in the original | Effect | Fix |
|---|---|---|
| `CMakeLists.txt` used `ament_target_dependencies()` after keyword `target_link_libraries()` on ament_cmake < 2.7.3 | **never built on Jazzy** (CMake error) | keyword form only |
| one exception (LED permission `-13`, battery read) aborted the whole 200 Hz tick | no `/joy` at all | each output isolated; LED written only on change; battery every 5 s |
| no Wiimote at start | node exited | waits and reconnects every second |
| Wiimote disconnect not detected | last buttons, including the deadman, stayed "held" | disconnect, link stall (0.5 s silence) and no-Wiimote all publish "nothing held" |
| A/B passed through with 2 released | `joy_teleop` went silent instead of commanding a stop | every button and axis zero unless 2 is held |
| `axes.resize(2)` then indexed the configured axis | crash for an axis index above 1 | sized from the largest index |
| published on `/joy` | a Wiimote could act as the F710's LB deadman for autonomy | `/wiimote/joy` |
| one device opened twice, leaked on error paths | | one `xwii_iface`, RAII |

## Files

| File | What it does |
|---|---|
| `racerbot_wiimote_driver/src/joy_mapping.cpp` | Wiimote state → Joy (deadman masking, throttle, tilt filter). No ROS, no xwiimote. |
| `racerbot_wiimote_driver/src/wiimote_device.cpp` | xwiimote wrapper: open, read events, detect disconnect, LEDs, battery, rumble. |
| `racerbot_wiimote_driver/src/wiimote_driver_node.cpp` | The ROS node: connect/reconnect, publish, stall detection. |
| `racerbot_wiimote_driver/config/wiimote_driver.yaml` | Joy layout, tilt calibration, timeouts. |
| `racerbot_wiimote_driver/config/wiimote_teleop.yaml` | `joy_teleop` profile: speed and steering scale. |
| `racerbot_wiimote_driver/scripts/wiimote_connect` | Bluetooth helper (bash). |

## Tests

```bash
colcon test --packages-select racerbot_wiimote_driver && colcon test-result --verbose
```

That runs two tests:

- `test_joy_mapping` (gtest): the deadman masking, throttle, tilt filter and layout checks.
- `test_wiimote_connect` (pytest): the Bluetooth helper against a fake `bluetoothctl`. It also runs unsourced with `python3 -m pytest src/racerbot_wiimote/racerbot_wiimote_driver/test/`.

The car workspace's `tools/wiimote_e2e/run_wiimote_e2e.py` runs the real node with no Wiimote and
the real `joy_teleop` with `wiimote_teleop.yaml`, and checks what reaches
`/teleop`. None of these need a Wiimote; driving one still needs the
wheels-up check in [docs/wiimote.md](https://github.com/sfu-racerbot/Racerbot-Car-Workspace/blob/main/docs/wiimote.md).
