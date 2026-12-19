# Battery Time Estimator — Remote Console Port

## Finding: no Battery widget patch appears necessary

The current upstream GUI-v2 source already binds the active system battery's time-to-go to:

```text
<system service UID>/Dc/Battery/TimeToGo
```

This is defined in `data/common/ActiveSystemBattery.qml` as a `VeQuickItem`. The upstream Battery widget already renders `Services.system.battery.timeToGo` when it is positive.

The local Mod Manager v1.15 publishes its fallback estimate at the same system path, `/Dc/Battery/TimeToGo`, while preserving the selected battery service's native `/TimeToGo` value when present.

## Consequence

The local systemcalc enhancement should flow into the Remote Console through the existing system service data model; no custom Battery widget or plugin implementation should be needed.

## Remaining validation

Confirm on the target Venus OS release that the system MQTT feed exposes the modified system path to the Remote Console. This is a runtime validation step; it has not yet been tested on the user's device.

## Status

**Strong source-level compatibility; runtime MQTT confirmation pending.** No GUI source changes made.
