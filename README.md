# GUI-v2 Remote Console Companion

A separate companion project for bringing selected Venus OS GUI-v2 modifications to the Victron Remote Console.

This repository is deliberately separate from [Gui_v2-Mod-Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). The existing local-screen mod manager and its installation flow must remain unchanged while this project is developed and tested.

## Why this project exists

GUI-v2 has two delivery paths:

- **Local GX display:** QML files installed on the GX device.
- **Remote Console:** a WebAssembly (WASM) build running in the browser, with device data exchanged over MQTT.

Changing a local QML file does not, by itself, change the Remote Console interface. Each modification must be assessed for the correct remote implementation route.

## Project principles

1. Keep Remote Console changes independent of the existing local Mod Manager.
2. Prefer the official GUI-v2 plugin mechanism where it supports the required feature.
3. Use a custom WASM build only where plugins cannot provide the required integration.
4. Detect and validate Venus OS / GUI-v2 compatibility before making changes.
5. Back up every target before deployment and provide a verified rollback path.
6. Never overwrite a working installation after a failed check or incomplete build.
7. Log what was checked, changed, skipped, restored, and why.
8. Do not claim a build or device test passed unless it has actually been run and verified.

## Planned modifications

| Modification | Existing local implementation | Remote Console investigation |
|---|---|---|
| Battery Time Estimator | dbus_systemcalc.py | Determine whether data can be exposed through a GUI plugin or needs a WASM/UI change. |
| Live Sensor Status Bar | StatusBar_Landscape.qml and custom icons | Determine whether a suitable plugin surface exists; otherwise assess a WASM build. |
| AC Widget Enhancements | AcInputWidget.qml and AcLoadsWidget.qml | Existing-widget changes may require a custom WASM build; investigate plugin capabilities first. |
| Smaller Solar Widget | SolarYieldWidget.qml | Existing-widget layout change may require a custom WASM build. |

These are investigation targets, not a claim that all four are already supported remotely.

## Repository layout

- docs/ — design notes, compatibility matrix, installation and test procedures.
- mods/ — Remote Console-specific implementations and assets.
- installer/ — independent installer, updater and uninstaller.
- .github/ — CI workflows for reproducible builds and validation.

## Current status

**Stage 0 — repository foundation.** Documentation and safe project boundaries are established. No installer in this repository currently changes a GX device, and no Remote Console files have been deployed.

See [Project Report](docs/PROJECT-REPORT.md) and [Installation and Test Plan](docs/INSTALLATION.md).

## Upstream references

- [Victron gui-v2 source](https://github.com/victronenergy/gui-v2)
- [GUI-v2 releases](https://github.com/victronenergy/gui-v2/releases)
- [GUI-v2 build instructions](https://github.com/victronenergy/gui-v2/wiki/How-to-build-venus-gui-v2)
- [GUI-v2 plugin development guide](https://github.com/victronenergy/gui-v2/wiki/How-to-create-GUIv2-UI-Plugins)

## Safety

This is not an official Victron Energy product. Do not install experimental builds on a production GX device without reviewing compatibility, backup and rollback behaviour.