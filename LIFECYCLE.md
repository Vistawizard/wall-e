# Wall-e — plant lifecycle

What happens to the Tiny Tim plant over ~100 days, what Wall-e does autonomously at each phase, and what you (the human) need to do.

## Timeline at a glance

```
Day  0 ─┬─ planting day                       (you plant, set PLANTING_DATE)
        │
Day  0–7  germination                          🌑 dark, warm, humid
        │   • lamp off
        │   • tiny water pulses
        │   • fan off
        │
Day  7–21 seedling                             🌱 cotyledons → true leaves
        │   • lamp 14h on / 10h off
        │   • watering picks up
        │   • brief fan pulses for stem strength
        │
Day 21–45 vegetative                           🌿 leaves and stems fill out
        │   • lamp 16h on / 8h off
        │   • regular watering
        │   • fan 30 min on / 60 min off (lights on)
        │
Day 45–65 flowering                            🌼 yellow 5-petal flowers
        │   • fan pulses every cycle while lights are on
        │     (vibration releases pollen — Tiny Tim is self-pollinating)
        │
Day 65–85 fruiting                             🍅 green tomatoes form and swell
        │
Day 85+   ripening + harvest                  🍅 green → yellow → orange → red
            • you pick when red
            • plant keeps producing for weeks
```

Tiny Tim is a **determinate dwarf cultivar**: ~20–30 cm tall, ~30–50 g of fruit per plant, lifecycle ~3.5 months from seed to first harvest under good conditions. Indoor-grown in a small biodome will run a bit slower than outdoor in summer.

## Per-phase responsibilities

Each phase below shows: what the plant looks like, environmental targets, what Wall-e changes about its behavior, and what (if anything) you need to physically do.

### 🌑 Germination — days 0 to 7

**The plant**: nothing visible above the soil for 4–7 days. Below: the seed coat splits, the root pushes down, the embryonic stem (`hypocotyl`) curls upward with the two seed leaves (`cotyledons`) at the tip. Sometime between day 4 and day 7 the cotyledons break the surface.

**Targets**: dark, warm, very humid soil.
- Air temp: **22–28 °C**
- Humidity: **70–90 %** at soil level
- Light: **off** (tomato seeds germinate best in the dark)
- Soil moisture: lightly damp, never soaked

