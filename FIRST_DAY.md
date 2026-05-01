# Wall-e — first day walkthrough

The choreographed sequence for the day everything arrives and you bring Wall-e online for the first time. Allow ~3 hours total — most of it is unboxing, wiring, and waiting for the Pi to flash. The actual planting takes 5 minutes at the end.

This guide assumes you've read [SETUP.md](SETUP.md) once and have all the parts from [BOM.md](BOM.md). If anything below isn't clear, the corresponding section in SETUP.md has more detail.

```
                       FIRST DAY
                      ───────────
   ┌──────────────────────────────────────────────────────┐
   │  1  Unbox + check parts                  ~15 min     │
   │  2  Flash microSD on the Mac             ~10 min     │
   │  3  Wire the breadboard                  ~30 min     │
   │  4  Solder the BH1750 + ADS1115 headers  ~20 min     │
   │  5  Boot the Pi, SSH in, install deps    ~25 min     │
   │  6  Pair Tapo P100, find its IP          ~10 min     │
   │  7  Run Pi-side test scripts             ~15 min     │
   │  8  Calibrate the soil sensor            ~5 min      │
   │  9  Set up the Mac side                  ~20 min     │
   │ 10  First end-to-end cycle               ~5 min      │
   │ 11  Plant the seed                       ~5 min      │
   │ 12  Install both services as agents      ~5 min      │
   └──────────────────────────────────────────────────────┘
```

---

## 1 · Unbox + check parts

Lay everything out and check against [BOM.md](BOM.md). Make sure you have:

