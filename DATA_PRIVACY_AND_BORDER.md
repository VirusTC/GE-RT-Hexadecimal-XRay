# Data Privacy, Clinical Governance & Cross-Border Data Residency Policy

**Project:** GE-RT-Hexadecimal-XRay  
**Maintainer:** Revolutionary Technology Company (`VirusTC`)  
**OEM Manufacturing Partner:** General Electric HealthCare  

---

## 1. Scope & Clinical Data Architecture

This repository defines hardware, firmware, and GPU-accelerated reconstruction pipelines for **16-state (0.0V–1.0V) hexadecimal Digital Radiography (DR)** systems. Because the architecture processes raw flat-panel detector (FPD) exposures and reconstructs diagnostic radiographs directly on embedded **NVIDIA RTX** GPUs prior to hospital PACS ingestion, all deployments must adhere to strict clinical data residency and patient privacy controls.

### Zero-Egress Edge Reconstruction
- **On-Gantry / In-Suite Processing:** All 4-bit hexadecimal nibble unpacking (`ge_xray_nvidia_pcie_bridge.py`), flat-field gain calibration, and Tensor Core ultra-low-dose denoising occur strictly within local NVIDIA VRAM inside the acquisition suite.
- **No External Telemetry of PHI:** Raw detector frames, DICOM pixel data, and patient metadata must never be transmitted outside the clinical facility's isolated imaging VLAN.

---

## 2. Regulatory Privacy Compliance

Deployments of the GE-RT Hexadecimal X-Ray platform must be configured to satisfy regional health data protection mandates:

| Jurisdiction | Applicable Framework | Technical Enforcement in GE-RT Architecture |
| :--- | :--- | :--- |
| **United States** | **HIPAA** (45 CFR Parts 160 & 164) & **HITECH** | Encrypted DICOM TLS storage/print routing (`SOP Class UID 1.2.840.10008.5.1.1.18`), volatile VRAM scrubbing post-CPI, and role-based audit logging. |
| **European Union / EEA** | **GDPR** (Regulation (EU) 2016/679, Art. 9 & 44) | Strict data minimization; automated DICOM tag de-identification prior to any cross-border service diagnostics. |
| **Canada** | **PIPEDA** & Provincial Health Acts (e.g., PHIPA) | Domestic PACS residency enforcement; zero unencrypted cloud synchronization. |
| **United Kingdom** | **UK GDPR** & Data Protection Act 2018 | Localized clinical storage and UK-approved Standard Contractual Clauses (SCCs) for remote maintenance. |

---

## 3. Cross-Border Data & Manufacturing Transfer Rules

1. **Clinical Imaging Data (PHI / ePHI):**
   - Patient radiographs and exposure logs are strictly prohibited from crossing national borders unless explicitly authorized by the covered healthcare entity, anonymized in accordance with **HIPAA Safe Harbor (45 CFR § 164.514(b)(2))**, and transmitted over FIPS 140-3 validated encrypted tunnels.
2. **OEM Manufacturing & Calibration Artifacts:**
   - Non-clinical engineering files (`xray_config.json`, `ge_rt_hex_xray.net`, `xray_overrides.scad`, and `fda_510k_technical_exhibit.json`) contain **no patient data** and may be shared across authorized General Electric HealthCare engineering and manufacturing facilities subject to `EXPORT_CONTROL.md`.
3. **Volatile Memory & Decommissioning:**
   - Upon completion of each radiographic acquisition sequence, host pinned-memory ring buffers and GPU VRAM tensors are zero-overwritten before releasing memory allocations.

---

## 4. Disclaimer

This document provides architectural governance guidelines for clinical IT, biomedical engineering, and OEM manufacturing teams. Healthcare institutions remain responsible for executing Business Associate Agreements (BAAs) and conducting local Data Protection Impact Assessments (DPIAs) prior to clinical operation.

Copyright (c) 2026 Revolutionary Technology Company. All rights reserved.
