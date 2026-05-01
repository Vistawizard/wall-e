# Wall-e — Setup guide

> **Looking for the day-everything-arrives walkthrough?** [FIRST_DAY.md](FIRST_DAY.md) is a tighter, choreographed sequence (~3 hours, end-to-end). Use this SETUP.md as the reference manual; use FIRST_DAY.md as the recipe.

Wall-e is split across two machines:

- **The Pi (Pi Zero 2 W)** runs an HTTP service that exposes sensors + actuators.
- **The Mac (Mac Studio, always on)** runs the brain — every 30 min it fetches state from the Pi, asks Claude Code what to do, and posts the decision back. Reasoning uses your **Claude subscription**, no Anthropic API key.

Both machines have the same git repo checked out. They install different requirements files and run different services.

```
   Mac Studio (brain)             Pi Zero 2 W (I/O)
   ────────────────────           ─────────────────
   launchd, every 30 min  ──HTTP─►  uvicorn HTTP server
     fetch /state                    ── reads DHT22, BH1750,
     run `claude -p`                    ADS1115, soil, float
     post /actuate          ◄──────  responds with JSON
     publish to docs/                runs pump/fan/Tapo
     git push to GitHub
```

---

## Part 1 — Pi setup

### 1.1 Flash Raspberry Pi OS Lite

1. Install **Raspberry Pi Imager** from <https://www.raspberrypi.com/software/>.
2. Open the imager, set:
   - Device: Raspberry Pi Zero 2 W
   - OS: Raspberry Pi OS (other) → **Raspberry Pi OS Lite (64-bit)**
   - Storage: your microSD
3. Click ⚙ before writing:
   - Hostname: `walle`
   - Enable SSH (recommended: public-key auth)
   - Username: `walle`, set a password
   - Wireless LAN: SSID + password, country FR
   - Locale: timezone Europe/Paris, keyboard fr
4. Write. Insert into the Pi. Power on with the micro-USB PSU.

After ~2 min the Pi will be reachable as `walle.local`:

```sh
ssh walle@walle.local
```

### 1.2 Enable I2C, install system packages

```sh
sudo raspi-config
# 3 Interface Options → I5 I2C → enable. Reboot.

sudo apt update
sudo apt install -y \
    git python3-venv python3-pip python3-libcamera python3-picamera2 \
    libatlas-base-dev i2c-tools
```

`python3-picamera2` from apt is much easier than installing it via pip.

### 1.3 Wire it up

Per [WIRING.md](WIRING.md). Verify wiring before powering on:

```sh
i2cdetect -y 1
# should show 0x23 (BH1750) and 0x48 (ADS1115)
```

### 1.4 Clone repo + Python venv

```sh
cd ~
git clone https://github.com/Vistawizard/wall-e.git
cd wall-e

python3 -m venv --system-site-packages .venv  # --system-site-packages so picamera2 is visible
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-pi.txt
```

### 1.5 Configure `.env` (Pi side)

```sh
cp .env.example .env
nano .env
```

Fill in the **Pi-side** section:

| Var | Value |
|---|---|
| `PI_TOKEN` | Generate a long random string. **The Mac must use the same value.** Generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
| `TAPO_EMAIL` / `TAPO_PASSWORD` | Your TP-Link account |
| `TAPO_LAMP_IP` | The plug's local IP (after pairing in the Tapo app — see 1.6) |
| `PLANTING_DATE` | The day you plant the seed (YYYY-MM-DD) |

### 1.6 Pair the Tapo P100 + find its IP

1. Plug the Tapo into a wall socket, plug the grow lamp into the Tapo.
2. Install the **Tapo** app on your phone, sign in or create a TP-Link account.
3. **+ Add device**, follow the prompts to put the plug on your Wi-Fi.
4. Once paired, tap the device → settings (gear) → **Device Info** → IP address. Note it.
5. (Recommended) Reserve that IP in your router's DHCP so it doesn't change.
6. Put the IP in `.env` as `TAPO_LAMP_IP`.

### 1.7 Bring-up checklist (Pi side)