- [ ] **Pi Zero 2 WH** (verify it has the **40-pin GPIO header pre-soldered** — you'll see the two rows of pins)
- [ ] **Micro-USB PSU** (5V/2.5A, official)
- [ ] **microSD card** + an SD-to-microSD adapter
- [ ] **Camera Module B0033** + the **3-cable Pi Zero ribbon kit** (the standard Pi 4 cable in the camera box does NOT fit the Pi Zero — you need the kit)
- [ ] **DHT22**, **BH1750** (with header pins still loose), **ADS1115** (header pins loose), **soil sensor**, **float switch**
- [ ] **PI018 GPIO kit** — labeled T-cobbler, ribbon, breadboard
- [ ] **Two jumper sets**: M-M and M-F
- [ ] **FIT0910 pump** (with included 1m silicone tubing) + **MR912 4-ch relay** + **Sunon 5V fan**
- [ ] **Tapo P100** + **soldering kit** (from Amazon)
- [ ] **E27 grow lamp** + **lamp socket cord**
- [ ] **Tiny Tim seeds**, **coco coir**, **15 cm pot**, **Jiffy pellets** (from Jardiland)

Plus household:
- [ ] cardboard box ~30 × 30 × 50 cm
- [ ] aluminium foil
- [ ] ~5 L plastic jug or bottle (water reservoir)
- [ ] spray bottle
- [ ] tape, scissors

If a critical Gotronic item is missing, stop and contact them. Everything else has substitutes.

---

## 2 · Flash the microSD card on your Mac

Per [SETUP.md §1.1](SETUP.md#11-flash-raspberry-pi-os-lite). Quick recap:

1. Install **Raspberry Pi Imager** if you don't have it: <https://www.raspberrypi.com/software/>
2. Imager → device: Pi Zero 2 W → OS: Pi OS Lite (64-bit) → storage: microSD
3. Hit ⚙️, set:
   - hostname: `walle`
   - SSH on (paste your public key from `~/.ssh/id_ed25519.pub` if you have one)
   - username `walle`, set a password
   - Wi-Fi: your network + password, country FR
   - locale: Europe/Paris, fr keyboard
4. Write. Eject when done.

While the SD flashes (≈ 5 min), do step 4 (soldering).

---

## 3 · Wire the breadboard (per [WIRING.md](WIRING.md))

Don't power the Pi yet. Just build the circuit.

1. Snap the **PI018 T-cobbler** into the breadboard. Note the pin labels printed on the cobbler.
2. **DHT22** → 3V3 / GND / GPIO4
3. **BH1750** → 3V3 / GND / SDA / SCL  (after soldering — see step 4)
4. **ADS1115** → 3V3 / GND / SDA / SCL  (after soldering — see step 4)
5. **Soil sensor** VCC → **5V** (not 3.3V), GND → GND, AOUT → ADS1115 A0
6. **Float switch** → GPIO5 + GND (polarity doesn't matter for a switch)
7. **4-ch relay**: VCC → 5V, GND → GND, IN1 → GPIO17 (pump), IN2 → GPIO27 (fan)
8. **Pump**: cut off the barrel jack, splice the +5V wire through relay COM1 → NO1, − to GND
9. **Fan**: red → through relay COM2 → NO2, black → GND
10. **Camera ribbon**: pick the right length from the 3-cable kit, plug into the Pi Zero CSI port (the small one, not the standard one) and the camera module

Don't power on yet.

---

## 4 · Solder the BH1750 and ADS1115 headers

Both modules ship with the header pin strip in the bag, not soldered. Each has 6 or 8 pins to solder — about 10 minutes total once you've practiced.

If you've never soldered: watch a 5-minute "through-hole soldering for beginners" video first. The kit comes with everything you need (iron, stand, solder, flux, desoldering pump for mistakes).

Quick reminders:
- iron at ~350 °C
- heat the **pad and the pin together** for 1–2 seconds, then touch solder to the joint (not the iron)
- a good joint looks like a shiny conical fillet, not a blob

Mistakes are easy to fix with the included desoldering pump. If you bridge two pins, heat the bridge and suck it off.

---

## 5 · Boot the Pi, SSH in, install deps

1. SD card → Pi → power on (micro-USB PSU into the **PWR** port, not the USB-OTG port)
2. Wait ~2 minutes for first-boot setup
3. From your Mac:
   ```sh
   ssh walle@walle.local
   ```
   First time you'll get a host-key prompt, accept it.
4. On the Pi:
   ```sh
   sudo raspi-config
   # 3 Interface Options → I5 I2C → enable. Then Finish, reboot.

   sudo apt update
   sudo apt install -y \
       git python3-venv python3-pip python3-libcamera python3-picamera2 \
       libatlas-base-dev i2c-tools
   ```
5. Verify wiring:
   ```sh
   i2cdetect -y 1
   ```
   You should see `0x23` (BH1750) and `0x48` (ADS1115). If a chip is missing → bad solder joint or wiring; fix before moving on.

6. Clone the repo:
   ```sh
   cd ~
   git clone https://github.com/Vistawizard/wall-e.git
   cd wall-e
   python3 -m venv --system-site-packages .venv
   source .venv/bin/activate
   pip install -r requirements-pi.txt
   ```

---

## 6 · Pair the Tapo P100 + find its IP

1. Plug the Tapo into a wall socket. Plug the grow lamp into the Tapo. (Lamp doesn't need to be on yet.)
2. Phone → Tapo app → sign in or create a TP-Link account
3. **+ Add device** → follow the pairing flow. The plug joins your Wi-Fi.
4. Tap the device → settings (⚙) → **Device Info** → note the **IP address** (e.g. `192.168.1.42`)
5. *(recommended)* In your router admin, reserve that IP for the plug's MAC

---

## 7 · Run Pi-side tests

```sh
# (still in ~/wall-e on the Pi, with venv active)

cp .env.example .env
nano .env
```

Fill in (Pi side only — leave brain-side blank):
- `PI_TOKEN` — generate: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- `TAPO_EMAIL`, `TAPO_PASSWORD`
- `TAPO_LAMP_IP` (from step 6)
- `PLANTING_DATE` — leave today's date for now; you'll set the real one in step 11

Then:

```sh
python -m scripts.test_sensors      # all five sensors respond
python -m scripts.test_camera       # captures a frame
python -m scripts.test_pump --seconds 2
python -m scripts.test_fan
python -m scripts.test_tapo         # smart plug toggles on, off
```

Each script prints a final ✅ or ❌. **Stop and fix any ❌ before continuing.** The troubleshooting table in [SETUP.md](SETUP.md#troubleshooting) covers the common failures.

---

## 8 · Calibrate the soil sensor

```sh
python -m scripts.calibrate_soil
```

It walks you through:
1. Hold the sensor in air (completely dry) → press Enter → records dry value
2. Submerge the sensor in tap water up to the line → press Enter → records wet value
3. Prints two numbers

Edit `src/config.py` and replace:

```python
SOIL_DRY_RAW = <value from step 1>
SOIL_WET_RAW = <value from step 2>
```

---

## 9 · Set up the Mac side

(Now switch back to the Mac.)

1. Make sure Claude Code is logged in:
   ```sh
   claude /login
   claude -p "say OK"   # smoke test
   ```

2. Repo on the Mac:
   ```sh
   cd ~
   git clone https://github.com/Vistawizard/wall-e.git
   cd wall-e
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-brain.txt
   ```

3. Copy the `.env` from this Claude Code working directory if you've been editing it here, or fill from `.env.example`:
   - `PI_URL=http://walle.local:8080`
   - `PI_TOKEN` — same value as on the Pi
   - `PLANTING_DATE` — same date as on the Pi (will set real date in step 11)
   - `GITHUB_TOKEN` — fine-grained PAT, scope `Contents: read & write` on the wall-e repo
   - `GITHUB_REPO` — `your-username/wall-e`
   - `DISCORD_WEBHOOK_URL` — already in your local `.env` if you followed earlier steps

4. (optional) SSH key + sudoers for auto-recovery — see [SETUP.md §2.5](SETUP.md#25-optional-set-up-auto-recovery--discord-alerts)

5. Smoke tests:
   ```sh
   python -m scripts.test_claude       # Claude Code works
   python -m scripts.test_pi_health    # Pi reachable
   python -m scripts.test_publish      # docs/ updates + git push
   ```

---

## 10 · First end-to-end cycle

On the Pi:
```sh
sudo ./deploy/install-pi.sh
```

The Pi service is now up on port 8080 and will restart on every Pi reboot.

On the Mac:
```sh
python -m src.brain --once
```

This is the moment. The brain:
1. Fetches sensor state + a fresh photo from the Pi
2. Asks Claude Code (via your subscription) what to do
3. Posts the decision back to the Pi (lamp / fan / pump applied)
4. Logs the cycle, publishes to `docs/`, pushes to GitHub

The dashboard at `https://<your-username>.github.io/wall-e/` should update within ~30 seconds. You should also see a Wall-e message in `#wall-e` on Discord if you wired that.

If something fails, look at `data/brain.stderr.log` and the troubleshooting table in SETUP.md.

---

## 11 · Plant the seed (the real Day 0)

Now that everything works dry-run, plant for real.

1. Hydrate a Jiffy pellet in a small bowl of warm water for 5 minutes — it expands from a flat disc to a soil cylinder
2. Push 1–2 Tiny Tim seeds into the top, ~5 mm deep
3. Place the pellet in the 15 cm pot, top up with coco coir to the rim
4. Insert the soil moisture sensor in the coir, ~3 cm from the seed, halfway down the pot's depth
5. Run the pump tubing to the top of the soil (just lay it on the surface; you can secure with tape)
6. Fill the reservoir (5 L jug) with tap water, drop in the pump and the float switch (float should sit upright on the surface)
7. Place the pot inside the cardboard box. Position the camera in the lid, looking down.
8. Plug the lamp into the Tapo (it'll only fire when Wall-e turns it on)
9. **Update `PLANTING_DATE` in BOTH `.env` files** (Pi and Mac) to **today's actual date**:
   ```sh
   # On both machines:
   nano .env       # set PLANTING_DATE=YYYY-MM-DD
   ```
10. Restart the Pi service to pick up the new date:
    ```sh
    # On the Pi
    sudo systemctl restart walle-pi
    ```

---

## 12 · Install both services as launchd agents (Mac)

The brain needs to fire every 30 minutes from here on. The watchdog every 5.

```sh
cd ~/wall-e
./deploy/install-mac.sh
```

Verify:
```sh
launchctl list | grep walle
# com.walle.brain     ← cycle every 30 min
# com.walle.watchdog  ← health ping every 5 min

tail -f data/brain.stdout.log
```

Wall-e is now alive. You should see a cycle entry every ~30 minutes, the dashboard updates after each, the watchdog stays quiet (Pi is healthy), and at the end of the first day you'll get the first daily reflection in `#wall-e`.

---

## After day 1

You're hands-off until one of these happens:

| Trigger | What to do |
|---|---|
| Reservoir float trips → Discord ping | Refill the jug |
| Discord/dashboard says **Pi offline** | Check power, Wi-Fi; the watchdog will try to auto-restart first |
| Discord/dashboard says **brain stale** | Check `tail data/brain.stderr.log` on the Mac |
| Plant looks weird in the dashboard photo | Read Wall-e's `assessment` field; usually it'll have noticed and noted what's off |
| First flower (around day 45) | Optional: gently flick flower clusters daily |
| First red tomato (around day 85+) | Pick it. Eat it. 🍅 |

For everything else, [LIFECYCLE.md](LIFECYCLE.md) explains what Wall-e is doing and why at every stage.
