# GUI-v2 Remote Console

This repository builds and distributes our Remote Console GUI-v2 modifications for Venus OS. It is separate from the local Cerbo touchscreen GUI and from the GUI-v2 Mod Manager.

## Release channels

There are exactly two working branches:

| Mod Manager selection | Branch | Purpose |
|---|---|---|
| Stable | `main` | Latest tested and explicitly approved release |
| Test | `test` | Current development build; may contain untested changes |

The Mod Manager always reads the selected branch. It detects the Cerbo's Venus OS firmware version and uses the matching entry in `versions.json` and that firmware folder's manifest. The branch chooses Stable or Test; firmware detection chooses the matching package. Routine promotions do not require Mod Manager changes.

## Promotion workflow

1. At the start of a development cycle, `test` is an exact copy of `main`.
2. Development and test builds happen on `test` only.
3. Nothing is promoted until the user explicitly confirms that the Test build works.
4. On approval, the confirmed Test source is promoted to `main` and built as a stable release.
5. The Stable manifest points to that build's permanent, commit-specific GitHub Release asset and checksum. It never points to the rolling Test download.
6. After the stable package and manifest are published, `test` is reset to an exact copy of `main`, ready for the next development cycle.

Do not merge unapproved work into `main`. Do not allow later Test builds to change a Stable package.

## Firmware packages

The root `versions.json` maps each supported Venus OS version to its own manifest. A firmware version is available only when its manifest identifies a verified package and checksum.

- Venus OS 3.85 remains unavailable on the Stable channel until its package is separately verified for this release process.
- Venus OS 3.86 is built from the pinned Victron GUI-v2 source commit recorded in its manifest. The approved package contains the Live Sensor Status Bar and AC Input/AC Loads widget enhancements.

Each firmware folder has its own manifest and matching package. Do not assume a package built for one Venus OS version is suitable for another.

## Installation and removal

Install through the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). It validates the selected branch's manifest, downloads the firmware-matched archive, checks its SHA-256, and installs through overlay-fs. Removal restores the original Remote Console files and removes only this Mod Manager's overlay changes and registration.

## Build

The GitHub Actions workflow builds the pinned Victron GUI-v2 source for Venus OS 3.86, validates the expected patch scope, builds the WebAssembly package, and checks the archive and embedded WASM checksum. Main publishes a permanent commit-specific Stable release; Test publishes the rolling development release.
