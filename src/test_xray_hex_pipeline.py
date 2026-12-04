#!/usr/bin/env python3
"""
Unit Test Suite for GE-RT Hexadecimal Digital Radiography (DR) X-Ray Pipeline.
Validates 16-state (0.0V-1.0V) quantization, PCIe 4-bit nibble DMA packing,
AEC generator modulation, HAL safety interlocks, and CAD/KiCad/FDA compilation.
Copyright (c) 2026 Revolutionary Technology Company. All rights reserved.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np
from jsonschema import validate

# Ensure src/ is importable regardless of test runner working directory
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ge_xray_nvidia_pcie_bridge import (  # noqa: E402
    HEX_STEP_V,
    fpd_volts_to_hex_nibbles,
    unpack_fpd_to_gpu_radiograph,
)
from ge_xray_hex_aec import (  # noqa: E402
    compute_generator_hex_bus,
    quantize_to_hex_volts,
)
from rt_xray_hardware_hal import GERTXRayHardwareHAL  # noqa: E402
from compile_xray_build import (  # noqa: E402
    compute_xray_physics,
    write_kicad_netlist,
    write_scad_overrides,
)


class TestGERTHexXRayPipeline(unittest.TestCase):
    """End-to-end verification tests for GE-RT Hexadecimal X-Ray hardware & software."""

    def test_hex_quantization_16_states(self):
        """Verify 0.0V-1.0V analog voltages quantize cleanly to 0.0625V steps (0x0..0xF)."""
        raw_volts = np.array([-0.2, 0.0, 0.0625, 0.50, 0.9375, 1.2], dtype=np.float32)
        quantized = np.asarray(quantize_to_hex_volts(raw_volts))
        expected = np.array([0.0, 0.0, 0.0625, 0.50, 0.9375, 0.9375], dtype=np.float32)
        np.testing.assert_allclose(quantized, expected, rtol=1e-5, atol=1e-5)

    def test_pcie_nibble_pack_and_unpack_roundtrip(self):
        """Verify 2x PCIe bandwidth 4-bit nibble packing and 2D FPD frame reconstruction."""
        rows, cols = 64, 64
        rng = np.random.default_rng(42)
        # Generate exact discrete hex voltages across a 64x64 test detector patch
        states = rng.integers(0, 16, size=(rows, cols), dtype=np.uint8)
        fpd_volts = states.astype(np.float32) * HEX_STEP_V

        packed = fpd_volts_to_hex_nibbles(fpd_volts.ravel())
        self.assertEqual(packed.dtype, np.uint8)
        self.assertEqual(packed.size, (rows * cols) // 2)

        reconstructed = unpack_fpd_to_gpu_radiograph(packed, rows=rows, cols=cols)
        # Convert to NumPy in case CuPy GPU array is returned on CUDA-enabled hosts
        if hasattr(reconstructed, "get"):
            reconstructed = reconstructed.get()

        self.assertEqual(reconstructed.shape, (rows, cols))
        np.testing.assert_allclose(reconstructed, fpd_volts, rtol=1e-5, atol=1e-5)

    def test_aec_generator_bus_and_cutoff_trigger(self):
        """Verify kVp/mA hex control mapping and 3-field AEC ion chamber HV cutoff."""
        # Low ion chamber dose -> exposure continues (cutoff False)
        res_active = compute_generator_hex_bus(
            target_kvp=95.0,
            target_ma=400.0,
            aec_ion_chamber_volts=[0.25, 0.3125, 0.1875],
        )
        self.assertFalse(res_active["hv_cutoff_trigger"])
        self.assertGreaterEqual(res_active["kvp_control_hex_v"], 0.0)
        self.assertLessEqual(res_active["kvp_control_hex_v"], 0.9375)

        # Saturated ion chamber dose (>= 0.75V / State 0xC) -> HV cutoff triggered
        res_cutoff = compute_generator_hex_bus(
            target_kvp=120.0,
            target_ma=600.0,
            aec_ion_chamber_volts=[0.8125, 0.875, 0.75],
        )
        self.assertTrue(res_cutoff["hv_cutoff_trigger"])

    def test_hal_fda_filtration_safety_interlock(self):
        """Verify HAL enforces FDA 21 CFR 1020.30 minimum 2.5 mm Al filtration interlock."""
        hal = GERTXRayHardwareHAL(num_readout_banks=16)

        # Valid 2.7 mm Al filtration should pass audit
        audit = hal.apply_hex_aec_frame(kvp_hex_v=0.5, ma_hex_v=0.5, filtration_mm_al=2.7)
        self.assertEqual(audit["interlock_status"], "CLOSED_READY")
        self.assertEqual(audit["fpd_yield_pct"], 100.0)
        self.assertEqual(audit["copper_oz"], 4)

        # Insufficient filtration (< 2.5 mm Al) must trip safety interlock
        with self.assertRaises(RuntimeError):
            hal.apply_hex_aec_frame(kvp_hex_v=0.5, ma_hex_v=0.5, filtration_mm_al=1.8)
        self.assertFalse(hal.interlock_closed)

    def test_schema_validation_and_artifact_compiler(self):
        """Verify xray_config.json schema validation, physics engine, and CAD/KiCad output."""
        cfg_path = SRC_DIR / "xray_config.json"
        schema_path = SRC_DIR / "xray_config.schema.json"

        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        validate(instance=cfg, schema=schema)

        phys = compute_xray_physics(cfg)
        self.assertTrue(phys["iec_60601_2_54_hvl_compliant"])
        self.assertTrue(phys["fda_21_cfr_1020_30_filtration_compliant"])
        self.assertEqual(phys["pcb_copper_oz"], 4)
        self.assertAlmostEqual(phys["hex_step_volts"], 0.0625)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            scad_file = tmp / "xray_overrides.scad"
            net_file = tmp / "ge_rt_hex_xray.net"

            write_scad_overrides(cfg, phys, scad_file)
            write_kicad_netlist(cfg, phys, net_file)

            scad_text = scad_file.read_text(encoding="utf-8")
            net_text = net_file.read_text(encoding="utf-8")

            self.assertIn("detector_width_mm", scad_text)
            self.assertIn("GND_HV_SHIELD_GUARD", net_text)
            self.assertIn("PCIE_GEN5_X16_NVIDIA_DMA", net_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
