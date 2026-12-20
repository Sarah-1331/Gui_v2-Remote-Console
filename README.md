# GUI-v2 Remote Console

A single all-in-one WebAssembly build of Victron GUI-v2 for each supported Venus OS release. Each firmware version receives one complete package containing the AC widget enhancements and live sensor status row. There are no separate AC-only or Sensors-only Remote Console packages.

## Included enhancements

- AC Input: active VE.Bus service `/Ac/ActiveIn/L1/V`, `/Ac/ActiveIn/L1/I` and `/Ac/ActiveIn/L1/F`.
- AC Loads: active VE.Bus service `/Ac/Out/L1/V`, `/Ac/Out/L1/I` and `/Ac/Out/L1/F`.
- Status bar sensors: internal temperature, external temperature, fridge temperature and tank level.
- Tank level is displayed in litres.
- Sensor icons are embedded in QML and follow the active GUI colour scheme.
- Stock GUI-v2 widgets and Remote Console functionality are retained.
- This project changes the Remote Console web/WASM package only. It does not modify the Cerbo's local touchscreen GUI and remains separate from the Mod Manager repository.

## Version support and package discovery

The root `versions.json` file is the authoritative index of supported Venus OS versions. Each version folder contains its own `manifest.json`, which records:

- Exact Venus OS firmware version.
- Package availability.
- GitHub Release download URL and archive filename.
- SHA-256 checksum.
- Pinned upstream Victron GUI-v2 commit, where recorded.

Current supported packages:

| Venus OS | Status | Package |
|---|---|---|
| 3.85 | Available | Existing verified release retained |
| 3.86 | Available | Latest all-in-one release: [venus-os-v3.86-7aa1bf3c](https://github.com/Sarah-1331/Gui_v2-Remote-Console/releases/tag/venus-os-v3.86-7aa1bf3c920dc423a13728875f31ea2ad170203c) |

The existing 3.85 release asset and checksum have been retained unchanged. The 3.86 manifest now points to the latest all-in-one release asset and its SHA-256 digest. The original upstream commit for the legacy 3.85 package was not recorded in the Mod Manager configuration, so its manifest deliberately leaves that field unset rather than guessing.

To add support for a future Venus OS release, add a folder named `Venus OS X.YY`, add its manifest, publish the matching all-in-one archive as a GitHub Release asset, and add the folder's manifest path to `versions.json`. Mod Manager reads this index and selects the exact matching firmware version; it does not need a new hard-coded case for each release.

Large package archives are hosted as GitHub Release assets rather than committed into Git history. The version folders hold the small metadata files used for discovery and validation.

## Install on a Cerbo GX

Use the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). It detects the installed Venus OS version, reads `versions.json`, validates the matching version manifest, downloads the release asset and checks its SHA-256 before staging the Remote Console replacement.

The original Remote Console package is backed up independently under `/data/gui-v2-mod-manager/remote-console/original`. The local touchscreen GUI under `/opt/victronenergy/gui-v2` is not modified.

Manual downloads are available from the [releases page](https://github.com/Sarah-1331/Gui_v2-Remote-Console/releases). Select the asset matching your Venus OS series.

## Repository layout

```
versions.json
Venus OS 3.85/
  manifest.json
Venus OS 3.86/
  manifest.json
patches/
  remote-console/
    apply.py
.github/
  workflows/
    build-wasm.yml
```

## Build

The GitHub Actions workflow currently builds the all-in-one Venus OS 3.86 package from the pinned Victron GUI-v2 commit `5e17427023354b85d12601ae77408f93e0bc0166`. It validates the expected upstream source, applies both enhancement groups, enables QML cache compilation, builds the WebAssembly package, and validates the gzip stream and embedded WASM SHA-256.

A new firmware version must not be marked available until its upstream commit has been pinned and the resulting package has passed the build and archive checks.
