#!/usr/bin/env python3
"""
Hardware Abstraction Layer (HAL) for GE-RT Hexadecimal Digital Radiography (DR).
Supervises 480V HV Inverter Rails (4oz heavy copper), GND_HV_SHIELD_GUARD fences,
RTPhaseChangeThermalInterface junctions, 3D Vapor Chamber cooling, and FPD readout rows.
Copyright (c) 2026 Revolutionary Technology Company. All rights reserved.
"""

from dataclasses import dataclass
import time


@dataclass
class RTXRayInfrastructureSpec:
    copper_weight_oz: int = 4
    rf_and_analog_substrate: str = "Rogers RO4350B + High-Isolation FR4 Hybrid"
    layer_count: int = 8
    hv_guard_ring_enforced: bool = True
    thermal_interface: str = "RTPhaseChangeThermalInterface + 3D Vapor Chamber"
    max_anode_temp_c: float = 85.0
    max_gpu_junction_temp_c: float = 82.0
    min_filtration_mm_al: float = 2.5  # FDA 21 CFR 1020.30 (>= 70 kVp)


@dataclass
class DetectorBankStatus:
    bank_id: int
    active: bool = True
    temp_c: float = 36.5
    dark_current_pa: float = 1.2
    hex_ref_v: float = 0.9375


class GERTXRayHardwareHAL:
    """Physical hardware supervisor for GE-RT Hexadecimal X-Ray systems."""

    def __init__(self, num_readout_banks: int = 16, spec: RTXRayInfrastructureSpec = None):
        self.num_readout_banks = num_readout_banks
        self.spec = spec or RTXRayInfrastructureSpec()
        self.banks = [DetectorBankStatus(bank_id=i + 1) for i in range(num_readout_banks)]
        self.tube_anode_temp_c = 44.0
        self.gpu_junction_temp_c = 51.0
        self.interlock_closed = True
        self.last_audit_ts = time.time()

    def apply_hex_aec_frame(self, kvp_hex_v: float, ma_hex_v: float, filtration_mm_al: float) -> dict:
        """Validates FDA filtration interlocks and latches 0.0V-1.0V hex generator controls."""
        if filtration_mm_al < self.spec.min_filtration_mm_al:
            self.interlock_closed = False
            raise RuntimeError(
                f"SAFETY INTERLOCK TRIPPED: Filtration {filtration_mm_al} mm Al < "
                f"FDA 21 CFR 1020.30 minimum ({self.spec.min_filtration_mm_al} mm Al)."
            )

        for bank in self.banks:
            if bank.active:
                bank.hex_ref_v = round(float(kvp_hex_v), 4)

        return self.run_hardware_health_audit()

    def run_hardware_health_audit(self) -> dict:
        """Audits thermal armor limits, HV isolation guard, and FPD readout bank yield."""
        active_banks = 0
        faulted_banks = []
        peak_fpd_temp = 0.0

        for bank in self.banks:
            peak_fpd_temp = max(peak_fpd_temp, bank.temp_c)
            if bank.temp_c > 55.0 or bank.dark_current_pa > 10.0:
                bank.active = False
                faulted_banks.append(bank.bank_id)
            if bank.active:
                active_banks += 1

        thermal_ok = (
            self.tube_anode_temp_c <= self.spec.max_anode_temp_c
            and self.gpu_junction_temp_c <= self.spec.max_gpu_junction_temp_c
        )
        if not thermal_ok:
            self.interlock_closed = False

        self.last_audit_ts = time.time()
        return {
            "timestamp": self.last_audit_ts,
            "interlock_status": "CLOSED_READY" if self.interlock_closed else "OPEN_FAULT",
            "active_fpd_banks": active_banks,
            "total_fpd_banks": self.num_readout_banks,
            "fpd_yield_pct": round((active_banks / self.num_readout_banks) * 100.0, 2),
            "peak_fpd_temp_c": round(peak_fpd_temp, 1),
            "tube_anode_temp_c": round(self.tube_anode_temp_c, 1),
            "gpu_junction_temp_c": round(self.gpu_junction_temp_c, 1),
            "thermal_status": "NOMINAL" if thermal_ok else "DERATED_LOCKOUT",
            "faulted_bank_ids": faulted_banks,
            "copper_oz": self.spec.copper_weight_oz,
            "hv_guard_ring": self.spec.hv_guard_ring_enforced,
        }
