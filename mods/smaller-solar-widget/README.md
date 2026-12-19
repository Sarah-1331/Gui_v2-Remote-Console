# Smaller Solar Widget — Remote Console Port

## Upstream source

`components/widgets/SolarYieldWidget.qml`

## Current upstream behaviour

The current upstream Solar widget prefers a large footprint when it can show PV inverter phases or the solar history graph; otherwise it requests any available size.

The local Mod Manager modification replaces that conditional expression with:

```qml
preferredSize: VenusOS.OverviewWidget_PreferredSize_Any
```

## Port requirements

- Apply the change as a narrowly scoped patch against the pinned upstream source.
- Confirm the patch matches exactly once; fail the build if the upstream context has changed.
- Test Overview layout with solar chargers only, a single PV inverter, mixed chargers/inverters, and other widgets competing for space.
- Check whether the forced compact preference harms graph/phase visibility or widget layout on larger displays.

## Status

**Small GUI source patch required.** No source changes made.
