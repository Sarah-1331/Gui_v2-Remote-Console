# Live Sensor Status Bar — Remote Console Port

## Upstream source

`components/StatusBar_Landscape.qml`

The current upstream layout contains a centred clock/weather row and a separate connectivity row, followed by notification/alarm and right-side controls. The older local Mod Manager insertion point cannot be copied without adapting to this current layout.

## Local feature set

The local modification reads internal, external, fridge and hot-water temperature values, water remaining and the GUI colour scheme. It installs light/dark SVG icon variants. In the current installer transformation, hot-water is read but is not included in the displayed sensor row.

## Port requirements

- Confirm each D-Bus service path is exported to the Remote Console MQTT client.
- Use responsive layout rules that do not collide with breadcrumbs, Wi-Fi/mobile status, notifications or alarm controls.
- Package icons as GUI resources or use a remote-safe asset path; local `file:///data/custom-icons` paths are not valid browser assumptions.
- Check landscape and portrait behaviour separately; the local feature currently targets landscape.
- Hide or mark unavailable sensors cleanly when the service is absent or stale.

## Status

**GUI source patch likely required.** No source changes made.
