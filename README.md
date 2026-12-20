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

Use the [GUI-v2 Mod Manager](https://github.com/Sarah-1331/Gui_v2-Mod-Manager) to select the matching AC, sensors, or combined package automatically. Manual downloads are available from the [releases page](https://github.com/Sarah-1331/Gui_v2-Remote-Console/releases).
2. Copy the archive to `/data/remote-console-gui-v2.tar.gz` on the Cerbo (for example, using SCP).
3. Run the following as root over SSH:

```sh
set -eu

# Refuse to install on an unverified Venus OS version.
grep -q '20261022164917' /opt/victronenergy/version

TARGET=/var/www/venus/gui-v2
STAGE=/data/gui-v2-remote-console-stage
BACKUP="/var/www/venus/gui-v2.backup-$(date +%Y%m%d-%H%M%S)"

# Extract and validate the package before replacing the live directory.
rm -rf "$STAGE"
mkdir -p "$STAGE"
tar -xzf /data/remote-console-gui-v2.tar.gz -C "$STAGE"
test -s "$STAGE/venus-gui-v2.wasm.gz"
test -s "$STAGE/venus-gui-v2.wasm.sha256"
gzip -t "$STAGE/venus-gui-v2.wasm.gz"

# Validate the uncompressed WASM against the checksum shipped in the package.
(
    cd "$STAGE"
    gzip -dc venus-gui-v2.wasm.gz > venus-gui-v2.wasm
    sha256sum -c venus-gui-v2.wasm.sha256
    rm -f venus-gui-v2.wasm
)

# Keep the existing installation as a rollback copy.
mv "$TARGET" "$BACKUP"
mv "$STAGE" "$TARGET"

# Ask the Remote Console file monitor to reload the package.
svc -t /service/vrmlogger

echo "Installed. Previous GUI-v2 saved at: $BACKUP"
```

After installation, reload the Remote Console in your browser. The local Cerbo touchscreen GUI is not changed.

### Rollback

If you need to restore the previous Remote Console package, replace the live directory with the backup created during installation, then restart the file monitor:

```sh
mv /var/www/venus/gui-v2 /var/www/venus/gui-v2.failed
mv /var/www/venus/gui-v2.backup-YYYYMMDD-HHMMSS /var/www/venus/gui-v2
svc -t /service/vrmlogger
```

Replace the backup directory name with the exact path printed by the installer.

## Build

GitHub Actions checks out the pinned Victron GUI-v2 source, applies the project patches, enables QML cache compilation for runtime validation, builds the WebAssembly package, checks the compressed WASM and its SHA-256 checksum, and publishes a release archive.

Upstream source is pinned to Victron GUI-v2 commit `cd8d73475f503699e6e86f6da2fc25181fa282b5`.
