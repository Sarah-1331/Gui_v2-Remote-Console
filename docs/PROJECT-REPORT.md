# Remote Console Project Report

**Date:** 2026-12-19  
**Stage:** Research and architecture. No code has been deployed to a device.

## Objective

Bring the four existing GUI-v2 Mod Manager enhancements to the browser-based Victron Remote Console while keeping the local Mod Manager independent and unchanged.

## Verified upstream architecture

The official `victronenergy/gui-v2` repository describes two execution paths:
- Local GX display: QML running on the GX.
- Remote Console: a WebAssembly build running in the browser, with device data exchanged over MQTT.

Changing QML on the GX therefore does not update the browser build. A Remote Console modification must be incorporated into the WASM build or use an extension point supported by the remote client.

The upstream workflow currently checks out GUI-v2 with recursive submodules, reads Qt and Emscripten versions from `scripts/.env`, installs/caches build dependencies, and runs the project's own `scripts/build-wasm.sh`. That script prepares a complete web asset directory. It renames the HTML entry point to `index.html`, applies JavaScript loader adjustments, writes the uncompressed WASM size, gzips the WASM, writes a SHA-256 checksum and removes the uncompressed binary from the deployment directory.

The upstream wiki documents deployment to `/var/www/venus/gui-v2/` and refreshing the Remote Console through `svc -t /service/vrmlogger`. These are upstream instructions, not yet a validated procedure for this companion.

## Plugin capability boundary

The upstream plugin development work introduced filesystem-loaded plugins for specific page integrations, including settings pages and device-list entries. A subsequent milestone added plugin data export through MQTT so WASM clients can load plugins. The upstream issue for the next phase still identifies broader integration types such as control cards and auxiliary pages as outstanding work.

Conclusion: plugins are relevant for supported additional pages, but are not a general-purpose extension mechanism for changing existing built-in widgets or the status bar. Do not try to force the four current modifications into plugin-only implementations.

## Assessment of the four existing enhancements

### 1. Battery Time Estimator

The local Mod Manager v1.15 modifies `dbus_systemcalc.py`. It uses the selected battery service's native `/TimeToGo` when present; otherwise it calculates a fallback from capacity, installed capacity and battery current, then publishes `/Dc/Battery/TimeToGo`.

**Remote Console decision:** source inspection confirms that upstream `data/common/ActiveSystemBattery.qml` reads `<system service UID>/Dc/Battery/TimeToGo`, and the existing Battery widget already renders `Services.system.battery.timeToGo`. This is exactly the path written by the local systemcalc enhancement. Therefore no Battery widget patch or duplicate browser calculation is indicated. Runtime confirmation that this system path is present in the target's Remote Console MQTT feed remains outstanding.

### 2. Live Sensor Status Bar

The local mod inserts a row into `StatusBar_Landscape.qml` and uses D-Bus bindings for internal, external and fridge temperature, hot-water temperature, water remaining and colour scheme. It installs custom SVG icon variants. The current source reads hot-water temperature but does not display it in the visible row shown in the installer transformation.

**Remote Console decision:** the built-in status bar is not a current plugin extension point. Likely requires a source patch in the GUI-v2 status bar plus confirmation that the sensor paths are exported over MQTT and that icon resources are packaged correctly.

### 3. AC Widget Enhancements

The local mod extends the built-in AC Input and AC Loads widgets with voltage, current and frequency. The installer includes separate preflight checks and a VE.Bus service-instance selection path.

**Remote Console decision:** these are existing built-in widget modifications. Port the current service discovery and validity/visibility behaviour to the matching upstream GUI-v2 components, then build WASM. Do not hardcode a tty instance or assume the local widget's service binding is correct for all systems.

### 4. Smaller Solar Widget

The local mod changes the Solar widget's preferred size to `VenusOS.OverviewWidget_PreferredSize_Any`.

**Remote Console decision:** this is a direct built-in widget behaviour change, not a supported plugin page. Apply a small, context-checked patch to the upstream Solar widget source and include it in the WASM build.

## Proposed implementation

1. Pin the upstream GUI-v2 repository to an exact commit and record its GUI version and build inputs.
2. Create a clean baseline CI build using the upstream build script and workflow approach.
3. Add each enhancement as a small independent patch with strict context checks.
4. Validate the full generated artifact set and its checksums.
5. Only then design the GX deployment transaction and rollback.
6. Test on the Raspberry Pi before any live Cerbo deployment.

A patch-based approach is preferred over maintaining an opaque long-lived fork. Each patch should be independently reviewable and easy to rebase when upstream changes.

## Deployment safety boundary

The companion must only manage the Remote Console web asset directory. It must not edit `/opt/victronenergy/gui-v2/`, systemcalc, overlay-fs or the existing Mod Manager as part of Remote Console deployment. The exact target GUI version and asset layout must be confirmed before writing anything.

## Sources

- https://github.com/victronenergy/gui-v2
- https://github.com/victronenergy/gui-v2/blob/main/.github/workflows/build-wasm.yml
- https://github.com/victronenergy/gui-v2/blob/main/scripts/build-wasm.sh
- https://github.com/victronenergy/gui-v2/issues/2623
- https://github.com/victronenergy/gui-v2/issues/2937
- https://github.com/victronenergy/gui-v2/wiki/How-to-build-venus-gui-v2
- https://github.com/Sarah-1331/Gui_v2-Mod-Manager
