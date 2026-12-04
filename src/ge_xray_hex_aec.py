#!/usr/bin/env python3
"""
16-State (0.0V-1.0V, 0.0625V step) Hexadecimal X-Ray Generator & AEC Controller
for GE High-Frequency X-Ray Monoblock & Flat Panel Detector Synchronization.
Copyright (c) 2026 Revolutionary Technology Company. All rights reserved.
"""

import math
try:
    import cupy as xp
except ImportError:
    import numpy as xp

HEX_STATES = 16
HEX_STEP_V = 1.0 / HEX_STATES  # 0.0625 V per state


def quantize_to_hex_volts(normalized_val):
    """Maps a [0.0, 1.0] control target to discrete 0.0000V - 0.9375V hex states."""
    clipped = xp.clip(normalized_val, 0.0, 0.9375)
    state_idx = xp.round(clipped / HEX_STEP_V)
    return state_idx * HEX_STEP_V


def compute_generator_hex_bus(
    target_kvp: float,
    target_ma: float,
    aec_ion_chamber_volts: list[float],
    kvp_range: tuple[float, float] = (40.0, 150.0),
    ma_range: tuple[float, float] = (10.0, 800.0),
) -> dict:
    """
    Computes discrete 16-state analog control voltages for the GE HV Generator
    and evaluates real-time Automatic Exposure Control (AEC) cutoff thresholds.
    """
    norm_kvp = (target_kvp - kvp_range[0]) / (kvp_range[1] - kvp_range[0])
    norm_ma = (target_ma - ma_range[0]) / (ma_range[1] - ma_range[0])

    kvp_hex_v = float(quantize_to_hex_volts(norm_kvp))
    ma_hex_v = float(quantize_to_hex_volts(norm_ma))

    # Quantize 3-field AEC ion chamber feedback (Left, Center, Right)
    aec_arr = xp.asarray(aec_ion_chamber_volts, dtype=xp.float32)
    aec_hex_v = quantize_to_hex_volts(aec_arr)
    cutoff_triggered = bool(xp.mean(aec_hex_v) >= 0.75)  # State 0xC (12/16) dose threshold

    return {
        "kvp_control_hex_v": round(kvp_hex_v, 4),
        "ma_control_hex_v": round(ma_hex_v, 4),
        "aec_fields_hex_v": [round(float(v), 4) for v in aec_hex_v.tolist()],
        "hv_cutoff_trigger": cutoff_triggered,
    }
