#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Strict LFTRACE parser and provider-versus-native comparator.

The provider harness and the independent native reference each write one
`LFTRACE 1` file. This module rejects a missing, extra, duplicated or reordered
record, requires a positive advance-record count, and compares the shared guest
visible fields exactly. It never treats a zero-record or malformed trace as a
pass.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

XRGB_CONFIGURATION = "glueyneo-mvs-v1"
RGB24_CONFIGURATION = "glueyneo-mvs-v1-rgb24"
ADVANCE_COUNT = 6

PHASES = {"advance", "reject", "snapshot", "restore", "save", "destroy"}
FIELD_ORDER = [
    "phase",
    "status",
    "requested",
    "actual",
    "overshoot",
    "sampled",
    "video_valid",
    "audio_valid",
    "video_extent",
    "audio_samples",
    "units",
    "core_ticks",
    "core_ticks_valid",
    "stop",
    "video_xrgb",
    "video_rgb24",
    "audio",
]
NUMERIC_FIELDS = [name for name in FIELD_ORDER if name not in
                  {"phase", "video_xrgb", "video_rgb24", "audio"}]
DIGEST_FIELDS = ("video_xrgb", "video_rgb24", "audio")
DIGEST_PATTERN = re.compile(r"^(?:[0-9a-f]{16}|-)$")
SRAM_PATTERN = re.compile(r"^[0-9a-f]{12}$")
SHARED_ADVANCE_FIELDS = [
    "status",
    "requested",
    "actual",
    "overshoot",
    "sampled",
    "video_valid",
    "audio_valid",
    "video_extent",
    "audio_samples",
    "units",
    "core_ticks",
    "core_ticks_valid",
    "stop",
    "audio",
]

# The provider lifecycle records are ignored for native equality but their
# order and field validity are enforced.
PROVIDER_PHASE_SEQUENCE = (
    ["reject"]
    + ["advance"] * ADVANCE_COUNT
    + ["snapshot", "restore", "reject", "save", "save", "restore", "save",
       "destroy", "destroy"]
)


class TraceError(Exception):
    """A trace or comparison is invalid."""


def _parse_record(line: str) -> dict[str, object]:
    parts = line.split()
    if len(parts) < 2 or parts[0] != "REC":
        raise TraceError(f"malformed record: {line!r}")
    try:
        index = int(parts[1], 10)
    except ValueError as error:
        raise TraceError(f"non-numeric record index: {line!r}") from error
    if index < 0:
        raise TraceError(f"negative record index: {line!r}")
    fields: dict[str, object] = {"index": index}
    observed_order = []
    for token in parts[2:]:
        if "=" not in token:
            raise TraceError(f"malformed field: {token!r}")
        key, value = token.split("=", 1)
        if key in fields:
            raise TraceError(f"duplicate field {key!r}")
        if key not in FIELD_ORDER:
            raise TraceError(f"unknown field {key!r}")
        observed_order.append(key)
        if key == "phase":
            if value not in PHASES:
                raise TraceError(f"unknown phase {value!r}")
            fields[key] = value
        elif key in DIGEST_FIELDS:
            if not DIGEST_PATTERN.match(value):
                raise TraceError(f"invalid digest {key}={value!r}")
            fields[key] = None if value == "-" else int(value, 16)
        else:
            try:
                number = int(value, 10)
            except ValueError as error:
                raise TraceError(f"non-numeric {key}={value!r}") from error
            if number < 0:
                raise TraceError(f"negative {key}={value!r}")
            fields[key] = number
    if observed_order != FIELD_ORDER:
        raise TraceError("record field set or order differs from the schema")
    return fields


def parse_trace(path: str | Path) -> dict[str, object]:
    """Parse one trace strictly and reject any structural deviation."""
    text = Path(path).read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines or lines[0] != "LFTRACE 1":
        raise TraceError("missing LFTRACE 1 header")
    configuration = None
    records: list[dict[str, object]] = []
    sram = None
    for line in lines[1:]:
        if line.startswith("CONFIG "):
            if configuration is not None:
                raise TraceError("duplicate CONFIG record")
            if records or sram is not None:
                raise TraceError("CONFIG must precede every record")
            configuration = line[len("CONFIG "):]
            if configuration not in (XRGB_CONFIGURATION, RGB24_CONFIGURATION):
                raise TraceError(f"unknown configuration {configuration!r}")
            continue
        if line.startswith("REC "):
            if configuration is None:
                raise TraceError("record before CONFIG")
            if sram is not None:
                raise TraceError("record after SRAM")
            records.append(_parse_record(line))
            continue
        if line.startswith("SRAM "):
            if sram is not None:
                raise TraceError("duplicate SRAM record")
            value = line[len("SRAM "):]
            if not SRAM_PATTERN.match(value):
                raise TraceError(f"invalid SRAM record {value!r}")
            sram = value
            continue
        raise TraceError(f"unknown line {line!r}")
    if configuration is None:
        raise TraceError("missing CONFIG record")
    if sram is None:
        raise TraceError("missing SRAM record")
    if not records:
        raise TraceError("trace has no records")
    for expected, record in enumerate(records):
        if record["index"] != expected:
            raise TraceError(
                f"record indices are not contiguous from zero: expected "
                f"{expected}, observed {record['index']}")
    return {"configuration": configuration, "records": records, "sram": sram}


