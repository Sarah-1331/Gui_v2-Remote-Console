#!/usr/bin/env python3
"""Patch the built-in AC Input and AC Loads widgets for the Remote Console."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

UPSTREAM_COMMIT = "cd8d73475f503699e6e86f6da2fc25181fa282b5"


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
\t\t\tuid: Services.system.veBus.serviceUid ? Services.system.veBus.serviceUid + "/Ac/{ac_path}/L1/V" : ""
\t\t}}
\t\tVeQuickItem {{
\t\t\tid: acCurrent
\t\t\tuid: Services.system.veBus.serviceUid ? Services.system.veBus.serviceUid + "/Ac/{ac_path}/L1/I" : ""
\t\t}}
\t\tVeQuickItem {{
\t\t\tid: acFrequency
\t\t\tuid: Services.system.veBus.serviceUid ? Services.system.veBus.serviceUid + "/Ac/{ac_path}/L1/F" : ""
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
    print("AC Input live values added (VE.Bus ttyS4 ActiveIn L1)")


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
    print("AC Loads live values added (VE.Bus ttyS4 AC Out L1)")


def atomic_write(path: Path, data: str) -> None:
    original_mode = os.stat(path).st_mode
    temp = path.with_suffix(path.suffix + ".remote-console.tmp")
    temp.write_text(data, encoding="utf-8")
    os.chmod(temp, original_mode)
    os.replace(temp, path)



def patch_statusbar(path: Path, mode: str) -> None:
    data = path.read_text(encoding="utf-8")
    _, _, closing, _ = locate(
        data,
        r"\\bRow\\s*\\{",
        lambda body: re.search(r"\\bid\\s*:\\s*connectivityRow\\b", body),
        [
            (r"\\bid\\s*:\\s*wifiButton\\b", "Wi-Fi status button"),
            (r"\\bid\\s*:\\s*mobileButton\\b", "mobile status button"),
        ],
        "Remote Console status-bar connectivity row",
    )
    if "id: remoteConsolePocLabel" in data:
        raise ValueError("Status-bar POC label already exists")
    if mode == "check":
        print("Remote Console status-bar structure recognised")
        return
    label = '''
        Label {
            id: remoteConsolePocLabel
            text: "REMOTE CONSOLE POC"
            font.pixelSize: Theme.font_size_caption
            color: Theme.color_font_primary
            anchors.verticalCenter: parent.verticalCenter
        }
'''
    data = data[:closing] + label + data[closing:]
    atomic_write(path, data)
    print("Static REMOTE CONSOLE POC label added to the status bar")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--expected-commit", default=UPSTREAM_COMMIT)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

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
    for path in (input_path, loads_path, statusbar_path):
        if not path.is_file():
            print(f"ERROR: missing upstream widget: {path}", file=sys.stderr)
            return 2

    try:
        # Validate both files before changing either one.
        patch_input(input_path, "check")
        patch_loads(loads_path, "check")
        patch_statusbar(statusbar_path, "check")
        if args.check_only:
            print(f"Upstream revision verified: {actual}")
            print("Both widgets will resolve the active VE.Bus service through Services.system.veBus.serviceUid")
            return 0
        patch_input(input_path, "apply")
        patch_loads(loads_path, "apply")
        patch_statusbar(statusbar_path, "apply")
    except (OSError, ValueError) as exc:
        print(f"ERROR: AC widget patch failed: {exc}", file=sys.stderr)
        return 2

    print(f"Upstream revision verified: {actual}")
    print("AC Input: dynamically resolved VE.Bus service /Ac/ActiveIn/L1")
    print("AC Loads: dynamically resolved VE.Bus service /Ac/Out/L1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