```sh
i2cdetect -y 1                              # 0x23, 0x48
python -m scripts.test_sensors              # all sensors respond
python -m scripts.test_camera               # captures a frame
python -m scripts.test_pump --seconds 2     # pump pulses
python -m scripts.test_fan                  # fan spins
python -m scripts.test_tapo                 # smart plug toggles
python -m scripts.calibrate_soil            # records dry/wet → edit src/config.py
```

If any step fails, see the troubleshooting table at the bottom — don't move on.

### 1.8 Install the Pi service

```sh
sudo ./deploy/install-pi.sh
```

Verify:

```sh
curl http://localhost:8080/health
# {"ok":true}

sudo systemctl status walle-pi
journalctl -u walle-pi -f
```

The service is now bound to port 8080 and will restart on reboot.

---

## Part 2 — Mac (brain) setup

### 2.1 Install Claude Code

If it's not already there:

```sh
brew install anthropic/anthropic/claude-code   # or follow the official install guide
claude /login                                   # one-time, uses your subscription
claude -p "Hello"                               # smoke test
```

### 2.2 Clone repo + venv

```sh
cd ~
git clone https://github.com/Vistawizard/wall-e.git
cd wall-e

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-brain.txt
```

### 2.3 Configure `.env` (brain side)

```sh
cp .env.example .env
nano .env
```

Fill in the **brain-side** section:

