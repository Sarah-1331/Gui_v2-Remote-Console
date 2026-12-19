# Remote Console Project Report

**Date:** 2026-12-19  
**Stage:** Research and architecture. No code has been deployed to a device.

## Objective

Port the three GUI-v2 UI enhancements from the separate Mod Manager to the browser-based Victron Remote Console while keeping the local Mod Manager independent and unchanged.

The Battery Time Estimator is explicitly out of scope: it changes systemcalc, and the stock Remote Console already consumes the same standard system battery time-to-go path.

## Verified upstream architecture

The official `victronenergy/gui-v2` repository describes two execution paths:
- Local GX display: QML running on the GX.
- Remote Console: a WebAssembly build running in the browser, with device data exchanged over MQTT.

Changing QML on the GX therefore does not update the browser interface. A Remote Console UI modification must be incorporated into the WASM build or use an extension point supported by the remote client.

The upstream workflow checks out GUI-v2 with recursive submodules, reads Qt and Emscripten versions from `scripts/.env`, installs/caches build dependencies, and runs `scripts/build-wasm.sh`. That script prepares a complete web asset directory, including the HTML entry point, JavaScript loader, compressed WASM, size and checksum metadata.

The upstream wiki documents deployment to `/var/www/venus/gui-v2/` and refreshing the Remote Console through `svc -t /service/vrmlogger`. These are upstream instructions, not yet a validated procedure for this companion.

## Plugin capability boundary

The upstream plugin development work introduced filesystem-loaded plugins for specific page integrations, including settings pages and device-list entries. A subsequent milestone added plugin data export through MQTT so WASM clients can load plugins. The current plugin integration types do not provide a general-purpose mechanism for changing existing built-in widgets or the status bar.

Conclusion: plugins are relevant for supported additional pages, but are not a drop-in port for the three existing built-in UI modifications.

## Scope decision: Battery Time Estimator excluded

The Battery Time Estimator is not part of the Remote Console build.

The local Mod Manager enhancement changes systemcalc and publishes the battery time-to-go value at `/Dc/Battery/TimeToGo`. Upstream GUI-v2's `data/common/ActiveSystemBattery.qml` already binds the active system battery's `timeToGo` to that exact path, and the stock Battery widget already renders `Services.system.battery.timeToGo`.

Therefore the existing systemcalc enhancement supplies the data and the unmodified Remote Console displays it. No Battery widget patch, plugin, JavaScript or WASM change is required. This repository records the decision but must not include Battery Time Estimator code or assets in its build.

## Three UI enhancements being ported

### 1. Live Sensor Status Bar

The local mod inserts a row into `StatusBar_Landscape.qml` and uses D-Bus bindings for internal, external and fridge temperature, hot-water temperature, water remaining and colour scheme. It installs custom SVG icon variants. The current source reads hot-water temperature but does not display it in the visible row shown in the installer transformation.

**Remote Console decision:** the built-in status bar is not a current plugin extension point. A source patch in the GUI-v2 status bar is likely required, along with confirmation that sensor paths are exported over MQTT and that icon resources are packaged correctly.

### 2. AC Widget Enhancements

The local mod extends the built-in AC Input and AC Loads widgets with voltage, current and frequency. The installer includes separate preflight checks and a VE.Bus service-instance selection path.

**Remote Console decision:** these are existing built-in widget modifications. Port the current service discovery and validity/visibility behaviour to the matching upstream GUI-v2 components, then build WASM. Do not hardcode a tty instance or assume the local widget's service binding is correct for all systems.

### 3. Smaller Solar Widget

The local mod changes the Solar widget's preferred size to `VenusOS.OverviewWidget_PreferredSize_Any`.

**Remote Console decision:** this is a direct built-in widget behaviour change, not a supported plugin page. Apply a small, context-checked patch to the upstream Solar widget source and include it in the WASM build.

## Proposed implementation

1. Pin the upstream GUI-v2 repository to an exact commit and record its GUI version and build inputs.
2. Create a clean baseline CI build using the upstream build script and workflow approach.
3. Add each of the three UI enhancements as a small independent patch with strict context checks.
4. Validate the full generated artifact set and its checksums.
5. Only then design the GX deployment transaction and rollback.
6. Test on the Raspberry Pi before any live Cerbo deployment.

## Deployment safety boundary

The companion must only manage the Remote Console web asset directory. It must not edit `/opt/victronenergy/gui-v2/`, systemcalc, overlay-fs or the existing Mod Manager as part of Remote Console deployment. The systemcalc Battery Time Estimator remains separately managed by the existing Mod Manager.

## Sources

- https://github.com/victronenergy/gui-v2
- https://github.com/victronenergy/gui-v2/blob/main/.github/workflows/build-wasm.yml
- https://github.com/victronenergy/gui-v2/blob/main/scripts/build-wasm.sh
- https://github.com/victronenergy/gui-v2/issues/2623
- https://github.com/victronenergy/gui-v2/issues/2937
- https://github.com/victronenergy/gui-v2/wiki/How-to-build-venus-gui-v2
- https://github.com/Sarah-1331/Gui_v2-Mod-Manager
