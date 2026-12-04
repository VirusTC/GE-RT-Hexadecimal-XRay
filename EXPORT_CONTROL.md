# Export Control & Dual-Use Technology Compliance Notice

**Project:** GE-RT-Hexadecimal-XRay  
**Maintainer:** Revolutionary Technology Company (`VirusTC`)  
**OEM Manufacturing Partner:** General Electric HealthCare  

---

## 1. Regulatory Jurisdiction

The hardware schematics, KiCad PCB netlists, OpenSCAD mechanical assemblies, and hexadecimal analog quantization algorithms in this repository are subject to United States and international export control laws and regulations, including:

- **U.S. Export Administration Regulations (EAR)** — 15 CFR Parts 730–774, administered by the Bureau of Industry and Security (BIS), U.S. Department of Commerce.
- **Office of Foreign Assets Control (OFAC)** — 31 CFR Parts 500–599, U.S. Department of the Treasury sanctions programs.
- **Wassenaar Arrangement** — Dual-Use Goods and Technologies lists as implemented by participating manufacturing states.

---

## 2. Classification Guidance (EAR / ECCN Overview)

While medical diagnostic X-ray equipment designed specifically for clinical radiography is generally controlled under civilian medical classifications, specific subcomponents integrated into the **GE-RT Hexadecimal X-Ray** architecture require export screening prior to international transfer or manufacturing:

| Subsystem / Component | Technical Description | Export Screening Considerations |
| :--- | :--- | :--- |
| **Diagnostic X-Ray System** | Medical DR X-ray generator, CsI/a-Si flat-panel detector, and lead collimator (IEC 60601-2-54). | Generally classified under **EAR99** when exclusively designed for medical diagnosis (verify high-voltage pulse parameters against **ECCN 3A201 / 3A001**). |
| **Embedded NVIDIA GPU Compute** | High-performance GPU acceleration (e.g., NVIDIA RTX Pro 6000 Blackwell) for Tensor Core reconstruction. | Subject to **ECCN 3A090 / 4A090** (Advanced Computing ICs/Systems) depending on total processing performance (TPP) and interconnect bandwidth; restricted to Country Groups D:1, D:4, and D:5. |
| **16-State Hexadecimal Logic & PCIe Bridge** | `0.0V–1.0V` (0.0625V step) analog quantization and PCIe Gen 5 x16 DMA telemetry firmware. | Review against **ECCN 3A001.a** (high-speed analog-to-digital conversion architectures) and **ECCN 5D002** if bundled with cryptographic DICOM transport modules. |
| **Source Code & CAD Compilers** | `compile_xray_build.py`, KiCad netlists, and OpenSCAD models. | Publicly available open-source technology under **15 CFR § 734.7**, except where underlying hardware triggers national security or regional stability controls. |

---

## 3. Prohibited Destinations, End-Users & End-Uses

1. **Sanctioned & Embargoed Jurisdictions:**
   - Export, re-export, or transfer of hardware, compiled netlists, or GPU-integrated systems to **Cuba, Iran, North Korea, Syria, Russia, Belarus**, or the **Crimea, Donetsk, and Luhansk regions** is strictly prohibited without prior U.S. Government authorization.
2. **Restricted Party Screening:**
   - OEM manufacturing partners and distributors must screen all counterparties against the **U.S. Consolidated Screening List (CSL)**, including the BIS Entity List, Denied Persons List, and OFAC SDN List.
3. **Prohibited End-Uses (15 CFR Part 744):**
   - This technology is engineered solely for **civilian medical diagnostic imaging**. Diversion for nuclear, chemical, or biological weapons development, missile technology, or unauthorized military/surveillance applications is strictly forbidden.

---

## 4. OEM Manufacturing Responsibilities

General Electric HealthCare and its authorized contract manufacturers must independently verify final Export Control Classification Numbers (ECCNs) and Harmonized System (HS) tariff codes for assembled units prior to cross-border shipment, factory tooling transfer, or foreign national technical data access.

Copyright (c) 2026 Revolutionary Technology Company. All rights reserved.
