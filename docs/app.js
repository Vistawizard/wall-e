// Wall-e dashboard — reads JSON data written by the Pi after each cycle.

const DATA_BASE = "data";
const STAGE_RANGES = {
  germination: ["#4a7c34", "Germination — keeping the seed warm and moist."],
  seedling: ["#5a8c3d", "Seedling — first true leaves, gentle light."],
  vegetative: ["#6a9c46", "Vegetative — building the body of the plant."],
  flowering: ["#9c7a46", "Flowering — vibrating flowers for pollen drop."],
  fruiting: ["#c97a3b", "Fruiting — feeding the developing tomatoes."],
  harvest: ["#c93b3b", "Harvest — fruit ready to pick."],
  "pre-planting": ["#888", "Pre-planting — waiting for the seed."],
};

async function loadJson(path) {
  const res = await fetch(`${DATA_BASE}/${path}?v=${Date.now()}`, { cache: "no-store" });
  if (!res.ok) return null;
  return res.json();
}

async function loadText(path) {
  const res = await fetch(`${DATA_BASE}/${path}?v=${Date.now()}`, { cache: "no-store" });
  if (!res.ok) return null;
  return res.text();
}

function fmt(value, suffix = "", digits = 1) {
  if (value === null || value === undefined) return "—";
  return `${Number(value).toFixed(digits)}${suffix}`;
}

function relativeTime(iso) {
  if (!iso) return "no data yet";
  const then = new Date(iso);
  const diff = (Date.now() - then.getTime()) / 1000;
  if (diff < 90) return `${Math.round(diff)}s ago`;
  if (diff < 3600) return `${Math.round(diff / 60)} min ago`;
  if (diff < 86400) return `${Math.round(diff / 3600)} h ago`;
  return then.toLocaleDateString();
}

function makeCard({ label, value, status, ok = true }) {
  const card = document.createElement("div");
  card.className = `card ${ok ? "ok" : "warn"}`;
  card.innerHTML = `
    <div class="label">${label}</div>
    <div class="value">${value}</div>
    ${status ? `<div class="status">${status}</div>` : ""}
  `;
  return card;
}

function renderSensors(latest) {
  const root = document.getElementById("sensor-cards");
  root.innerHTML = "";
  const s = latest.sensors || {};
  const cards = [
    { label: "Air temp", value: fmt(s.air_temp_c, "°C"), ok: s.air_temp_c >= 18 && s.air_temp_c <= 30 },
    { label: "Humidity", value: fmt(s.humidity_pct, "%"), ok: s.humidity_pct >= 40 && s.humidity_pct <= 90 },
    { label: "Light", value: fmt(s.light_lux, " lux", 0) },
    { label: "Soil moisture", value: fmt(s.soil_moisture_pct, "%"), ok: s.soil_moisture_pct >= 25 },
    {
      label: "Reservoir",
      value: s.water_level_ok === true ? "OK" : s.water_level_ok === false ? "LOW" : "?",
      ok: s.water_level_ok === true,
      status: s.water_level_ok === false ? "refill needed" : "",
    },
  ];
  cards.forEach((c) => root.appendChild(makeCard(c)));
}

function renderDevices(latest) {
  const root = document.getElementById("device-cards");
  root.innerHTML = "";
  const d = latest.decision || {};
  const cards = [
    { label: "Lamp", value: d.lamp_on ? "ON" : "off", ok: true },
    { label: "Fan", value: d.fan_on ? "ON" : "off", ok: true },
    {
      label: "Pump",
      value: d.pump_on_seconds > 0 ? `${d.pump_on_seconds.toFixed(1)}s` : "—",
      status: d.pump_on_seconds > 0 ? `${(d.pump_on_seconds * 25).toFixed(0)} mL` : "no water this cycle",
      ok: true,
    },
  ];
  cards.forEach((c) => root.appendChild(makeCard(c)));
}

function renderHeader(latest) {
  if (!latest) return;
  document.getElementById("day-counter").textContent = `Day ${latest.day ?? "—"}`;
  const stageInfo = STAGE_RANGES[latest.stage] || ["#888", latest.stage || "unknown"];
  document.getElementById("stage-label").textContent = stageInfo[1];
  document.getElementById("last-update").textContent = `updated ${relativeTime(latest.timestamp)}`;
}

function renderAssessment(latest) {
  const text = latest?.decision?.assessment || "(no assessment yet)";
  document.getElementById("assessment-text").textContent = text;
}

