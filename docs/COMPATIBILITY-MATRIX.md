# Remote Console Compatibility Matrix

**Research snapshot:** 2026-12-19  
**Status:** source inspection complete for the primary UI components; runtime MQTT verification pending.

| Mod | Local source / behaviour | Matching upstream GUI-v2 source | Plugin fit | Current route |
|---|---|---|---|---|
| Battery Time Estimator | systemcalc publishes `/Dc/Battery/TimeToGo` | `components/widgets/BatteryWidget.qml` already renders `Services.system.battery.timeToGo` | No new plugin needed if the system model's MQTT feed contains the value | Verify data export first; potentially backend-only/local data plus no custom UI patch |
| Live Sensor Status Bar | `StatusBar_Landscape.qml`, custom SVG icons, temperature and tank D-Bus paths | `components/StatusBar_Landscape.qml` | Not a supported plugin insertion point | GUI source patch + WASM build, subject to MQTT data availability |
| AC Widget Enhancements | `AcInputWidget.qml`, `AcLoadsWidget.qml`; voltage/current/frequency and VE.Bus instance handling | `components/widgets/AcInputWidget.qml`, `components/widgets/AcLoadsWidget.qml` | Not a supported plugin insertion point | GUI source patch + WASM build |
| Smaller Solar Widget | preferred size forced to `OverviewWidget_PreferredSize_Any` | `components/widgets/SolarYieldWidget.qml` | Not a supported plugin insertion point | GUI source patch + WASM build |

## Verified source observations

### Battery

The current upstream Battery widget already displays `Services.system.battery.timeToGo` when it is greater than zero. This is a significant simplification: the browser UI may already have the display binding required. The unresolved question is whether the system MQTT model transports the selected battery's `/Dc/Battery/TimeToGo` value in the Remote Console path. Do not change the Battery widget until this is answered.

### Status bar

The current upstream landscape status bar has a centred clock/weather row and a separate connectivity row. The existing local mod's old insertion point must not be reused blindly: upstream layout has evolved. The custom row needs a responsive placement strategy and must be checked for overlap with breadcrumbs, connectivity, notification and alarm controls.

### AC widgets

The current upstream AC Input widget uses the selected input's `inputInfo` and `input` data objects. The AC Loads widget uses `Services.system.showInputLoads` to choose between `load.acIn` and `load.ac`. The local mod's VE.Bus tty selection logic must be reconciled with these current data models rather than copied as an old hard-coded UID.

### Solar

The current upstream Solar widget has a conditional preferred size: it prefers large when phase or history content is available, otherwise it requests any size. The local mod forces `Any` unconditionally. This is a small, well-isolated patch, but it changes layout preference even when large content is available and must be tested on different overview layouts.

## Current upstream source version observation

The current upstream `CMakeLists.txt` inspected for this report declares GUI-v2 version **1.4.9**. This is a moving-branch observation, not a Venus OS compatibility guarantee. A release must pin an exact upstream commit and map it to an explicitly tested Venus OS version.

## Still required

- Runtime-verify that the system MQTT feed carries `/Dc/Battery/TimeToGo` on the target Venus OS release.
- Confirm the sensor UID paths and whether each is available over Remote Console MQTT.
- Inspect the exact latest local AC widget transformation and compare it with current upstream service models.
- Pin an upstream commit before writing patches.
- Establish a baseline CI build before custom code.
