# GUI-v2 Remote Console — AC widgets

A clean, dedicated build of Victron GUI-v2 for the Venus OS 3.85 Remote Console, adding live AC Input and AC Loads values.

## Scope
- Upstream source pinned to Victron GUI-v2 commit `cd8d73475f503699e6e86f6da2fc25181fa282b5`.
- AC Input reads VE.Bus `ttyS4`: `/Ac/ActiveIn/L1/V`, `/Ac/ActiveIn/L1/I`, `/Ac/ActiveIn/L1/F`.
- AC Loads reads VE.Bus `ttyS4`: `/Ac/Out/L1/V`, `/Ac/Out/L1/I`, `/Ac/Out/L1/F`.
- Stock widgets, layout, gauge, icons and click behaviour are retained.
- Values appear only when voltage is valid and at least 10 V; invalid current/frequency values show placeholders.
- This project changes the Remote Console web/WASM package only. It does not touch the local touchscreen GUI or the separate Mod Menu repository.

## Build
GitHub Actions checks out the pinned Victron source, applies the AC widget patch, builds the WebAssembly Remote Console package, validates the compressed WASM and checksum, and publishes a downloadable build artifact.

## Device target
Venus OS 3.85, VE.Bus service `com.victronenergy.vebus.ttyS4`. This is intentionally a single-device-instance test build.
