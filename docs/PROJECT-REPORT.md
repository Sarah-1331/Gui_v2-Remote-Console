# Project Report

## Objective

Provide selected features from the local GUI-v2 modification set in Victron Remote Console, while keeping the existing local-screen project independent and stable.

## Existing local project boundary

The existing repository is [Sarah-1331/Gui_v2-Mod-Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager). It remains responsible for local GX display modifications and its current installer.

This repository must not silently patch, replace, or change that installer during initial development. A future optional hand-off may be considered only after the Remote Console companion is independently proven. Declining or postponing it must never affect local installation.

## Technical background

GUI-v2 has separate local and remote execution paths. The local GUI uses QML files on the GX device. Remote Console runs a WebAssembly build in the browser and exchanges device data over MQTT. Editing local QML alone does not update the remote interface.

Upstream GUI-v2 also has a plugin mechanism. Upstream development notes state that plugins can be loaded from the filesystem for local use and from MQTT for WASM clients. Plugin integration types have limitations: adding a new menu or page is not the same as modifying an existing built-in widget. Each modification must be assessed individually.

## Compatibility baseline

Do not hard-code one GUI-v2 version as universally correct. At build and install time, record and compare:

- Venus OS version and build identity, where available.
- Installed GUI-v2 version or source revision.
- Remote Console asset layout and required companion files.
- Plugin API and integration types available in that release.
- Target file hashes and current deployment state.

The compatibility matrix must be based on upstream release/source evidence and device checks. A mismatch must stop deployment before backups or file replacement begin.

## Delivery strategy

### Preferred: GUI-v2 plugin

Use the plugin mechanism when the feature fits a supported integration type and the target release supports it in both local and WASM execution paths.

### Alternative: custom WASM build

A custom WASM build may be needed for changes to existing built-in widgets or unsupported plugin integration points. Build from a pinned upstream GUI-v2 revision with project changes applied reproducibly.

Treat the build output as a complete deployment artifact set. Do not assume copying a single WASM file is sufficient; inspect the official workflow and deployment requirements for the selected revision.

## Deployment architecture

The eventual installer must:

1. Detect platform, OS version, GUI-v2 version and target layout.
2. Validate all compatibility requirements.
3. Prepare and verify the complete artifact set.
4. Create a timestamped backup of every file that will change.
5. Stage new files away from the live target.
6. Validate staged files, checksums and companion assets.
7. Deploy atomically where practical.
8. Refresh the GUI/Remote Console using the release-appropriate method.
9. Verify deployment and report the outcome.
10. On failure, restore the exact prior files and verify rollback.

A command returning successfully does not, by itself, prove that service refresh or VRM cache refresh succeeded.

## Logging requirements

Use clear statuses:

- PASS — check completed successfully.
- SKIP — not applicable or already in the requested state.
- FAIL — a required check or operation failed.
- RESTORE — backup or rollback action performed.
- INFO — explanatory information.

Each failure must identify the phase and target. Avoid unexplained numeric status output.

## Development stages

- [x] Create a separate public repository.
- [x] Establish scope and safety boundaries.
- [ ] Pin and document supported Venus OS / GUI-v2 versions.
- [ ] Map each modification to plugin, WASM, backend-data, or unsupported implementation.
- [ ] Implement reproducible CI builds.
- [ ] Add artifact validation and checksums.
- [ ] Implement independent backup, staging, deployment and rollback.
- [ ] Test on the Raspberry Pi test system.
- [ ] Test on the live Cerbo only after the test system passes.
- [ ] Consider optional integration with the local Mod Manager.

## Explicit non-goals for the first stage

- No changes to the local Mod Manager repository.
- No changes to existing local QML modifications.
- No changes to overlay-fs.
- No automatic deployment to a live GX device.
- No installer that guesses the target GUI-v2 version or overwrites unknown files.