**Wall-e's behavior**:
- **Lamp**: off the whole phase
- **Pump**: 1–2 second pulses (≈ 25–50 mL) once every 2–3 days to keep the Jiffy pellet damp
- **Fan**: off — we want trapped humidity around the seed
- **Camera**: visual monitoring (will eventually see the cotyledons emerge — that's a milestone Claude will note)

**What you do**:
- (optional but recommended) lay a clear plastic wrap or upturned glass over the pot for the first 5 days to lock in humidity
- check that the soil moisture sensor is reading something (~40–60 % at this point)
- **don't water by hand** — let Wall-e dose; the pellet shouldn't be wet
- if nothing has come up by day 8–10, the seed may have failed; plant a new one (you have ~250 in the packet)

**On the dashboard**: status reads `Germination · day X — keeping warm and damp`. The hero image is mostly soil.

---

### 🌱 Seedling — days 7 to 21

**The plant**: cotyledons fully extended (look like rounded oval leaves). Around day 10–14, the first **true leaves** emerge between the cotyledons — these look like miniature tomato leaves with that characteristic serrated, compound shape. The stem is fragile and the plant is ~2–5 cm tall.

**Targets**: ramping up light + airflow.
- Air temp: **20–26 °C**
- Humidity: **60–80 %**
- Light: **14 hours on / 10 hours off** (Wall-e schedules this around your local day cycle)
- Soil moisture: **40–60 %** — let it drop into the 30s before watering

**Wall-e's behavior**:
- **Lamp**: 14 h photoperiod. Wall-e learns the right time of day to flip it from your light sensor's daily curve.
- **Pump**: ≈ 50–100 mL (2–4 s) when soil moisture drops below 40 %
- **Fan**: short pulses (~5 min on / 50 min off) during the lamp-on phase. Mild airflow strengthens the stem by causing micro-strain — leggy stretching is the #1 seedling problem.
- **Camera**: tracking colour and stretch. Pale + leggy = not enough light, will note in `assessment`.

**What you do**:
- **remove the humidity dome / wrap** if you used one (around day 10) — too much humidity now invites mold
- if multiple seeds germinated in one pellet, pinch off all but the strongest at soil level (don't pull — you'll disturb roots)
- **don't fertilize yet** — the cotyledons feed the plant for 2–3 weeks

**On the dashboard**: status reads `Seedling · day X — first true leaves`. Wall-e starts noting growth landmarks in the daily reflection (cotyledons opened, first true leaves visible, etc.).

---

### 🌿 Vegetative — days 21 to 45

**The plant**: rapid growth. Multiple sets of true leaves, branches start forming, stem thickens. By the end of this phase the plant is ~10–20 cm tall and bushy. Tiny Tim never gets big — if yours is hitting 25 cm with no flowers, that's still on track.

**Targets**: full lighting, drier soil cycles, more airflow.
- Air temp: **20–26 °C** (cooler at night helps)
- Humidity: **50–70 %**
- Light: **16 h on / 8 h off**
- Soil moisture: let it drop to **25–30 %** between waterings

**Wall-e's behavior**:
- **Lamp**: 16 h photoperiod
- **Pump**: 100–150 mL (4–6 s) when soil drops below 30 %, roughly every 2 days
- **Fan**: 30 min on / 60 min off during the lamp-on hours; off at night
- **Memory**: by now the running summary in `data/memory_summary.md` is thick with growth notes. Claude tunes its watering cadence based on observed evaporation rates.

**What you do**:
- if the plant leans hard, gently stake it with a chopstick or skewer + soft tie
- inspect leaves for pests (aphids, fungus gnats) — closed cardboard box minimizes risk but isn't airtight
- top up the reservoir when the float switch trips (you'll get a Discord ping + a banner on the dashboard)

**On the dashboard**: line charts start to tell a story — temperature stable, soil moisture sawtooth pattern (water → dry → water), light hours steady at 16. Daily reflections become richer ("the plant added another set of leaves; it leans slightly toward the camera, which is the brightest spot").

---

### 🌼 Flowering — days 45 to 65

**The plant**: small clusters of yellow 5-petal flowers form at the leaf joints. This is the make-or-break phase: each flower needs to be **pollinated** within a few days or it drops without setting fruit.

**Targets**: pollination success.
- Air temp: **18–25 °C** — cooler nights help fruit set
- Humidity: **50–65 %** — too humid means pollen sticks instead of releasing
- Light: **16 h on**
- Critical: **air movement during flower hours**

**Wall-e's behavior**:
- **Fan**: pulses on for 1–2 minutes every cycle while the lamp is on. Tomato flowers are self-pollinating but require vibration to drop pollen onto the stigma. Without movement, indoor tomatoes fail to set fruit. The fan is doing what bees and wind do outdoors.
- **Pump**: keep watering steady — drought stress now causes flower drop
- **Camera + Claude**: counts visible flowers in the daily reflection, watches for any falling off

**What you do**:
- **optional but helpful**: once a day, gently flick the flower clusters with a finger or a soft brush. Wall-e's fan handles most of it but a daily nudge boosts fruit set.
- if you see tiny green nubs forming behind a flower, that's a pollinated flower starting to fruit — milestone moment

**On the dashboard**: status reads `Flowering · day X — N flowers visible`. Daily reflection notes pollination attempts.

---

### 🍅 Fruiting — days 65 to 85

**The plant**: green cherry-tomato-sized fruits hanging from where the flowers were. They start the size of a peppercorn and grow to ~1.5 cm.

**Targets**: steady support, no surprises.
- Air temp: **20–25 °C**
- Humidity: **50–65 %**
- Light: **16 h on**
- Soil: never fully dry (drought = blossom-end rot)

**Wall-e's behavior**:
- **Pump**: 150–200 mL on a regular schedule (less reactive, more on a clock)
- **Fan**: 30 min/hour during light hours
- **Claude watches**: fruit count over time, any black spots on the bottom of fruits (= blossom-end rot, calcium deficiency)

**What you do**:
- if you see blossom-end rot (sunken black patches on the fruit bottom), the cause is uneven watering. It's mostly a one-fruit-at-a-time problem; pluck affected fruits and Wall-e's steadier watering schedule should fix it
- top up the reservoir as needed

**On the dashboard**: status reads `Fruiting · day X — N fruits forming`. Daily reflection celebrates milestones: first fruit, first golf-ball-sized fruit.

---

### 🍅 Ripening + harvest — day 85 onward

**The plant**: green tomatoes turn yellow → orange → red over ~10–14 days each. New flowers may continue forming higher up; Tiny Tim is determinate, so growth eventually stops but fruiting continues for weeks.

**Targets**: concentrate sugars.
- Air temp: 20–25 °C (a few degrees cooler at night brings out flavor)
- Light: 14–16 h
- Watering: slightly reduced — the plant is mostly fruit-finishing now

**Wall-e's behavior**:
- **Pump**: ~100 mL when soil drops below ~30 % (slightly drier regimen)
- Otherwise: same as fruiting

**What you do**:
- **HARVEST!** Pick when the tomato is fully red and gives slightly when squeezed. Twist gently or snip with scissors at the stem.
- After picking, leave on the counter (not the fridge) for 1–2 days for peak flavor.
- Wall-e keeps running the rest of the plant — there will be another wave of fruit.

**On the dashboard**: the assessment text turns proud. The daily reflection might say: *"The first fruit went red overnight. I'm bringing the lamp down by 30 minutes to push the rest along."*

---

## What Wall-e never decides without you

There are decisions Wall-e is deliberately not in charge of:
- **Replanting** — if a seed fails, you plant a new one
- **Pruning suckers** — Tiny Tim is determinate so this barely matters, but if it does it's your call
- **Nutrient supplementation** — coco coir is inert; the plant lives off the seed for ~3 weeks then runs on stored seed energy + whatever's in the water. For a single Tiny Tim that's enough; if you want to add a drop of liquid tomato fertilizer once flowering starts, that's your call (not part of v1 build)
- **Pest treatment** — closed-box environment makes pests rare, but if they happen you handle it
- **Final harvest** — picking the fruit is the moment the experiment becomes a snack