| Var | Value |
|---|---|
| `PI_URL` | `http://walle.local:8080` (or the Pi's local IP) |
| `PI_TOKEN` | **Same value as on the Pi** |
| `PLANTING_DATE` | Same date as on the Pi |
| `GITHUB_TOKEN` | Fine-grained PAT, scope: `Contents: read & write` on the wall-e repo |
| `GITHUB_REPO` | `your-username/wall-e` |
| `CLAUDE_MODEL` | (optional) e.g. `claude-opus-4-7` |

### 2.4 Bring-up checklist (brain side)

```sh
python -m scripts.test_claude                # `claude -p` works
python -m scripts.test_pi_health             # Pi service reachable + token OK
python -m scripts.test_publish               # docs/ updates + git push works
python -m src.brain --once                   # full real cycle end-to-end
```

The last command will:
- HTTP-fetch sensor state + image from the Pi
- Run Claude Code locally with the cycle prompt
- HTTP-post the decision back to the Pi (lamp / fan / pump applied)
- Append to `data/log.jsonl`
- Write `docs/data/latest.json` and push to GitHub
- Display the result on the dashboard

### 2.5 (Optional) Set up auto-recovery + Discord alerts

These are nice-to-haves — the watchdog works without them. Skip ahead to 2.6 if you don't want them.

#### Auto-recovery via SSH

Lets the watchdog `ssh walle@walle.local sudo systemctl restart walle-pi` when the Pi is unreachable, before bothering you. Requires two things:

1. **Passwordless SSH from the Mac to the Pi.** On the Mac:
   ```sh
   ssh-copy-id walle@walle.local
   # Verify: this command should succeed without prompting:
   ssh -o BatchMode=yes walle@walle.local true
   ```
2. **Passwordless `sudo` for that one command.** On the Pi:
   ```sh
   sudo visudo
   # Add this line at the bottom and save:
   walle ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart walle-pi
   ```

In the Mac's `.env`:
```sh
PI_SSH_HOST=walle@walle.local
AUTO_RESTART_ENABLED=true
```

To disable auto-recovery later, set `AUTO_RESTART_ENABLED=false` (or unset `PI_SSH_HOST`).

#### Discord webhook

In Discord: pick the channel → ⚙️ → **Integrations** → **Webhooks** → **New Webhook** → name it "Wall-e", copy the URL. Paste into `.env`:

```sh
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
```

Test it:
```sh
python -m src.watchdog --test-discord
# Check the channel — you should see "Wall-e — test"
```

### Notification + recovery flow

```
   ┌────────────── watchdog tick (every 5 min) ──────────────┐
   │                                                         │
   │  GET Pi /health                                         │
   │   │                                                     │
   │   ├─ OK ───────────────────► clear failures, stay quiet │
   │   │                                                     │
   │   └─ FAIL ─► 3 in a row?                                │
   │              │                                          │
   │              ├─ no  ──► record, wait                    │
   │              │                                          │
   │              └─ yes ──► SSH restart enabled?            │
   │                          │                              │
   │                          ├─ yes ──► restart, ping       │
   │                          │           │                  │
   │                          │           ├─ now OK ──► AUTOFIX log entry, no alert │
   │                          │           └─ still down ──► alert │
   │                          │                              │
   │                          └─ no  ──► alert               │
   │                                                         │
   │  log.jsonl > 60 min stale?                              │
   │   └─ yes ──► STALE alert (no auto-recovery)             │
   │                                                         │
   ├─► docs/data/health.json (always)                        │
   ├─► git push docs/  (when status flips)                   │
   └─► Discord + macOS toast + data/alerts.log               │
```

### 2.6 Install the brain + watchdog (launchd)

```sh
./deploy/install-mac.sh
```

This installs **two** launchd agents:

- `com.walle.brain` — fires every 30 min, runs a full cycle
- `com.walle.watchdog` — fires every 5 min and:
  - Pings the Pi `/health` endpoint
  - Reads the local cycle log to detect a stale brain (no cycle in 60 min)
  - On Pi outage: tries `ssh sudo systemctl restart walle-pi` first; alerts only if that fails
  - On stale brain: alerts (no auto-recovery — needs human eyes)
  - Notification channels: macOS toast, Discord webhook (if configured), `data/alerts.log`
  - Pushes the "offline" banner to the public dashboard immediately

```sh
launchctl list | grep walle           # both agents listed
tail -f data/brain.stdout.log         # cycle log
tail -f data/watchdog.stdout.log      # health pings
tail -f data/alerts.log               # outage + recovery history
python -m src.watchdog --status       # current state
```

---

## Part 3 — Plant the seed

1. Hydrate a Jiffy pellet in warm water until it expands.
2. Push 1–2 Tiny Tim seeds in, ~5 mm deep.
3. Place the pellet in the 15 cm pot, top up with coco coir.
4. Insert the soil moisture sensor in the coir, ~3 cm from the seed, halfway down.
5. Place the pot inside the cardboard box. Run the pump tubing to the top of the soil.
6. Fill the reservoir (5 L jug) with tap water, drop the pump and float switch into it.
7. Set the date in `.env` (both Pi and Mac) as `PLANTING_DATE`.

After this, see [LIFECYCLE.md](LIFECYCLE.md) for what Wall-e does at each phase over the next ~100 days, and what (if anything) you'll need to do.

---

## Part 4 — Enable GitHub Pages

In your repo settings on github.com:

- **Pages** → Source: Deploy from a branch → Branch: `main` → Folder: `/docs`
- Save.

After the next cycle the dashboard will be live at `https://<your-username>.github.io/wall-e/`.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `i2cdetect` shows nothing on bus 1 | `sudo raspi-config` → Interface → I2C → enable; reboot |
| BH1750/ADS1115 missing from i2cdetect | Check SDA/SCL wiring + 3V3 power |
| DHT22 returns `None` | Wait 30 s between reads; verify VCC = 3V3 |
| Camera fails | Use the 22-pin Pi Zero ribbon (BOM item 5); picamera2 doesn't need Legacy Camera enabled |
| Tapo test "still off" | `pip install --upgrade python-kasa`; verify IP, account creds |
| Soil sensor always 0 % | Power soil sensor from Pi 5V, NOT 3.3V |
| Float switch always reads "low" | Swap the two wires, or invert in `sensors.py` |
| `test_pi_health` 401 | `PI_TOKEN` mismatch between Pi and Mac |
| `test_pi_health` connection refused | Pi service not running: `sudo systemctl status walle-pi` |
| `test_claude` fails | Run `claude /login` again; subscription expired? |
| `claude -p` hangs forever | Cancel, check `~/.claude` config, try `claude doctor` |
| Brain agent won't load | `launchctl unload ~/Library/LaunchAgents/com.walle.brain.plist`, fix, reload |
| Dashboard not updating | Check `data/brain.stderr.log`; PAT scope must be `Contents: read & write` |
