# GUI-v2 Remote Console

This repository distributes a managed Remote Console GUI-v2 package for Venus OS. The **Stable** channel is the unmodified upstream Victron GUI-v2 build. The **Test** channel preserves the experimental AC widget and live sensor enhancements.

The Remote Console package is managed as a Mod Manager mod even when Stable contains stock Victron files. This gives both channels the same install, detection, update and removal lifecycle.

## Release channels

| Mod Manager option | Source branch | Contents |
|---|---|---|
| Stable – Stock Victron GUI-v2 | `main` | Clean upstream GUI-v2 package for the matching Venus OS version |
| Test – Development build | `test/current-development` | Experimental development package, including the current AC widget and sensor enhancements |

The `test/current-development` branch is deliberately preserved independently from Stable. Experimental changes must not be promoted to `main` until they have been tested and approved.

## Supported firmware and package discovery

The root `versions.json` file is the authoritative index of supported Venus OS versions. Each version folder contains a `manifest.json` with the exact firmware version, package URL, archive filename, SHA-256 checksum and upstream source provenance.

Current Stable packages:

| Venus OS | Stable status | Package |
|---|---|---|
| 3.86 | Available | [Venus OS 3.86 Stock Remote Console](https://github.com/Sarah-1331/Gui_v2-Remote-Console/releases/tag/venus-os-v3.86-stock-f13b7c70ff668f8db27f43fc31ade4fdd25d175c) |

The 3.86 Stable package is built from Victron's GUI-v2 repository at pinned commit `5e17427023354b85d12601ae77408f93e0bc0166`. The stock workflow checks out that exact upstream commit, makes no enhancement patches or build-script modifications, runs the official WebAssembly build, validates the embedded WASM checksum and publishes a versioned release asset.

The 3.85 package is not advertised as available in Stable until it has a separately verified stock build.

The Test channel uses the manifest files on `test/current-development`; its package may contain experimental changes and is not the Stable release.

Large package archives are hosted as GitHub Release assets rather than committed into Git history. The version folders contain only metadata used for discovery and validation.

## Install on a Cerbo GX

Install through the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). When installing Remote Console, the manager offers Stable or Test; Stable is the default. It detects the installed Venus OS version, reads the selected branch's `versions.json` and matching manifest, validates the release URL and SHA-256, then safely installs the matching package.

Overlay-fs is mandatory; there is no direct-write installation mode. The Mod Manager installs overlay-fs automatically from the separate [Sarah-1331 overlay-fs repository](https://github.com/Sarah-1331/venus-os_overlay-fs) if it is not present. It registers `/var/www/venus` independently of the local GUI and systemcalc overlays, enables overlay-fs, and verifies active mount coverage before changing any Remote Console files. If installation, mounting or verification fails, it stops rather than writing to the underlying Venus OS filesystem.

The original Remote Console files are backed up under `/data/gui-v2-mod-manager/remote-console/original`. The installed package is copied into the existing `/var/www/venus/gui-v2` directory in place; the overlay mountpoint and its `gui-v2` child directory are never renamed, removed or replaced.

## Removal

Remote Console is always treated as a Mod Manager mod, including the Stable stock build. The manager detects its installation using its own marker and records the selected channel. **Remove Remote Console** restores the original Venus OS files in place and removes only package-added files and this Mod Manager's overlay registration. Shared overlay data and other applications' registrations are preserved.

The local touchscreen GUI under `/opt/victronenergy/gui-v2` is managed separately and is not replaced by this Remote Console package.

## Repository layout

```
versions.json
Venus OS 3.86/
  manifest.json
patches/
  remote-console/
    apply.py
.github/
  workflows/
    build-wasm.yml
    build-stock-v386.yml
```

## Build and promotion policy

Stable builds are generated from pinned upstream Victron source with no experimental patches. Test builds remain on `test/current-development`. A package must pass source verification, build, archive integrity and checksum validation before its manifest is marked available. Never point Stable at a development artifact.
