# Battery Time Estimator — Excluded from Remote Console Build

**Decision: no Remote Console implementation required.**

The local Mod Manager enhancement changes systemcalc and publishes the calculated battery time-to-go at:

```text
/Dc/Battery/TimeToGo
```

The stock upstream GUI-v2 already reads this exact system path in `data/common/ActiveSystemBattery.qml` and displays it through the existing Battery widget.

That means the flow is already:

1. The local systemcalc enhancement calculates or obtains battery time-to-go.
2. systemcalc publishes it at the standard system path.
3. Remote Console's existing system battery model reads that path over its normal data connection.
4. The stock Battery widget displays the value.

**No custom QML, plugin, JavaScript or WASM change is needed for this feature.**

This directory is retained only as a record of the architectural decision. It must not contribute patches or assets to the Remote Console build.

The Battery Time Estimator remains the responsibility of the existing local Mod Manager / systemcalc enhancement.
