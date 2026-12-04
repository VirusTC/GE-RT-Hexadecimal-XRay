// Parametric GE-RT Hexadecimal Digital Radiography (DR) Assembly
// Includes CsI/a-Si Flat Panel Detector, Lead Collimator, HV Guard Shield, & NVIDIA GPU Sled
// Copyright (c) 2026 Revolutionary Technology Company. All rights reserved.

include <xray_overrides.scad>

$fn = 48;

chassis_margin_mm = 28.0;
fpd_panel_w = detector_width_mm + 2 * chassis_margin_mm;
fpd_panel_h = detector_height_mm + 2 * chassis_margin_mm;
pcb_thick = 3.2;
heatsink_depth = 42.0;

module csi_scintillator_panel() {
    // Active CsI:Tl scintillator + amorphous silicon (a-Si) photodiode matrix
    color([0.12, 0.45, 0.55])
    translate([0, 0, pcb_thick / 2 + 1.2])
        cube([detector_width_mm, detector_height_mm, 1.6], center = true);

    // Carbon-fiber protective entrance window
    %color([0.20, 0.22, 0.25, 0.45])
    translate([0, 0, pcb_thick / 2 + 3.5])
        cube([fpd_panel_w, fpd_panel_h, 2.0], center = true);
}

module hv_emi_guard_shroud() {
    // Grounded aluminum & mu-metal perimeter shroud isolating 0.0V-1.0V hex comparators
    shroud_h = 14.0;
    wall = 3.5;
    color([0.25, 0.28, 0.32])
    translate([0, 0, pcb_thick / 2 + shroud_h / 2])
    difference() {
        cube([fpd_panel_w, fpd_panel_h, shroud_h], center = true);
        cube([fpd_panel_w - 2 * wall, fpd_panel_h - 2 * wall, shroud_h + 2], center = true);
    }
}

module vapor_chamber_heatsink(w, h) {
    // RT 3D Vapor Chamber baseplate + extruded cooling fins
    color([0.18, 0.20, 0.24])
    translate([0, 0, -pcb_thick / 2 - 4])
        cube([w, h, 8], center = true);

    fin_count = floor(w / 12);
    fin_pitch = (w - 12) / max(1, fin_count - 1);
    color([0.35, 0.38, 0.42])
    for (i = [0 : fin_count - 1]) {
        x_pos = -(w - 12) / 2 + i * fin_pitch;
        translate([x_pos, 0, -pcb_thick / 2 - 8 - (heatsink_depth - 8) / 2])
            cube([2.2, h - 10, heatsink_depth - 8], center = true);
    }
}

module embedded_nvidia_gpu_sled() {
    // PCIe Gen 5 x16 NVIDIA RTX Pro 6000 Blackwell acquisition & Tensor Core sled
    sled_w = 270.0;
    sled_h = 115.0;
    sled_d = 42.0;

    translate([0, 0, -pcb_thick / 2 - heatsink_depth - 32]) {
        color([0.10, 0.12, 0.14])
            cube([sled_w, sled_h, sled_d], center = true);
        // NVIDIA green accent thermal shroud
        color([0.46, 0.72, 0.00])
        translate([0, -sled_h / 2 - 1, 0])
            cube([sled_w - 12, 2.0, sled_d - 8], center = true);
    }
}

module lead_beam_collimator() {
    // Motorized multi-leaf lead collimator mounted at SID distance above FPD
    coll_w = 180.0;
    coll_h = 180.0;
    coll_d = 95.0;

    translate([0, 0, sid_mm * 0.35]) {
        color([0.22, 0.24, 0.28])
        difference() {
            cube([coll_w, coll_h, coll_d], center = true);
            cube([90.0, 90.0, coll_d + 4], center = true);
        }
        // Internal lead shielding liner (FDA 21 CFR 1020.30 leakage barrier)
        color([0.45, 0.48, 0.52])
        difference() {
            cube([coll_w - 8, coll_h - 8, coll_d - 8], center = true);
            cube([84.0, 84.0, coll_d + 4], center = true);
        }
    }
}

module ge_rt_xray_assembly() {
    // 8-layer 4oz heavy-copper RT-Hex readout PCB
    color([0.08, 0.35, 0.20])
        cube([fpd_panel_w, fpd_panel_h, pcb_thick], center = true);

    csi_scintillator_panel();
    hv_emi_guard_shroud();
    vapor_chamber_heatsink(fpd_panel_w, fpd_panel_h);
    embedded_nvidia_gpu_sled();
    lead_beam_collimator();
}

ge_rt_xray_assembly();
