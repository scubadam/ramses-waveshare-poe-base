<p align="center">
  <img src="docs/images/logo.png" width="260" alt="RAMSES-II STICK — 868 MHz PoE RF Base">
</p>

# RAMSES-II PoE RF Radio Base for Waveshare ESP32-S3-ETH (`v1.2`)

> [!NOTE]
> **STATUS — PCB `v1.2` INITIAL BRING-UP VERIFIED (SOAK-TESTING IN PROGRESS) · 3D CASE UNTESTED:**
> Physical JLCPCB-assembled `v1.2` boards arrived on **2026-12-21** and passed first-try PoE bring-up, stock `ramses_esp_eth` pin compatibility, frequency auto-tuning, and live Evohome RX/TX testing with zero hardware rework. Multi-day soak testing is still underway, and the JLC3DP 3D-printed case is still in transit (unverified fit).

A compact, plug-and-play **868 MHz CC1101 Radio Base carrier PCB** (and matching vented 3D-printed snap-fit enclosure) designed specifically for the **Waveshare ESP32-S3-ETH** development board + optional **Waveshare PoE Module (B)**, wired 1:1 to the stock upstream **[`PWhite-Eng/ramses_esp_eth`](https://github.com/PWhite-Eng/ramses_esp_eth)** firmware for Honeywell Evohome / RAMSES-II over wired PoE Ethernet + MQTT.

Designed, routed, DRC-verified, and exported **100% headlessly** using **KiCad 8 CLI (`kicad-cli` + `pcbnew`)**, **`easyeda2kicad`**, **Freerouting 2.1.0**, and **OpenSCAD**.

---

## Hardware Bring-Up & Initial Results (`v1.2` — 2026-12-21)

The 5 JLCPCB-assembled `v1.2` boards arrived with V-scored SMT tooling rails (snapped cleanly off) and booted on the very first power-on over PoE using stock `ramses_esp_eth` `v1.4.1` with zero bodge wires or pin remapping:

| Metric | Old M5Stack + Jumper PoC | `v1.2` + Stubby Antenna | **`v1.2` + 195 mm 868 MHz Whip** |
| :--- | :--- | :--- | :--- |
| **Evohome Controller (`01:xxxx`) RSSI** | `-86 dBm` | `-70.6 dBm` (`+15 dB`) | **`-63.4 dBm`** (**`+22.6 dB`**) |
| **BDR91 Boiler Relay #1 (`13:xxxx`) RSSI** | `-71 dBm` | `-57.3 dBm` (`+14 dB`) | **`-54.0 dBm`** (**`+17.0 dB`**) |
| **BDR91 Boiler Relay #2 (`13:xxxx`) RSSI** | `-71 dBm` | `-60.0 dBm` (`+11 dB`) | **`-49.0 dBm`** (**`+22.0 dB`**) |
| **TX Round-Trip ACK (`1F41` / `2349`)** | Retries / slower | **`12–18 ms`** (first-try ACK) | **`12–18 ms`** |
| **Tuned CC1101 Carrier (`!FT` → `!FS`)** | `868.2935 MHz` (`0x21655a`) | **`868.3078 MHz`** (`0x21657e`) | **`868.3078 MHz`** |
| **3.5-Day PoE Soak (`85 h`, heatsinks)** | — | — | **`36.9 °C` · `0` drops · `0` recoveries · `0` resets** |

> [!TIP]
> **Remember to run `scripts/tune_radio.py` (`!FT` → `!FS`)** on first bring-up if moving an already-flashed Waveshare from another CC1101 module — each `E07-900MM10S` has its own 26 MHz crystal tolerance (`+14.3 kHz` shift on our first unit).

| Assembled `v1.2` PCB (Top) | Assembled `v1.2` PCB (Bottom) | Stacked with Waveshare ESP32-S3-ETH + PoE Module (B) |
| :---: | :---: | :---: |
| ![PCB v1.2 Top](docs/images/pcb_v1.2_top.jpg) | ![PCB v1.2 Bottom](docs/images/pcb_v1.2_bottom.jpg) | ![Assembled Stack](docs/images/assembled_stack_side.jpg) |

---

## Compatible Target Hardware & Firmware

| Component | Exact Model | Notes |
| :--- | :--- | :--- |
| **MCU / Ethernet Board** | **Waveshare `ESP32-S3-ETH`** (`ESP32-S3R8` + `W5500` 10/100 Ethernet, 2×20-pin Pico-compatible downward headers, `72.8 × 21 mm`) | Plugs directly pins-down into `H1`/`H2` female sockets on this base |
| **Optional PoE HAT** | **Waveshare `PoE Module (B)`** (IEEE 802.3af, 5 V output) | Clips onto the top of the Waveshare board; powers both boards via `VSYS` |
| **Firmware** | **[`PWhite-Eng/ramses_esp_eth`](https://github.com/PWhite-Eng/ramses_esp_eth)** (stock default `config_pins.h`) | Zero firmware changes required (`GPIO 41/42/45/46/47/48`) |
| **Antenna** | Standard **868 MHz** male SMA antenna | Screws onto right-edge female SMA (`J1`, opposite end from RJ45/USB-C) |

---

## Hardware Design Highlights (`v1.2` — `77.5 × 23.0 mm`, 2-Layer)

- **Shielded 868 MHz CC1101 (`U1`):** Castellated **Ebyte `E07-900MM10S`** (`C5844212`) with built-in metal RF shield can, 26 MHz crystal, and factory-tuned 868 MHz matching network.
- **Dedicated Quiet 3.3 V RF Rail:** Separate **`AP2112K-3.3` LDO (`U2`)** fed from Waveshare `VSYS` (5 V from PoE or USB-C) → `10 µF` (`C2`) → `600 Ω @ 100 MHz` ferrite bead (`FB1`) → `10 µF` TX-burst bulk cap (`C5`) + `100 nF` (`C3`) + **`33 pF` 0402 C0G (`C4`, self-resonant at ~868 MHz)** right at `U1` pin 1.
- **Clean RF Path:** Short **5.00 mm** straight microstrip (`0.75 mm → 1.20 mm` taper matching `J1` center pad) over an unbroken bottom **GND plane**, flanked by 4 GND stitching vias into edge-launch SMA (`BWSMA-KE-P001`, `J1`).
- **EMI-Damped SPI Bus:** `33 Ω` series damping resistors (`R1–R4`) on all 4 SPI lines (`SCLK`, `MOSI`, `MISO`, `CSN`) with **zero external pull-ups/pull-downs** on ESP32-S3 boot-strapping pins `GPIO 45` (`MISO`) and `GPIO 46` (`CSN`).
- **Mechanical Alignment:** `2 × 20-pin` (`H1`/`H2`, `17.78 mm` Pico row pitch) upward-facing `8.5 mm` female socket headers + **4 × plated M2 (`2.2 mm`) GND mounting holes** aligned to the Waveshare `ESP32-S3-ETH` corner holes.

### Pinout Mapping (Verified against Waveshare `ESP32-S3-ETH-Schematic.pdf`)

| Waveshare Header | Pin | ESP32-S3 Signal | Radio Base Net | CC1101 (`U1`) Pin |
| :--- | :--- | :--- | :--- | :--- |
| **`H1` (Top row)** | `2` | `VSYS` (5 V PoE / USB-C) | `VSYS_5V` → `U2` LDO | Pin 1 (`VCC` via `FB1`) |
| **`H1` / `H2`** | `3, 8, 13, 18` | `GND` | `GND` | Pins 2, 7, 16 (`GND`) |
| **`H2` (Bottom row)** | `4` | `GPIO 48` | `CC1101_GDO2` | Pin 20 (`GDO2`) |
| **`H2` (Bottom row)** | `5` | `GPIO 47` | `CC1101_GDO0` | Pin 18 (`GDO0`) |
| **`H2` (Bottom row)** | `6` | `GPIO 46` *(strapping, no pulls)* | `CC1101_CSN` *(via `R4` 33 Ω)* | Pin 14 (`CSN`) |
| **`H2` (Bottom row)** | `7` | `GPIO 45` *(strapping, no pulls)* | `CC1101_MISO` *(via `R3` 33 Ω)* | Pin 12 (`MISO`) |
| **`H2` (Bottom row)** | `9` | `GPIO 42` | `CC1101_SCLK` *(via `R1` 33 Ω)* | Pin 15 (`SCK`) |
| **`H2` (Bottom row)** | `10` | `GPIO 41` | `CC1101_MOSI` *(via `R2` 33 Ω)* | Pin 13 (`MOSI`) |

---

## Manufacturing Files (`production/v1.2/`) & JLCPCB Settings

Ready-to-upload files in [`production/v1.2/`](production/v1.2/):
- **Gerbers + Excellon Drills:** [`ramses-waveshare-base-v1.2-gerbers.zip`](production/v1.2/ramses-waveshare-base-v1.2-gerbers.zip)
- **Merged BOM (9 unique parts, 6 JLCPCB Basic + 3 Extended):** [`jlcpcb-bom-v1.2.csv`](production/v1.2/jlcpcb-bom-v1.2.csv)
- **Pick-and-Place CPL (KiCad Gerber-origin `-Y`, incl. `H1`/`H2`):** [`jlcpcb-cpl-v1.2.csv`](production/v1.2/jlcpcb-cpl-v1.2.csv)
- **3D STEP Model:** [`ramses-waveshare-base-v1.2.step`](production/v1.2/ramses-waveshare-base-v1.2.step)
- **KiCad 8 DRC Report (`0` unconnected, `0` electrical/drill errors):** [`drc.json`](production/v1.2/drc.json)

### JLCPCB Order Settings Used
- **Layers:** `2` · **Dimensions:** `77.5 × 23.0 mm`
- **PCB Thickness:** **`1.6 mm`** *(mandatory for the `BWSMA-KE-P001` edge-launch SMA slot!)*
- **Outer Copper Weight:** `1 oz`
- **Surface Finish:** `LeadFree HASL` (or `ENIG`)
- **PCB Assembly:** **`Standard PCBA` — `Top Side` only** *(Standard PCBA is required for `U1`, `J1`, and through-hole `H1`/`H2` headers — boards arrive 100% assembled with zero soldering required)*

---

## 3D-Printed Vented Snap-Fit Case (`case/`)

> [!NOTE]
> Parametric OpenSCAD design ([`case/ramses_case.scad`](case/ramses_case.scad)) — **still in transit from JLC3DP / fit untested**.

![Vented Snap-Fit Case Preview](case/case_preview.png)

- **4 × integrated `4.2 mm` M2 floor standoffs** aligned to `MH1–MH4` (clears the `~3.2 mm` bottom overhang of the edge-launch SMA and `H1`/`H2` through-hole solder pins).
- **Chimney thermal ventilation:** Bottom & side intake slots aligned directly with the **W5500 Ethernet chip** (on the underside of the Waveshare board) + top & upper-side exhaust slots directly above the **PoE Module (B)** transformer & capacitors.
- **Support-free printing:** Two-piece clamshell ([`ramses_case_bottom.stl`](case/ramses_case_bottom.stl) + [`ramses_case_top.stl`](case/ramses_case_top.stl)) with an easy drop-in SMA U-slot that locks closed when the snap-fit lid clicks on.

---

## Headless Build Toolchain & Reproducibility

Everything in this repository was built and verified **100% from the command line** on Ubuntu 24.04 without a GUI:

### 1. Installed CLI Tools
```bash
# KiCad 8.0.9 CLI + pcbnew Python API + official footprints
sudo add-apt-repository -y ppa:kicad/kicad-8.0-releases
sudo apt-get update && sudo apt-get install -y --no-install-recommends \
  kicad kicad-symbols kicad-footprints openjdk-21-jre-headless openscad xvfb

# Official LCSC symbol / footprint / 3D model fetcher
python3 -m venv .venv
.venv/bin/pip install easyeda2kicad

# Headless autorouter (Freerouting v2.1.0)
curl -sL -o freerouting-2.1.0.jar \
  https://github.com/freerouting/freerouting/releases/download/v2.1.0/freerouting-2.1.0.jar
```

### 2. Regenerating Everything Headlessly
- **PCB build, routing, BOM & CPL:** See [`hardware/build_radio_base_v1_2.py`](hardware/build_radio_base_v1_2.py) and [`hardware/freerouting.json`](hardware/freerouting.json).
- **Gerbers, Drills, STEP, DRC & STLs:** See [`scripts/export_all.sh`](scripts/export_all.sh).

---

## License

MIT License — see [`LICENSE`](LICENSE).