def _require_zero(record: dict[str, object], phase: str,
                  stop_expected: int) -> None:
    for name in NUMERIC_FIELDS:
        if name == "status":
            continue
        if name == "stop":
            if record["stop"] != stop_expected:
                raise TraceError(
                    f"{phase} record stop is not {stop_expected}")
            continue
        if record[name] != 0:
            raise TraceError(f"{phase} record has nonzero {name}")
    for name in DIGEST_FIELDS:
        if record[name] is not None:
            raise TraceError(f"{phase} record carries a {name} digest")


def _require_reject(record: dict[str, object]) -> None:
    if record["requested"] not in (0, 1):
        raise TraceError("reject requested units are not the observed work")
    for name in NUMERIC_FIELDS:
        if name in ("status", "requested"):
            continue
        if name == "stop":
            if record["stop"] != 2:
                raise TraceError("reject stop is not LF_STOP_REJECTED")
            continue
        if record[name] != 0:
            raise TraceError(f"reject record has nonzero {name}")
    for name in DIGEST_FIELDS:
        if record[name] is not None:
            raise TraceError(f"reject record carries a {name} digest")


def validate_provider_structure(trace: dict[str, object]) -> None:
    configuration = trace["configuration"]
    records = trace["records"]
    phases = [record["phase"] for record in records]
    if phases != PROVIDER_PHASE_SEQUENCE:
        raise TraceError(
            f"provider phase sequence differs: {phases!r}")
    advance_index = 0
    for record in records:
        phase = record["phase"]
        if phase == "advance":
            advance_index += 1
            if record["status"] != 0:
                raise TraceError("advance record status is not LF_OK")
            if record["requested"] != 1 or record["actual"] != 1:
                raise TraceError("advance work units are not 1/1")
            if record["overshoot"] != 0:
                raise TraceError("advance overshoot is nonzero")
            if record["video_valid"] != 1 or record["audio_valid"] != 1:
                raise TraceError("advance did not report valid video and audio")
            if record["audio_samples"] <= 0 or record["audio_samples"] % 2:
                raise TraceError("advance audio sample count is not positive/even")
            if record["units"] != advance_index:
                raise TraceError("advance cumulative units are not contiguous")
            if record["core_ticks_valid"] != 1:
                raise TraceError("advance core ticks are not valid")
            if record["stop"] != 1:
                raise TraceError("advance stop is not the budget reason")
            if record["audio"] is None:
                raise TraceError("advance record is missing the audio digest")
            if configuration == XRGB_CONFIGURATION:
                if record["video_xrgb"] is None:
                    raise TraceError("XRGB advance is missing video_xrgb")
                if record["video_rgb24"] is not None:
                    raise TraceError("XRGB advance carries video_rgb24")
            else:
                if record["video_rgb24"] is None:
                    raise TraceError("RGB24 advance is missing video_rgb24")
                if record["video_xrgb"] is not None:
                    raise TraceError("RGB24 advance carries video_xrgb")
        elif phase == "reject":
            if record["status"] not in (1, 4):
                raise TraceError("reject status is not a caller rejection")
            _require_reject(record)
        elif phase in ("snapshot", "restore", "save"):
            if record["status"] != 0:
                raise TraceError(f"{phase} status is not LF_OK")
            _require_zero(record, phase, 0)
        elif phase == "destroy":
            if record["status"] not in (0, 1):
                raise TraceError("destroy status is not OK or refusal")
            _require_zero(record, "destroy", 0)
    if advance_index != ADVANCE_COUNT:
        raise TraceError(
            f"expected {ADVANCE_COUNT} advance records, observed "
            f"{advance_index}")


def _advances(trace: dict[str, object]) -> list[dict[str, object]]:
    return [record for record in trace["records"]
            if record["phase"] == "advance"]


