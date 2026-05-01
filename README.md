# 🌱 Wall-e

**An open-source biodome where Claude grows a Tiny Tim cherry tomato from seed to harvest, with no human intervention.**

Live dashboard → [vistawizard.github.io/wall-e](https://vistawizard.github.io/wall-e)

Inspired by Martin DeVido's [Sol Biodome](https://autoncorp.com/biodome). Named after WALL·E — the idea of an AI finding beauty in nurturing life.

---

## What it does

Wall-e is split across two machines:

- A **Raspberry Pi Zero 2 W** is the body — it runs an HTTP service that exposes sensors and actuators (lamp, fan, water pump).
- A **Mac Studio** is the brain — every 30 minutes it fetches state from the Pi, asks Claude Code what to do (via your Claude subscription, **no API key needed**), and posts the decision back.

At the end of each day, Wall-e writes a short reflection summarizing what happened. The whole thing is published to GitHub Pages so anyone can follow along.

## Hardware (~226 € total)

- **Compute** — Raspberry Pi Zero 2 WH + 32GB microSD + Pi Camera v1.3 (5MP)
- **Sensors** — DHT22 (temp+humidity), BH1750 (light), ADS1115 (ADC), capacitive soil moisture, FLSW1 float switch (water level)
- **Actuators** — TP-Link Tapo P100 smart plug (lamp), FIT0910 5V pump, Sunon 40mm 5V fan, all switched via a 4-channel relay
- **Growing** — 30 W full-spectrum E27 LED lamp, Tiny Tim seeds, coco coir, 15 cm pot, cardboard box with foil interior

Full bill of materials with verified Paris/France links → [BOM.md](BOM.md)

## Architecture

```mermaid
flowchart LR
    subgraph Mac["🖥️ Mac Studio — brain (always on)"]
        brain["src/brain.py<br/>launchd · every 30 min"]
        watchdog["src/watchdog.py<br/>launchd · every 5 min"]
        claude["claude -p<br/>(subscription, no API key)"]
    end

    subgraph Pi["🥧 Pi Zero 2 W — body"]
        server["src/pi_server.py<br/>FastAPI · port 8080"]
        sensors["DHT22 · BH1750<br/>ADS1115 · soil · float"]
        actuators["pump · fan<br/>Tapo P100 lamp"]
    end

    subgraph Pub["🌐 Public surfaces"]
        pages["GitHub Pages<br/>dashboard"]
        discord["Discord #wall-e<br/>alerts + daily reflections"]
    end

    brain -- "GET /state" --> server
    server --- sensors
    brain -- "POST /actuate" --> server
    server --- actuators
    brain --> claude
    watchdog -- "GET /health" --> server
    brain -- "git push docs/" --> pages
    watchdog -- "outage → push docs/" --> pages
    brain -- "daily reflection" --> discord
    watchdog -- "outage / recovery" --> discord
```

The reasoning loop (each 30 min cycle):
1. Mac fetches state from Pi (sensor JSON + base64 photo)
2. Mac builds context (sensors + image + day count + last 3 cycles + long-term memory summary)
3. Mac shells out to `claude -p` (Claude Code subscription, no API key) → structured `Decision`
4. Mac posts decision to Pi → Pi applies it with safety interlocks (pump skipped if reservoir dry, 30 s cap)
5. Mac logs entry, publishes to dashboard, pushes to GitHub
6. Sleep 30 minutes (launchd handles this)

Memory is layered: every cycle appends to a local JSONL log; every 3 hours the log is summarized via `claude -p` into `data/memory_summary.md` so the prompt stays bounded.

A separate **watchdog** runs every 5 min, pings the Pi `/health`, attempts an SSH-based auto-restart on outage, and alerts via Discord + macOS notification. It also detects a stale brain (no cycle in >60 min) on the Mac side.

## Plant lifecycle

Tiny Tim grows from seed to first ripe tomato in ~3.5 months. See **[LIFECYCLE.md](LIFECYCLE.md)** for what Wall-e does at each phase and what (if anything) you need to do.

```
Day  0   plant the seed
0–7      🌑 germination       lamp off, tiny water pulses, fan off
7–21     🌱 seedling          14 h light, fan pulses for stem strength
21–45    🌿 vegetative        16 h light, regular watering, 30/60 fan
45–65    🌼 flowering         fan vibrates flowers — pollination is critical
65–85    🍅 fruiting          steady watering, watch for blossom-end rot
85+      🍅 ripening + harvest — pick when red
```

## Repo layout

```
wall-e/
├── BOM.md                       — bill of materials
├── WIRING.md                    — wire-by-wire pin diagram
├── SETUP.md                     — full setup guide (Pi + Mac)
├── prompts/system.md            — Claude's system prompt
├── src/
│   ├── pi_server.py             [Pi]   FastAPI HTTP service
│   ├── sensors.py               [Pi]   sensor reads (DHT22, BH1750, ADS1115, float)
│   ├── camera.py                [Pi]   picamera2 capture
│   ├── devices.py               [Pi]   pump/fan relays + Tapo plug
│   ├── brain.py                 [Mac]  cycle runner (replaces main.py)
│   ├── pi_client.py             [Mac]  HTTP client for the Pi
│   ├── claude_runner.py         [Mac]  subprocess wrapper around `claude -p`
│   ├── claude_loop.py           [Mac]  Decision schema + builds the cycle prompt
│   ├── memory.py                [Mac]  JSONL log + Claude-Code summarization
│   ├── poet.py                  [Mac]  daily reflections
│   ├── publish.py               [Mac]  git push to GitHub Pages
│   ├── watchdog.py              [Mac]  pings Pi /health, alerts on outage
│   └── config.py                       env + pin assignments
├── scripts/
│   ├── test_sensors.py          [Pi]
│   ├── test_pump.py             [Pi]
│   ├── test_fan.py              [Pi]
│   ├── test_camera.py           [Pi]
│   ├── test_tapo.py             [Pi]
│   ├── calibrate_soil.py        [Pi]
│   ├── test_claude.py           [Mac]
│   ├── test_pi_health.py        [Mac]
│   └── test_publish.py          [Mac]
├── deploy/
│   ├── walle-pi.service         [Pi]   systemd unit (HTTP service)
│   ├── install-pi.sh            [Pi]   one-shot installer
│   ├── com.walle.brain.plist    [Mac]  launchd agent (cycle every 30 min)
│   ├── com.walle.watchdog.plist [Mac]  launchd agent (health ping every 5 min)
│   └── install-mac.sh           [Mac]  installs both Mac agents
├── docs/                        — GitHub Pages site (the public dashboard)
├── requirements-pi.txt          — Pi-only deps
├── requirements-brain.txt       — Mac-only deps
└── data/                        — local state (gitignored)
```

## Quick start

1. **Buy parts** → [BOM.md](BOM.md)
2. **Wire it up** → [WIRING.md](WIRING.md)
3. **Set up the Pi + Mac** → [SETUP.md](SETUP.md)
4. **First day** (the choreographed unboxing → planting walkthrough) → [FIRST_DAY.md](FIRST_DAY.md)
5. **What happens next** (per-phase plant care over ~100 days) → [LIFECYCLE.md](LIFECYCLE.md)

## License

MIT — fork it, replicate it, improve it. If you grow your own Wall-e, send a pull request to add it to a "replicas" page.

## References

- Sol Biodome — https://autoncorp.com/biodome
- Verdant Autonomics replication — https://verdantautonomics.com
- Sol write-up — https://dri.es/claude-is-growing-a-tomato-plant
