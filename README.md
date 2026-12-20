# GUI-v2 Remote Console

A dedicated WebAssembly build of Victron GUI-v2 for the Venus OS 3.86 Remote Console. Feature packages are built independently so the Mod Manager can install AC widgets, the live sensor row, or both without enabling unselected features.

## Features

- AC Input: VE.Bus `/Ac/ActiveIn/L1/V`, `/Ac/ActiveIn/L1/I` and `/Ac/ActiveIn/L1/F`.
- AC Loads: VE.Bus `/Ac/Out/L1/V`, `/Ac/Out/L1/I` and `/Ac/Out/L1/F`.
- Status bar sensors: internal temperature, external temperature, fridge temperature and tank level.
- Tank level is displayed in litres.
- Sensor icons are embedded in QML, so no separate icon files need installing.
- The stock GUI-v2 widgets and Remote Console package are retained.
- This project modifies the Remote Console web/WASM package only. It does not modify the Cerbo's local touchscreen GUI and is maintained separately from the Mod Menu repository.

## Compatibility

- Venus OS **v3.86** (upstream GUI-v2 commit `5e17427023354b85d12601ae77408f93e0bc0166`).
- Remote Console installation directory: `/var/www/venus/gui-v2`.
- The AC readings currently target VE.Bus service `com.victronenergy.vebus.ttyS4` (instance 276). The build is intended for this tested device configuration.

## Install on a Cerbo GX

The recommended method is the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). It detects the Venus OS version and selects the correct Remote Console package based on the local modules installed:

- **AC only:** `remote-console-gui-v2-ac-ttyS4-v386.tar.gz`
- **Sensors only:** `remote-console-gui-v2-sensors-ttyS4-v386.tar.gz`
- **AC and Sensors:** `remote-console-gui-v2-all-ttyS4-v386.tar.gz`

The Mod Manager validates the downloaded archive, gzip stream and WASM SHA-256 checksum before replacing the Remote Console package. It preserves the original package under `/data/gui-v2-mod-manager/original` and restarts `/service/vrmlogger`. The local touchscreen GUI under `/opt/victronenergy/gui-v2` is not modified by this integration.

Manual downloads are available from the [releases page](https://github.com/Sarah-1331/Gui_v2-Remote-Console/releases). Always select the asset matching both your Venus OS series and desired feature set.

After installation, reload the Remote Console in your browser.

## Build

GitHub Actions builds three independently validated feature packages for each supported Venus OS series: AC only, sensors only, and both together. The selected QML patches are compiled into the WebAssembly package, then the compressed WASM and SHA-256 checksum are validated before a version-specific release is published.

The Venus OS 3.86 build uses Victron GUI-v2 commit `5e17427023354b85d12601ae77408f93e0bc0166`.
