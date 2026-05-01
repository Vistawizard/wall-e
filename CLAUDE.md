# Wall-e

An open-source, AI-controlled biodome where Claude autonomously grows a tomato plant from seed to harvest. Inspired by the Sol Biodome experiment by Martin DeVido (autoncorp.com/biodome). Named after WALL-E — the idea of an AI finding beauty in nurturing life.

## Project Vision

Wall-e gives Claude complete control over a physical growing environment. Claude reads sensor data and a live camera feed every cycle, reasons about what the plant needs, and controls devices accordingly — with no human intervention.

Fully open source: hardware specs, wiring diagrams, prompt design, memory architecture, and setup guide all public so anyone can replicate it.

## What Claude Controls

### Sensors (inputs)
- Air temperature
- Humidity
- CO2 level
- Soil moisture
- Leaf temperature delta
- Light intensity
- Camera image of the plant (visual assessment)

### Devices (outputs)
- Grow light (on/off)
- Heat mat (on/off)
- Circulation fan (on/off)
- Exhaust fan (on/off)
- Water pump (on/off)
- Humidifier (on/off)

## Key Design Decisions

- **Start from seed** — full lifecycle from germination to harvest, not a pre-grown plant
- **Camera included** — Claude visually assesses plant health, not just numbers
- **No nutrient/pH complexity** — keeping it focused and replicable for beginners
- **Two-layer memory** — short-term ReAct loop + periodic summarization to avoid context overload
- **Day counter + lifecycle stage** — Claude always told current experiment day and expected growth stage
- **Cycle interval** — every ~30 minutes Claude wakes up, reads sensors, sees camera, decides

## System Architecture

Two machines.

```
   Mac Studio (brain, always on)        Pi Zero 2 W (body)
   ─────────────────────────────       ─────────────────────────
   launchd, every 30 min ──HTTP──►     uvicorn HTTP service
     GET /state                          ──► sensors + camera
     `claude -p` (subscription)
     POST /actuate         ◄────────    ──► applies lamp/fan/pump
     append log + publish
     git push ──► GitHub Pages dashboard
```

No Anthropic API key. The brain shells out to `claude -p` (Claude Code in non-interactive mode) which authenticates via the user's local Claude Code subscription.

## Memory System

Each cycle must include:
- **Current readings** — all sensor values + camera image
- **Device status** — what is currently on/off
- **Experiment day** — days since planting + expected lifecycle stage
- **Historical summary** — compressed log of past significant events
- **Recent actions** — last 2-3 cycles of decisions and rationale

Every ~2 hours, a separate summarization call compresses the running log.

## What's Left to Plan / Build

- [x] Final hardware bill of materials — [BOM.md](BOM.md)
- [x] Wiring diagram — [WIRING.md](WIRING.md)
- [x] Python loop architecture — `src/`
- [x] Claude prompt design — `prompts/system.md`
- [x] Memory compression system — `src/memory.py`
- [x] Live dashboard — `docs/` (GitHub Pages)
- [x] Daily reflections from Wall-e — `src/poet.py`
- [x] Setup and deployment guide — [SETUP.md](SETUP.md)
- [x] Bring-up tooling — `scripts/test_*.py`, `scripts/calibrate_soil.py`
- [x] systemd unit + installer — `deploy/walle.service`, `deploy/install.sh`
- [ ] GitHub repo published (pending user)

## References

- Sol Biodome: https://autoncorp.com/biodome
- Verdant Autonomics replication: https://verdantautonomics.com
- Sol write-up: https://dri.es/claude-is-growing-a-tomato-plant
