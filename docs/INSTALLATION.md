# Installation and Test Plan

## Current state

There is no deployable installer yet. This repository currently contains project documentation and scaffolding only. Do not run an installation command from this repository on a GX device until a reviewed release explicitly provides one.

## Intended deployment sequence

1. Identify the device and confirm the supported Venus OS platform.
2. Detect the installed GUI-v2 release and Remote Console asset directory.
3. Check that every required target and service is present.
4. Check free space and write permissions.
5. Verify the selected release compatibility manifest.
6. Only after all preflight checks pass, create backups.
7. Stage the complete release artifact set in a temporary directory.
8. Verify hashes and required files before touching live files.
9. Deploy the staged artifact set.
10. Refresh GUI/Remote Console using the method verified for that release.
11. Verify installed files and report the outcome.

A failed preflight must not create partial backups, alter files, restart services, or terminate unrelated local Mod Manager work.

## Backup and rollback requirements

- Preserve original paths, permissions and ownership where practical.
- Record hashes of original and installed files.
- Keep backups outside the deployment staging directory.
- Never delete the previous known-good backup as part of a failed update.
- Roll back only files owned by this companion and only to the matching backup.
- Verify restored hashes after rollback.
- If rollback fails, stop and print exact recovery paths and failed operations.

## Test environments

### Raspberry Pi test system

The initial device test target is the Raspberry Pi test system. Confirm actual OS and GUI-v2 versions at test time; do not rely on historical version notes.

Test at minimum:

- Supported-version detection.
- Unsupported-version rejection without changes.
- Missing-file and missing-service handling.
- Backup creation and integrity.
- Staging validation.
- Successful deployment.
- Failed deployment and rollback.
- Re-run / idempotency.
- Uninstall and preservation of unrelated files.
- Remote Console access from a browser and through VRM where available.

### Production Cerbo GX

Only test on the production Cerbo after the same release has passed the Raspberry Pi test plan and a recoverable backup is available.

## User-visible report

The installer should report:

- Detected Venus OS and GUI-v2 versions.
- Compatibility decision and reason.
- Each mod installed, skipped or failed.
- Backup location.
- Files changed.
- Service refresh result.
- Verification result.
- Rollback result, if applicable.

## Manual recovery

Until an automated installer and rollback have been implemented and tested, make no manual changes to the Remote Console deployment directory using this project.