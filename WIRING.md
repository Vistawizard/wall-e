# Wall-e Wiring

Wire-by-wire connections for the full build. The PI018 GPIO kit (item 10 in [BOM.md](BOM.md)) gives you a labeled "T-cobbler" breakout that puts every Pi GPIO pin onto the breadboard with text labels next to each row — wire to those rows, not directly to the Pi.

## Pi Zero 2 W pinout (40-pin GPIO)

```
       3V3  (1)  (2)  5V       ◄ Pi 5V rail (sensors + relay VCC)
     GPIO2  (3)  (4)  5V       ◄ Pi 5V rail (relay JD-VCC)
     GPIO3  (5)  (6)  GND
     GPIO4  (7)  (8)  GPIO14
       GND  (9) (10)  GPIO15
    GPIO17 (11) (12)  GPIO18
    GPIO27 (13) (14)  GND
    GPIO22 (15) (16)  GPIO23
       3V3 (17) (18)  GPIO24
    GPIO10 (19) (20)  GND
     GPIO9 (21) (22)  GPIO25
    GPIO11 (23) (24)  GPIO8
       GND (25) (26)  GPIO7
     GPIO0 (27) (28)  GPIO1
     GPIO5 (29) (30)  GND
     GPIO6 (31) (32)  GPIO12
    GPIO13 (33) (34)  GND
    GPIO19 (35) (36)  GPIO16
    GPIO26 (37) (38)  GPIO20
       GND (39) (40)  GPIO21
```

`(1)` is the corner pin nearest the microSD slot — same as Pi 4. The PI018 T-cobbler is keyed so it can only go on one way.

## Connection table

| Component | Pin on component | Pi pin (BCM) | Header pin (#) | Notes |
|---|---|---|---|---|
| **DHT22** module | VCC | 3V3 | 1 | 3.3V supply |
| | GND | GND | 6 | |
| | DATA | GPIO4 | 7 | 1-wire, 10kΩ pull-up integrated on module |
| **BH1750** | VIN | 3V3 | 17 | I2C, also has 3Vo regulator output |
| | GND | GND | 9 | |
| | SDA | GPIO2 (SDA1) | 3 | |
| | SCL | GPIO3 (SCL1) | 5 | |
| **ADS1115** | VDD | 3V3 | 17 (shared) | I2C |
| | GND | GND | 9 (shared) | |
| | SDA | GPIO2 | 3 (shared) | |
| | SCL | GPIO3 | 5 (shared) | |
| | A0 | (soil sensor signal) | — | analog input |
| **Capacitive soil sensor** | VCC (red) | **5V** | 2 | NOT 3.3V — output saturates |
| | GND (black) | GND | 6 (shared) | |
| | AOUT (yellow) | ADS1115 A0 | — | 0–3 V analog |
| **FLSW1 float switch** | wire 1 | GPIO5 | 29 | internal pull-up enabled in code |
| | wire 2 | GND | 30 | |
| **4-ch relay (333022)** | VCC (5V supply) | 5V | 4 | relay coil power |
| | GND | GND | 14 | |
| | IN1 | GPIO17 | 11 | pump |
| | IN2 | GPIO27 | 13 | fan |
| | IN3 | GPIO22 | 15 | spare (heat mat future) |
| | IN4 | GPIO23 | 16 | spare |
| **Camera** | (CSI ribbon) | CSI port | — | 22-pin mini-CSI Pi Zero ribbon (item 5 in BOM) |

I2C pull-ups: the Pi has 1.8kΩ pull-ups on SDA/SCL built into the SoC pads — no external pull-ups needed for the BH1750 + ADS1115.

## Pump and fan (5V load side of the relay)

Both run from the Pi's 5V rail switched through the relay. Wire the relay output as a series interruption on the +5V line, not the GND line.

```
Pi 5V (pin 4) ──┬──[ COM1 (relay) NO1 ]── pump (+) ──── pump (−) ── GND (pin 6)
                │
                └──[ COM2 (relay) NO2 ]── fan (+) ───── fan (−) ─── GND (pin 6)
```

The FIT0910 pump comes with a 5.5×2.1 mm barrel jack on the end of its cable. Cut the jack off, strip the two wires, and splice them as shown above.

The Sunon fan has bare wires already. Red = +, black = −.

**Why the relay over a MOSFET:** simpler for beginners and the optocoupler isolation prevents any motor noise from getting back into the Pi's 5V rail. The 333022 module triggers on 3.3V logic from GPIO directly — no level shifter needed.

## Mains side

There is no mains wiring. The grow lamp plugs into a TP-Link Tapo P100 smart plug, which the Pi controls over Wi-Fi via `python-kasa`. **No 220V touches the breadboard.**

## I2C address map

| Address | Device |
|---------|--------|
| 0x23    | BH1750 |
| 0x48    | ADS1115 |

After wiring is done, verify with `i2cdetect -y 1` — both addresses should appear.

## Wiring sketch (top-down view)

```
                    ┌─────────────────┐
                    │  Pi Zero 2 WH   │
                    │  (with header)  │
                    └────────┬────────┘
                             │  40-pin ribbon
                             ▼
       ┌─────────────────────────────────────────────┐
       │  PI018 T-cobbler  →  400-pt breadboard      │
       └──┬──────┬──────┬──────┬──────┬──────────────┘
          │      │      │      │      │
        DHT22  BH1750  ADS    soil   float   ┌─── 4-ch relay
                       1115   sensor switch  │     ↓
                                             │   pump fan (spare) (spare)
                                             ▼
                                       Pi 5V switched through NO1/NO2
```

## Physical layout inside the cardboard box

```
       cardboard box (foil-lined, ~30×30×50 cm)
   ┌───────────────────────────────────────────┐
   │                                           │
   │    🪴  Tiny Tim in 15 cm pot              │
   │   ────                                    │
   │    │ soil sensor                          │
   │    │                                      │
   │    │              ╔═══════╗               │
   │    │              ║ E27   ║  grow lamp    │
   │    │              ║ 30W   ║  (top)        │
   │    │              ╚═══╤═══╝               │
   │    │                  │                   │
   │   ┌┴┐  pump tube      │                   │
   │   │ │ ◄──── reservoir (5L jug, outside)   │
   │   └─┘                                     │
   │  fan ────►                                │
   │                                           │
   │     camera looking down from inside lid   │
   └───────────────────────────────────────────┘

       Pi + breadboard sit OUTSIDE the box
       (humidity-safe). Sensor wires enter
       through small holes in the side.
```

## Bringing it up

After all wiring:

1. `i2cdetect -y 1` — verify 0x23 and 0x48 appear
2. `python -m scripts.test_sensors` — read every sensor, print values
3. `python -m scripts.test_pump --seconds 2` — pulse the pump (sensor end submerged in test water)
4. `python -m scripts.test_fan` — fan spins for 5 seconds
5. `python -m scripts.test_camera` — capture and save one frame
6. `python -m scripts.test_tapo` — toggle the smart plug
7. `python -m scripts.calibrate_soil` — record dry/wet ADC values
8. `python -m scripts.test_claude` — verify API key + small request
9. `python -m src.main --once` — run a single full cycle end-to-end

If all 9 pass, enable the systemd service and walk away.
