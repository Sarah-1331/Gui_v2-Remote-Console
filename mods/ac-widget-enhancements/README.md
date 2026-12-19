# AC Widget Enhancements — Remote Console Port

## Upstream source files

- `components/widgets/AcInputWidget.qml`
- `components/widgets/AcLoadsWidget.qml`

## Current upstream data model observations

The AC Input widget obtains `inputInfo` and measurements from its selected input object. The AC Loads widget selects either `Services.system.load.acIn` or `Services.system.load.ac`, depending on `Services.system.showInputLoads`.

This differs from simply binding a hard-coded VE.Bus service UID. The local Mod Manager's service-instance discovery and AC measurement rules must be compared with the current upstream `Services` and AC connection models before porting.

## Port requirements

- Preserve the existing local behaviour: voltage, current and frequency on both AC Input and AC Loads.
- Use the correct active AC input / VE.Bus service data, including non-`ttyS4` systems.
- Follow upstream validity and operational-state handling; never display stale or invalid values as live.
- Confirm units and phase aggregation for single- and three-phase systems.
- Test with AC input absent, present, inverter output only, and differing VE.Bus instances.

## Status

**GUI source patch required for existing built-in widgets.** No source changes made.
