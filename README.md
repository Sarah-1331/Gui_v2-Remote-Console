# GUI-v2 Remote Console

A single all-in-one WebAssembly build of Victron GUI-v2 for the Venus OS 3.86 Remote Console. The package contains both AC widget enhancements and the live sensor status row. There are no separate AC, Sensors or combined builds.

## Included enhancements

- AC Input: VE.Bus `/Ac/ActiveIn/L1/V`, `/Ac/ActiveIn/L1/I` and `/Ac/ActiveIn/L1/F`.
- AC Loads: VE.Bus `/Ac/Out/L1/V`, `/Ac/Out/L1/I` and `/Ac/Out/L1/F`.
- Status bar sensors: internal temperature, external temperature, fridge temperature and tank level.
- Tank level is displayed in litres.
- Sensor icons are embedded in QML, so no separate icon files need installing.
- The stock GUI-v2 widgets and Remote Console package are retained.
- This project modifies the Remote Console web/WASM package only. It does not modify the Cerbo's local touchscreen GUI and is maintained separately from the Mod Manager repository.

## Compatibility

- Venus OS **v3.86** (upstream GUI-v2 commit `5e17427023354b85d12601ae77408f93e0bc0166`).
- Remote Console installation directory: `/var/www/venus/gui-v2`.
- The AC readings resolve the active VE.Bus service through GUI-v2 (`Global.system.veBus.serviceUid`), rather than hard-coding a `ttyS` instance.

## Install on a Cerbo GX

The recommended method is the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). It detects the Venus OS version and installs the one matching all-in-one Remote Console package:

- `remote-console-gui-v2-ttyS4-v386.tar.gz`

The Mod Manager validates the downloaded archive, gzip stream and WASM SHA-256 checksum before replacing the Remote Console package. It preserves the original package under `/data/gui-v2-mod-manager/original` and restarts `/service/vrmlogger`. The local touchscreen GUI under `/opt/victronenergy/gui-v2` is not modified by this integration.

Manual downloads are available from the [releases page](https://github.com/Sarah-1331/Gui_v2-Remote-Console/releases). Select the asset matching your Venus OS series.

After installation, reload the Remote Console in your browser.

## Repository layout

- `patches/remote-console/apply.py` contains the combined AC-widget and live-sensor QML patcher.
- `.github/workflows/build-wasm.yml` validates the pinned upstream source, applies both enhancements, builds the WebAssembly package and publishes the versioned release.

## Build

GitHub Actions currently creates the all-in-one package for Venus OS 3.86. The AC and Sensors QML patches are both applied, compiled into the WebAssembly package, then the compressed WASM and SHA-256 checksum are validated before a version-specific release is published.

The Venus OS 3.86 build uses Victron GUI-v2 commit `5e17427023354b85d12601ae77408f93e0bc0166`.
