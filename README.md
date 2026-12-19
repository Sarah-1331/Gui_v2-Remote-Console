# GUI-v2 Remote Console Companion

A separate project for bringing selected Venus OS GUI-v2 enhancements to the Victron Remote Console.

This repository is deliberately independent of [Gui_v2-Mod-Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). The local-screen mod manager, its installer and overlay-fs integration remain untouched.

## Current status

**Research and compatibility stage. No installer or deployable WASM package is released.**

The initial technical review confirms that GUI-v2 Remote Console runs a WebAssembly build in the browser and receives device data over MQTT. Local QML edits alone do not change the browser interface.

The official plugin mechanism now supports loading plugin data via MQTT for WASM clients, but its supported integration types remain limited. It is not a general-purpose mechanism for injecting content into existing built-in widgets or the status bar.

## Four enhancements being ported

| Enhancement | Remote Console route under investigation |
|---|---|
| Battery Time Estimator | First verify whether selected battery `/Dc/Battery/TimeToGo` is already exported to the browser over MQTT. If so, likely a UI-only change; if not, identify the backend export requirement. |
| Live Sensor Status Bar | Existing status-bar modification; likely requires a GUI-v2 source patch and WASM build. |
| AC Widget Enhancements | Existing AC Input/AC Loads widget modifications; requires GUI-v2 source changes unless upstream adds a suitable extension point. |
| Smaller Solar Widget | Existing built-in Solar widget layout change; requires a GUI-v2 source change. |

See [Compatibility Matrix](docs/COMPATIBILITY-MATRIX.md) and [Project Report](docs/PROJECT-REPORT.md).

## Architecture and safety principles

- Independent installer, updater, backup and rollback lifecycle.
- No changes to the existing local Mod Manager or overlay-fs.
- Build from a pinned upstream GUI-v2 commit and record provenance.
- Preserve the complete upstream WASM deployment asset set; do not deploy only the `.wasm` binary.
- Preflight compatibility, paths, tools, free space and services before any backup or write.
- Stage and verify the complete package before activation.
- Unknown Venus OS / GUI-v2 versions are rejected by default.
- No deployment to a live Cerbo until the package and rollback path have been tested on the Raspberry Pi.

## Repository layout

- `docs/` — architecture, compatibility, installation and test plans.
- `mods/` — per-enhancement implementation notes and assets.
- `installer/` — independent deployment tooling (not yet implemented).
- `.github/` — reproducible CI build and validation.

## Upstream references

- [Victron gui-v2 source](https://github.com/victronenergy/gui-v2)
- [Upstream WASM workflow](https://github.com/victronenergy/gui-v2/blob/main/.github/workflows/build-wasm.yml)
- [GUI plugin development and lifecycle issue](https://github.com/victronenergy/gui-v2/issues/2937)
- [Initial GUI plugin implementation issue](https://github.com/victronenergy/gui-v2/issues/2623)
- [GUI-v2 build instructions](https://github.com/victronenergy/gui-v2/wiki/How-to-build-venus-gui-v2)

This is an independent community project, not an official Victron Energy product.
