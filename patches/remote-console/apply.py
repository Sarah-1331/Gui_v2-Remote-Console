#!/usr/bin/env python3
"""Apply the all-in-one AC widget and live sensor enhancements to Remote Console GUI-v2."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

UPSTREAM_COMMIT = "5e17427023354b85d12601ae77408f93e0bc0166"


def brace_end(source: str, opening: int) -> int:
    depth = 0
    quote = None
    escaped = line_comment = block_comment = False
    i = opening
    while i < len(source):
        ch = source[i]
        nxt = source[i + 1] if i + 1 < len(source) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
        elif block_comment:
            if ch == "*" and nxt == "/":
                block_comment = False
                i += 1
        elif quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        elif ch == "/" and nxt == "/":
            line_comment = True
            i += 1
        elif ch == "/" and nxt == "*":
            block_comment = True
            i += 1
        elif ch in ("'", '"') or ord(ch) == 96:
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def locate(source: str, pattern: str, identity, requirements, label: str):
    found = []
    for match in re.finditer(pattern, source, re.MULTILINE):
        opening = source.find("{", match.start(), match.end())
        closing = brace_end(source, opening)
        if closing < 0:
            continue
        body = source[opening + 1:closing]
        if identity(body):
            found.append((match.start(), opening, closing, body))
    if len(found) != 1:
        raise ValueError(f"Expected exactly one {label}; found {len(found)}")
    start, opening, closing, body = found[0]
    for requirement, description in requirements:
        if not re.search(requirement, body, re.MULTILINE | re.DOTALL):
            raise ValueError(f"{label} missing {description}")
    return start, opening, closing, body


def make_live_values(path_kind: str) -> str:
    if path_kind == "input":
        ac_path = "ActiveIn"
    else:
        ac_path = "Out"
    overlay_geometry = (
        "\t\t\twidth: contentLayout.width\n"
        "\t\t\theight: contentLayout.height\n"
        "\t\t\tanchors.left: parent.left\n"
        "\t\t\tanchors.top: parent.top\n"
        if path_kind == "input"
        else "\t\t\tanchors.fill: parent\n"
    )
    return f'''\t\tItem {{
\t\t\tid: liveValuesArea

{overlay_geometry}
\t\t\tLabel {{
\t\t\t\tid: acLiveLabel
\t\t\t\tanchors {{
\t\t\t\t\tleft: parent.left
\t\t\t\t\tright: parent.right
\t\t\t\t\tbottom: parent.bottom
\t\t\t\t\tbottomMargin: Theme.geometry_baseline_spacing
\t\t\t\t}}
\t\t\t\ttext: (acVoltage.valid ? acVoltage.value.toFixed(0) + " V" : "--- V") + "  " +
\t\t\t\t      (acCurrent.valid ? acCurrent.value.toFixed(1) + " A" : "--.- A") + "  " +
\t\t\t\t      (acFrequency.valid ? acFrequency.value.toFixed(1) + " Hz" : "--.- Hz")
\t\t\t\tfont.pixelSize: 22
\t\t\t\tfontSizeMode: Text.Fit
\t\t\t\tminimumPixelSize: 10
\t\t\t\thorizontalAlignment: Text.AlignHCenter
\t\t\t\telide: Text.ElideNone
\t\t\t\tcolor: Theme.color_font_primary
\t\t\t\tvisible: acVoltage.valid && acVoltage.value >= 10
\t\t\t\tz: 100
\t\t\t}}
\t\t}}

\t\tVeQuickItem {{
\t\t\tid: acVoltage
\t\t\tuid: Global.system.veBus.serviceUid ? Global.system.veBus.serviceUid + "/Ac/{ac_path}/L1/V" : ""
\t\t}}
\t\tVeQuickItem {{
\t\t\tid: acCurrent
\t\t\tuid: Global.system.veBus.serviceUid ? Global.system.veBus.serviceUid + "/Ac/{ac_path}/L1/I" : ""
\t\t}}
\t\tVeQuickItem {{
\t\t\tid: acFrequency
\t\t\tuid: Global.system.veBus.serviceUid ? Global.system.veBus.serviceUid + "/Ac/{ac_path}/L1/F" : ""
\t\t}}'''


def patch_input(path: Path, mode: str) -> None:
    data = path.read_text(encoding="utf-8")
    _, _, closing, _ = locate(
        data,
        r"\bLoader\s*\{",
        lambda body: re.search(r"\bid\s*:\s*sideGaugeLoader\b", body)
        and re.search(r"\bsourceComponent\s*:\s*ThreePhaseBarGauge\s*\{", body),
        [
            (r"\bactive\s*:\s*root\._showSideGauge\b", "side gauge activation"),
            (r"\bphaseModel\s*:\s*root\.input\.phases\b", "phase model"),
            (r"\binputMode\s*:\s*true\b", "input mode"),
        ],
        "AC Input side-gauge Loader",
    )
    if "id: liveValuesArea" in data or "id: acVoltage" in data:
        raise ValueError("AC Input live-values overlay already exists")
    if mode == "check":
        print("AC Input widget structure recognised")
        return
    data = data[:closing + 1] + "\n\n" + make_live_values("input") + data[closing + 1:]
    atomic_write(path, data)
    print("AC Input live values added (active VE.Bus service, ActiveIn L1)")


def patch_loads(path: Path, mode: str) -> None:
    data = path.read_text(encoding="utf-8")
    start, _, closing, body = locate(
        data,
        r"\bcontentItem\s*:\s*AcWidgetContent\s*\{",
        lambda _body: True,
        [
            (r"\bwidget\s*:\s*root\b", "widget binding"),
            (r'iconSource\s*:\s*"qrc:/images/acloads\.svg"', "AC Loads icon"),
            (r"\bgaugeValueType\s*:\s*VenusOS\.Gauges_ValueType_RisingPercentage", "gauge type"),
            (r"\bgaugeMaximumValue\s*:\s*[^;\n]+", "gauge maximum"),
        ],
        "AC Loads AcWidgetContent",
    )
    if "id: contentRoot" in data or "id: acVoltage" in data:
        raise ValueError("AC Loads live-values overlay already exists")
    if mode == "check":
        print("AC Loads widget structure recognised")
        return

    line_start = data.rfind("\n", 0, start) + 1
    indent = data[line_start:start]
    if indent.strip():
        raise ValueError("Unexpected AC Loads contentItem indentation")
    shifted = "".join(("\t" + line) if line.strip() else line
                      for line in body.splitlines(keepends=True))
    extras = make_live_values("loads")
    # make_live_values is indented as children of the new wrapper.
    replacement = (
        indent + "contentItem: Item {\n"
        + indent + "\tid: contentRoot\n"
        + indent + "\timplicitWidth: acWidgetContent.implicitWidth\n"
        + indent + "\timplicitHeight: acWidgetContent.implicitHeight\n"
        + indent + "\tanchors.fill: parent\n\n"
        + indent + "\tAcWidgetContent {\n"
        + indent + "\t\tid: acWidgetContent\n"
        + indent + "\t\tanchors.fill: parent" + shifted
        + indent + "\t}\n"
        + extras + "\n"
        + indent + "}"
    )
    data = data[:line_start] + replacement + data[closing + 1:]
    atomic_write(path, data)
    print("AC Loads live values added (active VE.Bus service, AC Out L1)")


def atomic_write(path: Path, data: str) -> None:
    original_mode = os.stat(path).st_mode
    temp = path.with_suffix(path.suffix + ".remote-console.tmp")
    temp.write_text(data, encoding="utf-8")
    os.chmod(temp, original_mode)
    os.replace(temp, path)



def patch_statusbar(path: Path, mode: str) -> None:
    """Port the Mod Manager live sensor row into the Remote Console status bar."""
    import base64
    data = path.read_text(encoding="utf-8")
    if "id: liveSensorRow" in data or "id: waterRemaining" in data:
        raise ValueError("Live sensor status-bar patch already exists")
    marker = '''\tLabel {
\t\tid: clockLabel
\t\tanchors.centerIn: parent
\t\tfont.pixelSize: Theme.font_size_body2
\t\tvisible: !breadcrumbs.visible
\t\ttext: ClockTime.currentTime
\t}

\tRow {
\t\tid: connectivityRow
'''
    if marker not in data:
        raise ValueError("Could not find the landscape status-bar clock/connectivity insertion point")
    if mode == "check":
        print("Remote Console live-sensor status-bar insertion point recognised")
        return
    shapes = {
        "home": '<path d="M3 11L12 3l9 8"/><path d="M5 10v10h14V10"/><path d="M9 21V13h6v8"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a15 15 0 0 1 0 18"/><path d="M5 5a15 15 0 0 1 14 14"/>',
        "snow": '<g transform="translate(12,12)"><g id="arm"><line x1="0" y1="-10" x2="0" y2="0"/><line x1="-2" y1="-8" x2="0" y2="-10"/><line x1="2" y1="-8" x2="0" y2="-10"/></g><use href="#arm" transform="rotate(60)"/><use href="#arm" transform="rotate(120)"/><use href="#arm" transform="rotate(180)"/><use href="#arm" transform="rotate(240)"/><use href="#arm" transform="rotate(300)"/></g>',
        "water": '<path d="M12 2s-5 5-5 8a5 5 0 1 0 10 0c0-3-5-8-5-8zM12 20a3 3 0 0 1-3-3c0-2 2-5 3-6 1 1 3 4 3 6a3 3 0 0 1-3 3z"/>'
    }
    icons = {}
    for name, shape in shapes.items():
        for suffix, colour in (("", "white"), ("B", "black")):
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
                   f'fill="none" stroke="{colour}" stroke-width="1.6" '
                   f'stroke-linecap="round" stroke-linejoin="round">{shape}</svg>')
            icons[name + suffix] = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    custom = '''\tRow {
\t\tid: liveSensorRow
\t\tspacing: 16
\t\tanchors.verticalCenter: parent.verticalCenter
\t\tanchors.right: clockLabel.left
\t\tanchors.rightMargin: 20
\t\tvisible: internalTemp.valid || externalTemp.valid || fridgeTemp.valid
\t\topacity: !breadcrumbs.visible ? 1 : 0
\t\tBehavior on opacity { enabled: Global.animationEnabled
\t\t\tOpacityAnimator { duration: Theme.animation_page_idleOpacity_duration } }
\t\tVeQuickItem { id: internalTemp; uid: "mqtt/temperature/20/Temperature" }
\t\tVeQuickItem { id: externalTemp; uid: "mqtt/temperature/21/Temperature" }
\t\tVeQuickItem { id: fridgeTemp; uid: "mqtt/temperature/22/Temperature" }
\t\t\t\tVeQuickItem { id: waterRemaining; uid: "mqtt/tank/24/Remaining" }
\t\tRow { spacing: 4
\t\t\tvisible: internalTemp.valid
\t\t\tImage { width: 20; height: 20; fillMode: Image.PreserveAspectFit; source: Theme.colorScheme === Theme.Light ? "__HOMEB__" : "__HOME__" }
\t\t\tLabel { text: internalTemp.valid ? internalTemp.value.toFixed(1) + "°C" : "--.-°C"; font.bold: true; font.pixelSize: 18 }
\t\t}
\t\tRow { spacing: 4
\t\t\tvisible: externalTemp.valid
\t\t\tImage { width: 20; height: 20; fillMode: Image.PreserveAspectFit; source: Theme.colorScheme === Theme.Light ? "__GLOBEB__" : "__GLOBE__" }
\t\t\tLabel { text: externalTemp.valid ? externalTemp.value.toFixed(1) + "°C" : "--.-°C"; font.bold: true; font.pixelSize: 18 }
\t\t}
\t\tRow { spacing: 4
\t\t\tvisible: fridgeTemp.valid
\t\t\tImage { width: 20; height: 20; fillMode: Image.PreserveAspectFit; source: Theme.colorScheme === Theme.Light ? "__SNOWB__" : "__SNOW__" }
\t\t\tLabel { text: fridgeTemp.valid ? fridgeTemp.value.toFixed(1) + "°C" : "--.-°C"; font.bold: true; font.pixelSize: 18 }
\t\t}
\t}
\tRow {
\t\tid: water
\t\tspacing: 4
\t\tanchors.verticalCenter: parent.verticalCenter
\t\tanchors.left: alarmButton.visible && alarmButton.enabled ? alarmButton.right : notificationButton.visible ? notificationButton.right : connectivityRow.right
\t\tanchors.leftMargin: 20
\t\tvisible: waterRemaining.valid
\t\topacity: !breadcrumbs.visible ? 1 : 0
\t\tBehavior on opacity { enabled: Global.animationEnabled
\t\t\tOpacityAnimator { duration: Theme.animation_page_idleOpacity_duration } }
\t\tImage { width: 20; height: 20; fillMode: Image.PreserveAspectFit; source: Theme.colorScheme === Theme.Light ? "__WATERB__" : "__WATER__" }
\t\tLabel { text: waterRemaining.valid ? (waterRemaining.value * 1000).toFixed(0) + "L" : ""; font.bold: true; font.pixelSize: 18 }
\t}
'''
    for key, value in icons.items():
        custom = custom.replace("__" + key.upper() + "__", value)
    data = data.replace(marker, marker.replace("\n\tRow {\n\t\tid: connectivityRow\n", "\n" + custom + "\tRow {\n\t\tid: connectivityRow\n"), 1)
    atomic_write(path, data)
    print("Live temperature and fresh-water status indicators added; icons follow Theme.colorScheme (dark=white, light=black)")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--expected-commit", default=UPSTREAM_COMMIT)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument(
        "--feature",
        action="append",
        choices=("ac", "sensors"),
        help="Feature to patch (repeatable); defaults to both features",
    )
    args = parser.parse_args()
    features = set(args.feature or ("ac", "sensors"))

    source = args.source.resolve()
    try:
        actual = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: cannot verify upstream revision: {exc}", file=sys.stderr)
        return 2
    if actual != args.expected_commit:
        print(f"ERROR: unsupported upstream revision {actual}; expected {args.expected_commit}",
              file=sys.stderr)
        return 2

    input_path = source / "components/widgets/AcInputWidget.qml"
    loads_path = source / "components/widgets/AcLoadsWidget.qml"
    statusbar_path = source / "components/StatusBar_Landscape.qml"
    required_paths = []
    if "ac" in features:
        required_paths.extend((input_path, loads_path))
    if "sensors" in features:
        required_paths.append(statusbar_path)
    for path in required_paths:
        if not path.is_file():
            print(f"ERROR: missing upstream component: {path}", file=sys.stderr)
            return 2

    try:
        # Validate every selected feature before changing any source file.
        if "ac" in features:
            patch_input(input_path, "check")
            patch_loads(loads_path, "check")
        if "sensors" in features:
            patch_statusbar(statusbar_path, "check")
        if args.check_only:
            print(f"Upstream revision verified: {actual}")
            print("Selected features validated: " + ", ".join(sorted(features)))
            return 0
        if "ac" in features:
            patch_input(input_path, "apply")
            patch_loads(loads_path, "apply")
        if "sensors" in features:
            patch_statusbar(statusbar_path, "apply")
    except (OSError, ValueError) as exc:
        print(f"ERROR: Remote Console feature patch failed: {exc}", file=sys.stderr)
        return 2

    print(f"Upstream revision verified: {actual}")
    if "ac" in features:
        print("AC Input: Global.system.veBus service UID /Ac/ActiveIn/L1 (backend-aware)")
        print("AC Loads: Global.system.veBus service UID /Ac/Out/L1 (backend-aware)")
    if "sensors" in features:
        print("Live Sensor Status Bar: selected and applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
