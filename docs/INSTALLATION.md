# Installation and Test Plan

**Status: design only. No installer or supported deployable package exists yet.**

## Scope

The future companion will manage only the Remote Console web assets. Upstream GUI-v2 build documentation identifies this target:

```text
/var/www/venus/gui-v2/
```

The installer must confirm the actual path and layout on the target before any operation.

It must not modify:
- `/opt/victronenergy/gui-v2/` (local GUI source/QML);
- `/opt/victronenergy/dbus-systemcalc-py/`;
- `/data/apps/overlay-fs/` or its data;
- the existing `Gui_v2-Mod-Manager` installer or state;
- unrelated files or applications.

## Preflight: all checks before backup

- Root privileges.
- Venus OS and GUI-v2 version detection.
- Explicit compatibility match against the release manifest.
- Expected Remote Console directory and required files.
- Required tools and service availability.
- Sufficient free space for staging and full backup.
- Valid package manifest and every file checksum.
- No concurrent companion deployment.
- Writable staging location and safe rollback location.

If any preflight check fails, stop without creating a backup or changing the device. Produce a report that names the failed check and reason.

## Release package contract

Every release must include:
- complete upstream-compatible `wasm/` asset set;
- manifest with companion version, upstream repository and exact commit SHA, GUI version, supported Venus OS range and build inputs;
- SHA-256 checksum for each deployed file;
- exact managed file list and destination;
- rollback identifier.

Do not deploy only `venus-gui-v2.wasm`. The upstream packaging script also handles the HTML entry point, JavaScript, Qt loader, icons, branding/support files, compressed WASM, size and checksum metadata.

## Transactional deployment

1. Acquire an exclusive lock.
2. Run every preflight check.
3. Create a timestamped backup outside the live asset directory.
4. Back up every file in the managed file list, preserving metadata.
5. Verify backup hashes against the live source.
6. Extract the release to a new staging directory.
7. Verify all staged paths, sizes and checksums against the manifest.
8. Confirm the managed file list does not unexpectedly include unrelated files.
9. Activate only after the complete staged package passes verification.
10. Restart `/service/vrmlogger` using the service command verified on that target.
11. Verify live file hashes and service state.
12. If activation or post-activation verification fails, restore the complete previous managed set and restart the service.
13. Retain the backup and full report.

Never recursively replace the whole live directory without first proving that every file there belongs to this companion's managed file set.

## Rollback

Rollback must select a specific recorded backup, verify its completeness before changing live files, restore the exact pre-install managed set and metadata, restart the service, verify restored hashes, and retain the backup. It must not delete the only known-good copy.

Removal means restoring the pre-install Remote Console assets. It does not mean deleting web assets or touching the local GUI.

## Test order

1. Static validation and CI artifact checks.
2. Raspberry Pi test system.
3. Confirm local GUI is unchanged.
4. Confirm browser Remote Console loads and standard pages work.
5. Verify each added value against the corresponding live device data.
6. Test failed deployment rollback, normal rollback, reinstall and update.
7. Only after these pass, request explicit live Cerbo testing.

No device test has been performed by this repository's initial documentation work.
