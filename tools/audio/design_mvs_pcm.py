"""Independent design calculations for the owned MVS PCM converter."""

from __future__ import annotations

import re
from pathlib import Path

PHASES = 12
TAPS = 80
SOURCE_RATE_HZ = 500_000
OUTPUT_RATE_HZ = 48_000
Q30_SCALE = 1 << 30


def derive_q30_bank(taps: int = TAPS, phases: int = PHASES) -> tuple[tuple[int, ...], ...]:
    """RED-phase placeholder; the committed C bank remains the comparison oracle."""
    return tuple(tuple(0 for _ in range(taps)) for _ in range(phases))


def read_runtime_q30_bank(source: Path | None = None) -> tuple[tuple[int, ...], ...]:
    """Read the compact owned table and expand its reversed complementary phases."""
    if source is None:
        source = Path(__file__).resolve().parents[2] / "src/mvs/mvs_bus.c"
    text = source.read_text(encoding="utf-8")
    match = re.search(
        r"gn_mvs_pcm_q30_coefficients\[7\]\[80\]\s*=\s*\{(.*?)\n\};",
        text,
        re.DOTALL,
    )
    if match is None:
        raise ValueError("owned Q1.30 table was not found")
    values = [int(value) for value in re.findall(r"-?\d+", match.group(1))]
    if len(values) != 7 * TAPS:
        raise ValueError(f"expected {7 * TAPS} stored coefficients, found {len(values)}")
    stored = tuple(
        tuple(values[row * TAPS : (row + 1) * TAPS]) for row in range(7)
    )
    return tuple(
        stored[phase]
        if phase < 7
        else tuple(reversed(stored[PHASES - phase]))
        for phase in range(PHASES)
    )


def evaluate_candidate(taps: int) -> dict[str, float | int]:
    """RED-phase placeholder for independently measured analytic response."""
    return {
        "taps": taps,
        "passband_deviation_db": 0.0,
        "stopband_rejection_db": 0.0,
        "macs_per_stereo_frame": 2 * taps,
        "max_phase_l1": 0.0,
        "quantization_error_s16": 0.0,
    }


def output_frame_count(source_frames: int) -> int:
    """RED-phase placeholder for the exact rational stream count."""
    return 0


def mix_channels(fm_left: int, fm_right: int, ssg_mono: int) -> tuple[int, int]:
    """RED-phase placeholder for the frozen ties-away mixer."""
    return 0, 0
