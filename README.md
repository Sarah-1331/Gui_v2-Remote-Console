# GUI-v2 Remote Console

This repository builds and distributes our Remote Console GUI-v2 modifications for Venus OS. It is separate from the local Cerbo touchscreen GUI and from the GUI-v2 Mod Manager.

## Release channels

There are exactly two working branches:

| Mod Manager selection | Branch | Purpose |
|---|---|---|
| Stable | `main` | Latest tested and explicitly approved release |
| Test | `test` | Current development build; may contain untested changes |

The Mod Manager always reads the selected branch. It detects the Cerbo's Venus OS firmware version and uses the matching entry in `versions.json` and that firmware folder's manifest. The branch chooses Stable or Test; firmware detection chooses the matching package. Routine promotions do not require Mod Manager changes.

## Current Test build

The current Test build is intended to be functionally identical to the approved Stable build. No GUI modification or patch has been changed for this build; the recent changes are to the build/release workflow and automatic Test manifest handling only.

The purpose of this build is to verify that the Test channel correctly builds, publishes, updates its manifest to the rolling Test package, and installs through the Mod Manager. The user will install and test it on the Cerbo before any new GUI development begins.

After this verification, all further experimental GUI changes are made on `test` only. `main` remains unchanged as the known-working Stable release unless and until a Test change is explicitly approved for promotion.

## Promotion workflow

1. At the start of a development cycle, `test` is an exact copy of `main`.
2. Development and test builds happen on `test` only.
3. Each successful Test build publishes/updates the rolling Test package and automatically updates the Test branch manifest to point to it. This does not alter the Stable manifest or package.
4. Nothing is promoted until the user explicitly confirms that the Test build works and approves promotion.
5. On approval, the confirmed Test source is promoted to `main` and built as a stable release.
6. The Stable manifest points to that build's permanent, commit-specific GitHub Release asset and checksum. It never points to the rolling Test download.
7. After the stable package and manifest are published, `test` is reset to an exact copy of `main`, ready for the next development cycle.

Do not merge unapproved work into `main`. Do not allow later Test builds to change a Stable package. There are no additional release branches or channels.

## Firmware packages

The root `versions.json` maps each supported Venus OS version to its own manifest. A firmware version is available only when its manifest identifies a verified package and checksum.

- Venus OS 3.85 remains unavailable until its package is separately verified for this release process.
- Venus OS 3.86 is built from the pinned Victron GUI-v2 source commit recorded in its manifest. The approved package contains the Live Sensor Status Bar and AC Input/AC Loads widget enhancements.

Each firmware folder has its own manifest and matching package. Do not assume a package built for one Venus OS version is suitable for another.

## Installation and removal

Install through the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). It reads the selected Stable or Test branch, selects the firmware-matched manifest, validates the package checksum, and installs through overlay-fs. Removal restores the original Remote Console files and removes only this Mod Manager's overlay changes and registration.

## Build

The GitHub Actions workflow builds the pinned Victron GUI-v2 source for Venus OS 3.86, validates the expected patch scope, builds the WebAssembly package, and checks the archive and embedded WASM checksum.

- `main` publishes a permanent, commit-specific Stable release.
- `test` publishes the rolling Test release and updates only the Test manifest after a successful build.

The Mod Manager does not need to be changed for routine Test builds or Stable promotions.