def validate_native_structure(trace: dict[str, object]) -> None:
    if trace["configuration"] != XRGB_CONFIGURATION:
        raise TraceError("native trace configuration is not the XRGB profile")
    records = trace["records"]
    if len(records) != ADVANCE_COUNT:
        raise TraceError(
            f"native trace must carry exactly {ADVANCE_COUNT} records")
    for record in records:
        if record["phase"] != "advance":
            raise TraceError("native trace carries a non-advance record")
        if record["status"] != 0:
            raise TraceError("native advance status is not canonical LF_OK")
        if record["requested"] != 1 or record["actual"] != 1:
            raise TraceError("native work units are not canonical 1/1")
        if record["overshoot"] != 0:
            raise TraceError("native overshoot is not zero")
        if record["video_xrgb"] is None or record["video_rgb24"] is None:
            raise TraceError("native advance is missing a video digest")
        if record["audio"] is None:
            raise TraceError("native advance is missing the audio digest")
        if record["audio_samples"] % 2:
            raise TraceError("native audio sample count is not even")
        if record["audio_samples"] <= 0:
            raise TraceError("native audio sample count is not positive")
        if record["stop"] != 1:
            raise TraceError("native advance stop is not the budget reason")


def compare(provider_xrgb: dict[str, object],
            provider_rgb24: dict[str, object],
            native: dict[str, object]) -> dict[str, object]:
    """Compare both provider traces with the native reference exactly."""
    if provider_xrgb["configuration"] != XRGB_CONFIGURATION:
        raise TraceError("XRGB provider trace has the wrong configuration")
    if provider_rgb24["configuration"] != RGB24_CONFIGURATION:
        raise TraceError("RGB24 provider trace has the wrong configuration")
    validate_provider_structure(provider_xrgb)
    validate_provider_structure(provider_rgb24)
    validate_native_structure(native)

    xrgb_advances = _advances(provider_xrgb)
    rgb24_advances = _advances(provider_rgb24)
    native_advances = _advances(native)
    if not (len(xrgb_advances) == len(rgb24_advances) ==
            len(native_advances) == ADVANCE_COUNT):
        raise TraceError("advance record counts differ")

    for index in range(ADVANCE_COUNT):
        xrgb = xrgb_advances[index]
        rgb24 = rgb24_advances[index]
        reference = native_advances[index]
        for name in SHARED_ADVANCE_FIELDS:
            if xrgb[name] != reference[name]:
                raise TraceError(
                    f"XRGB record {index} field {name}: provider "
                    f"{xrgb[name]!r} != native {reference[name]!r}")
        if xrgb["video_xrgb"] != reference["video_xrgb"]:
            raise TraceError(f"XRGB record {index} video digest differs")
        for name in SHARED_ADVANCE_FIELDS:
            if name == "video_extent":
                continue
            if rgb24[name] != reference[name]:
                raise TraceError(
                    f"RGB24 record {index} field {name}: provider "
                    f"{rgb24[name]!r} != native {reference[name]!r}")
        # The native visible XRGB extent maps to the RGB24 visible extent by
        # three bytes per four. This is an independent derivation, not a
        # provider value.
        if reference["video_extent"] % 4 != 0:
            raise TraceError("native video extent is not a whole pixel count")
        expected_rgb24_extent = reference["video_extent"] // 4 * 3
        if rgb24["video_extent"] != expected_rgb24_extent:
            raise TraceError(
                f"RGB24 record {index} video extent: provider "
                f"{rgb24['video_extent']!r} != derived {expected_rgb24_extent}")
        if rgb24["video_rgb24"] != reference["video_rgb24"]:
            raise TraceError(f"RGB24 record {index} video digest differs")

    if provider_xrgb["sram"] != native["sram"]:
        raise TraceError("XRGB provider SRAM differs from the native reference")
    if provider_rgb24["sram"] != native["sram"]:
        raise TraceError("RGB24 provider SRAM differs from the native reference")

    return {
        "schema_version": 1,
        "outcome": "pass",
        "compared_records": ADVANCE_COUNT,
        "configurations": [XRGB_CONFIGURATION, RGB24_CONFIGURATION],
        "compared_fields": SHARED_ADVANCE_FIELDS,
        "independent_oracles": [
            "video_xrgb digest over visible XRGB row bytes",
            "video_rgb24 digest over an independent RGB24 conversion",
            "audio digest over the delivered sample prefix",
            "core_ticks versus native cumulative elapsed cycles",
            "audio_samples versus delivered-frame-derived sample count",
            "SRAM record equality",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", required=True,
                        help="provider XRGB trace path")
    parser.add_argument("--provider-rgb24", required=True,
                        help="provider RGB24 trace path")
    parser.add_argument("--native", required=True, help="native trace path")
    parser.add_argument("--json", help="write the canonical result here")
    args = parser.parse_args(argv)
    try:
        result = compare(
            parse_trace(args.provider),
            parse_trace(args.provider_rgb24),
            parse_trace(args.native),
        )
    except (OSError, TraceError) as error:
        failure = {"outcome": "fail", "error": str(error)}
        print("COMPARE_RESULT "
              + json.dumps(failure, sort_keys=True, separators=(",", ":")))
        return 1
    payload = json.dumps(result, sort_keys=True, separators=(",", ":"))
    print(f"COMPARE_RESULT {payload}")
    if args.json:
        path = Path(args.json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
