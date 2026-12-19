# Remote Console Compatibility Matrix

**Research snapshot:** 2026-12-19  
**Status:** source inspection complete for the primary UI components.

| Mod | Local source / behaviour | Matching upstream GUI-v2 source | Remote Console decision |
|---|---|---|---|
| Battery Time Estimator | systemcalc publishes `/Dc/Battery/TimeToGo` | `data/common/ActiveSystemBattery.qml` already binds that path; Battery widget renders it | **Excluded from Remote Console build.** Existing systemcalc change already feeds the stock Remote Console UI. |
| Live Sensor Status Bar | `StatusBar_Landscape.qml`, custom SVG icons, temperature and tank D-Bus paths | `components/StatusBar_Landscape.qml` | GUI source patch + WASM build |
| AC Widget Enhancements | `AcInputWidget.qml`, `AcLoadsWidget.qml`; voltage/current/frequency and VE.Bus instance handling | `components/widgets/AcInputWidget.qml`, `components/widgets/AcLoadsWidget.qml` | GUI source patch + WASM build |
| Smaller Solar Widget | preferred size forced to `OverviewWidget_PreferredSize_Any` | `components/widgets/SolarYieldWidget.qml` | GUI source patch + WASM build |

## Confirmed Battery Time Estimator exclusion

The local Battery Time Estimator changes systemcalc and publishes the calculated value at the existing system path `/Dc/Battery/TimeToGo`. Upstream GUI-v2's `data/common/ActiveSystemBattery.qml` already binds to that exact path, and the stock Battery widget already displays the resulting `Services.system.battery.timeToGo` value.

Therefore this is not a Remote Console UI modification. The existing systemcalc enhancement supplies the data; the unmodified stock Remote Console displays it. There is no reason to include Battery Time Estimator code or a Battery widget patch in this repository's WASM build.

## Other source observations

### Status bar

The current upstream landscape status bar has a centred clock/weather row and a separate connectivity row. The local mod's old insertion point must not be reused blindly. The custom row needs a responsive placement strategy and must be checked for overlap with breadcrumbs, connectivity, notification and alarm controls.

### AC widgets

The current upstream AC Input widget uses the selected input's `inputInfo` and `input` data objects. The AC Loads widget uses `Services.system.showInputLoads` to choose between `load.acIn` and `load.ac`. The local mod's VE.Bus tty selection logic must be reconciled with these current upstream data models rather than copied as an old hard-coded UID.

### Solar

The current upstream Solar widget has a conditional preferred size: it prefers large when phase or history content is available, otherwise it requests any size. The local mod forces `Any` unconditionally. This is a small, well-isolated patch, but it changes layout preference even when large content is available and must be tested on different Overview layouts.

## Current upstream source version observation

The current upstream `CMakeLists.txt` inspected for this report declares GUI-v2 version **1.4.9**. This is a moving-branch observation, not a Venus OS compatibility guarantee. A release must pin an exact upstream commit and map it to an explicitly tested Venus OS version.

## Still required

- Confirm the sensor UID paths and whether each is available over Remote Console MQTT.
- Inspect the exact latest local AC widget transformation and compare it with current upstream service models.
- Pin an upstream commit before writing patches.
- Establish a baseline build before custom code.
