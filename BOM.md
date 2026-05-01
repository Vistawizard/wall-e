# Wall-e — Bill of Materials (Paris / France)

Verified April 2026. Total ~226 €. **Most items consolidated to Gotronic.**

> **Status legend**:
> - ✅ Verified live (page fetched, price/stock confirmed)
> - 🔍 Search by name (URL changes too often to trust)
> - ⚠️ Stock tight — order soon
> - 🟢 Ordered

## 📋 Procurement status

| Vendor | Status | Order # | Date | Subtotal |
|--------|--------|---------|------|----------|
| Gotronic | 🟢 Ordered | `000670945` | 2026-05-01 | 161.85 € |
| Amazon.fr | 🟢 Ordered (arrives Mon 2026-05-04) | — | 2026-05-01 | 25.81–27.71 € |
| Castorama / Leroy Merlin | ⏳ Pending | — | — | ~30 € |
| Jardiland | ⏳ Pending | — | — | ~12 € |

## 🛒 Gotronic — 161.85 € — 🟢 ORDERED (#000670945, 2026-05-01)

| # | Item | URL | € | Stock |
|---|------|-----|---|-------|
| 1 | Raspberry Pi Zero 2 WH (pre-soldered headers) ✅ | [Gotronic](https://www.gotronic.fr/art-carte-raspberry-pi-zero-2-wh-39805.htm) | 24.90 | 7 ⚠️ |
| 2 | Micro-USB PSU 5V/2.5A (SC0624) ✅ | [Gotronic](https://www.gotronic.fr/art-alimentation-micro-usb-23971.htm) | 8.50 | 35 |
| 3 | SanDisk Ultra 32GB microSD UHS-I ✅ | [Gotronic](https://www.gotronic.fr/art-carte-micro-sd-sandisk-32gb-49149.htm) | 18.50 | 250+ |
| 4 | Arducam B0033 5MP OV5647 camera ✅ | [Gotronic](https://www.gotronic.fr/art-module-camera-5-mpx-b0033-24876.htm) | 8.90 | 26 |
| 5 | Pi Zero camera ribbon kit (3 cables, 15→22-pin) ✅ | [Gotronic](https://www.gotronic.fr/art-jeu-de-3-nappes-pour-pi-zero-et-pi-5-rb-cam-zero-35326.htm) | 10.70 | 42 |
| 6 | DHT22 module SEN-DHT22 ✅ | [Gotronic](https://www.gotronic.fr/art-module-capteur-t-et-humidite-sen-dht22-31502.htm) | 8.55 | 250+ |
| 7 | BH1750 light sensor (Adafruit ADA4681) ✅ | [Gotronic](https://www.gotronic.fr/art-capteur-de-lumiere-bh1750-ada4681-33469.htm) | 5.90 | 50 |
| 8 | ADS1115 16-bit ADC (Adafruit ADA1085) ✅ | [Gotronic](https://www.gotronic.fr/art-module-4-canaux-analogiques-i2c-ada1085-21114.htm) | 19.90 | 11 |
| 9 | Capacitive soil moisture sensor (Grove SEN0193 / 101020614) ✅ | [Gotronic](https://www.gotronic.fr/art-capteur-capacitif-d-humidite-101020614-31280.htm) | 7.20 | 47 |
| 10 | PI018 GPIO kit — T-cobbler + 40-pin ribbon + 400-pt breadboard ✅ | [Gotronic](https://www.gotronic.fr/art-kit-gpio-pour-raspberry-pi-pi018-25862.htm) | 10.90 | 80 |
| 11 | BBJ10 — 40 M-M jumpers, 20cm ✅ | [Gotronic](https://www.gotronic.fr/art-nappe-de-40-cables-de-20-cm-m-m-bbj10-21989.htm) | 3.95 | 149 |
| 12 | BBJ11 — 40 M-F jumpers, 20cm ✅ | [Gotronic](https://www.gotronic.fr/art-nappe-de-40-cables-20-cm-de-connexion-m-f-bbj11-21991.htm) | 3.95 | 219 |
| 13 | FIT0910 mini submersible pump (3-6V, 80-100 L/h, 1m tubing) ✅ | [Gotronic](https://www.gotronic.fr/art-pompe-miniature-submersible-fit0910-37155.htm) | 3.10 | 124 |
| 14 | 4-channel 5V relay 333022 (3.3V trigger, opto) ✅ | [Gotronic](https://www.gotronic.fr/art-module-4-relais-5-vcc-333022-38327.htm) | 14.90 | 13 |
| 15 | Float switch FLSW1 (water level) ✅ | [Gotronic](https://www.gotronic.fr/art-detecteur-de-niveau-no-flsw1-11543.htm) | 7.50 | 32 |
| 16 | Sunon MF40100V2 5V 40mm fan (Maglev, 21 dB, 7 CFM) ✅ | [Gotronic](https://www.gotronic.fr/art-mf40100v2-29416.htm) | 4.50 | 20 |

**Gotronic subtotal: 161.85 €** (+ shipping ~5–8 € depending on method)

## 📦 Amazon.fr — ~28 € (or ~26 € with the soldering kit voucher)

| Item | URL | € |
|------|-----|---|
| TP-Link Tapo P100(FR) — 1 Pack, Type E plug, 10A, 230V ✅ | [Amazon.fr B089B6ZJ22](https://www.amazon.fr/-/en/gp/product/B089B6ZJ22/) | 8.72 |
| ChaneeHann 80W soldering kit — adjustable 180-500°C, LCD, 15-in-1 (iron + stand + 50g solder + desoldering pump + braid + tweezers + tips + hard case) ✅ | [Amazon.fr B0FGJ4KBSG](https://www.amazon.fr/-/en/gp/product/B0FGJ4KBSG/) | 18.99 |

**Subtotal: 27.71 €** (click the on-page voucher on the soldering kit → **17.09 €** instead of 18.99 → cart drops to **25.81 €**)

Why these:
- **Tapo P100** is the only mainstream French smart plug supported natively by `python-kasa`. Konyks / SmartLife / Nedis use a different protocol (Tuya) that would force a code rewrite.
- **ChaneeHann kit** has everything needed for one-off soldering of the BH1750 + ADS1115 header pins — 12 solder joints, ~20 minutes of work. Gotronic's equivalent kit is 39.50 €, not worth it for a single project.

## 🏬 Castorama / Leroy Merlin (in person) ~30 €

| Item | Search term | € |
|------|-------------|---|
| E27 30W full-spectrum grow lamp | "ampoule horticole E27 30W spectre complet" | ~25 |
| Douille E27 avec cordon + interrupteur (Tibelec) | "douille E27 avec cordon" | ~5 |

## 🌱 Jardiland (in person) ~12 €

| Item | € |
|------|---|
| Graines Tomate Tiny Tim | ~3 |
| Fibre de coco 5L | ~6 |
| 15 cm plastic pot (any cheap one) | ~3 |

## 🆓 Free / household
- Cardboard box ~30×30×50 cm + aluminum foil interior = grow chamber
- Spray bottle, glass/jar for water reservoir
- Tape / hot glue to mount sensors

## Grand total: ~226 €

| Bucket | € |
|--------|---|
| Gotronic | 162 |
| Amazon.fr | 22 |
| Castorama / Leroy Merlin | 30 |
| Jardiland | 12 |
| **Total** | **~226 €** |

## ⚠️ Compatibility notes — verified

1. **Pi Zero 2 WH** — 40-pin GPIO header pre-soldered. Same pinout as Pi 4. Power: micro-USB 5V/2.5A.
2. **Camera** — Arducam B0033 ships with the standard 15-pin Pi 4 cable; Pi Zero needs the 22-pin mini-CSI ribbon, which the **RB-CAM-ZERO 3-cable kit** (item 5) provides.
3. **I2C addresses** — BH1750=0x23, ADS1115=0x48 (no conflicts).
4. **DHT22** — 1-wire (NOT I2C). Wire to GPIO4. The SEN-DHT22 module has VCC/DATA/GND, internal 10kΩ pull-up.
5. **Soil sensor** — capacitive (no corrosion), 0–3V analog out → ADS1115. Power from **Pi 5V rail** (pin 2 or 4), NOT 3.3V.
6. **Soldering needed** — BH1750 + ADS1115 ship with header pins loose. Soldering kit covers this.
7. **Tapo P100** — local Wi-Fi control via `python-kasa` with KLAP encryption + your TP-Link account credentials. Initial pairing in the Tapo app, then commands flow over LAN.
8. **Lamp** — AC 85-265V universal, 30W LED draws ~0.13A. Through Tapo (10A rated) → safe.

## What Claude controls

- **Lamp** via Tapo P100 (~16h on / 8h off vegetative; tuned by lifecycle stage)
- **Fan** (Sunon MF40100V2 + relay on GPIO27) — air circulation + pollination vibration during flowering
- **Water pump** (FIT0910 + relay on GPIO17) — doses water in seconds (~25 mL/sec at 5V)
- **Float switch** (FLSW1 on GPIO5) — read-only, pump auto-skips when reservoir is dry
- **Visual assessment** via camera every 30 min — autonomous, no human intervention

## Order plan

1. **Gotronic** — 🟢 placed 2026-05-01, order `#000670945` (161.85 €)
2. **Amazon.fr** — 🟢 placed 2026-05-01, arrives Mon 2026-05-04 (Tapo + soldering kit)
3. **Castorama / Leroy Merlin** — E27 lamp + douille (~30 €)
4. **Jardiland** — seeds + coir + pot (~12 €)

## Future upgrades (when budget allows)

- 4-ch 5V relay (~6 €) → adds USB fan / pump control
- SCD41 CO2 sensor (~50 €) → completes the data picture
- Proper grow tent (~50 €) → replaces cardboard box