function makeChart(canvasId, label, color, points) {
  const ctx = document.getElementById(canvasId).getContext("2d");
  return new Chart(ctx, {
    type: "line",
    data: {
      labels: points.map((p) => new Date(p.t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })),
      datasets: [
        {
          label,
          data: points.map((p) => p.v),
          borderColor: color,
          backgroundColor: color + "22",
          tension: 0.3,
          spanGaps: true,
          pointRadius: 0,
          fill: true,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: true, position: "top" } },
      scales: { y: { beginAtZero: false } },
    },
  });
}

function renderCharts(recent) {
  if (!recent || !Array.isArray(recent) || recent.length === 0) return;
  const series = (key) =>
    recent
      .map((c) => ({ t: c.timestamp, v: c.sensors?.[key] }))
      .filter((p) => p.v !== null && p.v !== undefined);

  makeChart("chart-temp", "Temp (°C)", "#c97a3b", series("air_temp_c"));
  makeChart("chart-humid", "Humidity (%)", "#4a7ca8", series("humidity_pct"));
  makeChart("chart-light", "Light (lux)", "#c9a93b", series("light_lux"));
  makeChart("chart-soil", "Soil moisture (%)", "#4a7c34", series("soil_moisture_pct"));
}

function renderPoems(poems) {
  const root = document.getElementById("poems-list");
  root.innerHTML = "";
  if (!poems || poems.length === 0) {
    root.innerHTML = '<p class="muted">No daily messages yet — Wall-e writes one at the end of each day.</p>';
    return;
  }
  poems
    .slice()
    .sort((a, b) => b.date.localeCompare(a.date))
    .forEach((p) => {
      const el = document.createElement("article");
      el.className = "poem";
      el.innerHTML = `
        <h3>${p.date} · day ${p.day ?? "?"} · ${p.stage ?? ""}</h3>
        <div class="body">${marked.parse(p.body)}</div>
      `;
      root.appendChild(el);
    });
}

function renderGallery(images) {
  const root = document.getElementById("gallery-grid");
  root.innerHTML = "";
  if (!images || images.length === 0) {
    root.innerHTML = '<p class="muted">No snapshots yet.</p>';
    return;
  }
  images
    .slice()
    .sort((a, b) => b.localeCompare(a))
    .slice(0, 24)
    .forEach((name) => {
      const figure = document.createElement("figure");
      figure.innerHTML = `
        <img src="data/images/${name}" alt="snapshot ${name}" loading="lazy" />
        <figcaption>${name.replace(".jpg", "")}</figcaption>
      `;
      root.appendChild(figure);
    });
}

function renderHealth(health) {
  const banner = document.getElementById("offline-banner");
  const label = banner?.querySelector("strong");
  const detail = document.getElementById("offline-detail");
  if (!banner) return;

  if (health && health.status === "offline") {
    label.textContent = "Wall-e is offline";
    const since = health.last_ok_at
      ? `last seen ${relativeTime(health.last_ok_at)}`
      : "never seen";
    detail.textContent = `· ${since}`;
    banner.hidden = false;
    return;
  }
  if (health && health.brain_stale) {
    label.textContent = "Wall-e brain isn't cycling";
    detail.textContent = "· checking — last cycle is stale";
    banner.hidden = false;
    return;
  }
  banner.hidden = true;
}

async function main() {
  const [latest, recent, manifest, health] = await Promise.all([
    loadJson("latest.json"),
    loadJson("recent.json"),
    loadJson("manifest.json"),
    loadJson("health.json"),
  ]);

  renderHealth(health);

  if (latest) {
    renderHeader(latest);
    renderSensors(latest);
    renderDevices(latest);
    renderAssessment(latest);
  }
  if (recent) renderCharts(recent);
  if (manifest) {
    renderGallery(manifest.images || []);
    const poems = await Promise.all(
      (manifest.poems || []).map(async (date) => {
        const body = await loadText(`poems/${date}.md`);
        return body ? { date, body, day: null, stage: null } : null;
      }),
    );
    renderPoems(poems.filter(Boolean));
  }

  // Cache-bust the hero image
  const hero = document.getElementById("hero-image");
  hero.src = `data/images/latest.jpg?v=${Date.now()}`;
}

main();
// Auto-refresh every 5 minutes
setInterval(main, 5 * 60 * 1000);
