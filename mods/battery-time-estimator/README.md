# Battery Time Estimator — Remote Console Port

## Finding

The current upstream `components/widgets/BatteryWidget.qml` already displays `Services.system.battery.timeToGo` when the value is positive. This means a custom Battery widget patch may not be needed.

The local Mod Manager v1.15 adds a fallback calculation in `dbus_systemcalc.py` and publishes the result as `/Dc/Battery/TimeToGo`, while preserving a native battery `/TimeToGo` value when available.

## Next requirement

Trace the selected battery TTG value through the Venus OS system service and the Remote Console MQTT export into `Services.system.battery.timeToGo`.

- If the existing MQTT path already contains the value, no Remote Console UI change should be made.
- If the local systemcalc value exists but is absent from the remote model, identify the smallest supported data-export change.
- Do not duplicate the Python calculation in QML/JavaScript unless there is a clear technical reason and the units/sign conventions are verified.

## Status

**Conditional / data-path investigation.** No source changes made.
