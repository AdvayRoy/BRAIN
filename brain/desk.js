"use strict";
const $ = (id) => document.getElementById(id);
const el = (parent, tag, text = "", cls = "") => {
  const n = document.createElement(tag);
  n.textContent = text;
  if (cls) n.className = cls;
  parent.append(n);
  return n;
};
function button(parent, text, fn, cls = "") {
  const b = el(parent, "button", text, cls);
  b.type = "button";
  b.onclick = fn;
  return b;
}
const pressed = (b, v) => b.setAttribute("aria-pressed", String(v));
const label = (v) => v.replace(/-/g, " ").replace(/^./, (c) => c.toUpperCase());
const idOf = (v) => v.split("/").pop();
const pct = (v) => (100 * v).toFixed(1) + "%";
function options(s, items, initial = "") {
  s.replaceChildren();
  for (const entry of items) {
    const [v, l] = Array.isArray(entry) ? entry : [entry, label(entry)];
    s.add(new Option(l, String(v)));
  }
  if ([...s.options].some((o) => o.value === String(initial))) s.value = String(initial);
}
let data = JSON.parse($("report").textContent),
  records,
  byId,
  task,
  selected,
  region = "",
  tab = "map",
  timer,
  flash;
let scale = 1,
  tx = 0,
  ty = 0,
  drag = null,
  moved = false;
const key = location.hash.slice(1) || history.state?.key;
if (data.live) history.replaceState({ key }, "", location.pathname);
const colors = {
  visual: "#eab88b",
  taste: "#deb69e",
  language: "#b3b7df",
  engineering: "#a3cce7",
  experience: "#94c7ba",
  strategy: "#cabf96",
  ambition: "#d1a6ca",
  project: "#efefee",
  executive: "#bec6cf",
  review: "#999",
};
const names = {
  visual: "Visual",
  taste: "Taste",
  language: "Language",
  engineering: "Engineering",
  experience: "Experience",
  strategy: "Strategy",
  ambition: "Ambition",
  project: "Projects",
  executive: "Executive",
  review: "Review",
};
function toast(t) {
  clearTimeout(flash);
  $("toast").hidden = false;
  $("toast").textContent = t;
  flash = setTimeout(() => ($("toast").hidden = true), 3000);
}
async function request(route, body) {
  const res = await fetch("/" + route, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Vault": key },
    body: JSON.stringify(body),
  });
  const result = await res.json();
  if (!res.ok) throw Error(result.error || "Request declined.");
  return result;
}
function load(report, pick = 0) {
  data = report;
  records = data.records;
  byId = new Map(records.map((r) => [r.ref.id, r]));
  const cfg = data.instance;
  $("create").textContent = data.branch ? "＋ New record" : "Agent setup";
  $("create").onclick = data.branch ? () => edit() : () => go("setup");
  $("recall").textContent = data.live ? "New task ↗" : "Run a task ↗";
  $("name").textContent = cfg?.name || "Repository";
  document.title = $("name").textContent + " · Crossgrain";
  $("edition").textContent = cfg
    ? cfg.edition + " / " + (cfg.policy === "synthetic" ? "Example" : "Vault")
    : "Distribution";
  $("origin").replaceChildren();
  el($("origin"), "div", data.branch || (data.live ? "Local · Read only" : "Offline snapshot"));
  el(
    $("origin"),
    "div",
    data.head === "working-tree" ? "Uncommitted edits" : "Git  /  " + data.head.slice(0, 10),
    "mono",
  );
  options(
    $("kind"),
    [["", "All types"], ...new Set(records.map((r) => r.kind).sort())],
    $("kind").value,
  );
  options(
    $("stimulus"),
    [...data.tasks.map((t, i) => [i, t.task]), [-1, "All connections"]],
    data.tasks.length ? pick : -1,
  );
  setTask();
}
function clearFilters() {
  region = "";
  $("search").value = "";
  $("kind").value = "";
  $("life").value = "";
}
function setTask() {
  pause();
  clearFilters();
  task = data.tasks[Number($("stimulus").value)];
  selected =
    task?.working_memory[0]?.record.ref.id ||
    records.find((r) => r.kind === "project")?.ref.id ||
    records[0]?.ref.id;
  $("round").value = "7";
  resetZoom();
  render();
}
function go(key) {
  pause();
  tab = key;
  clearFilters();
  render();
}
function focusRecord(id) {
  selected = id;
  render();
  $("inspector").scrollTop = 0;
  if (matchMedia("(max-width:760px)").matches) $("detail").scrollIntoView({ block: "start" });
}
function openRecord(id) {
  selected = id;
  go("vault");
  $("vault").querySelector("[aria-pressed=true]")?.scrollIntoView({ block: "nearest" });
}
function visibleRecords() {
  if (tab === "map" && task && !task.trace)
    return task.working_memory.map((w) => byId.get(idOf(w.node)));
  if (tab === "map" && task?.trace) return task.trace.nodes.map((n) => byId.get(idOf(n.id)));
  if (tab === "identities")
    return records.filter((r) => ["visual-identity", "writing-style", "identity"].includes(r.kind));
  return records;
}
function matches(r) {
  const search = [
    r.ref.id,
    r.title,
    r.body,
    r.kind,
    r.provenance.actor,
    r.provenance.source,
    r.project_id,
    ...r.applies_to,
    ...Object.values(r.attributes || {}),
    ...r.palette,
  ]
    .join(" ")
    .toLowerCase();
  return (
    (!region || region === r.region) &&
    (!$("kind").value || $("kind").value === r.kind) &&
    (!$("life").value || $("life").value === r.lifecycle) &&
    $("search")
      .value.trim()
      .toLowerCase()
      .split(/\s+/)
      .every((t) => search.includes(t))
  );
}
function render() {
  const source = visibleRecords(),
    rows = source.filter(matches);
  document.querySelectorAll("[data-tab]").forEach((b) => {
    pressed(b, b.dataset.tab === tab);
    $(b.dataset.tab).hidden = b.dataset.tab !== tab;
  });
  $("filters").hidden = tab === "setup";
  $("search").hidden = tab === "setup";
  if (!rows.some((r) => r.ref.id === selected)) selected = rows[0]?.ref.id;
  const list = $("regions");
  list.replaceChildren();
  for (const [id, name] of [["", "All records"], ...Object.entries(names)]) {
    const count = source.filter((r) => !id || r.region === id).length;
    if (id && !count) continue;
    const b = button(list, "", () => {
      region = id;
      render();
    });
    pressed(b, region === id);
    const dot = el(b, "span", "", "dot");
    dot.style.color = colors[id] || "#eee";
    if (id) dot.style.background = colors[id];
    el(b, "span", name);
    el(b, "span", String(count), "mono");
  }
  $("rank").replaceChildren();
  $("detail").replaceChildren();
  if (tab === "setup") {
    setup();
    return;
  }
  if (tab === "map") {
    draw(rows);
    ranking(rows);
  } else if (tab === "history") activity(rows);
  else browse(rows);
  if (selected) detail(byId.get(selected));
  else
    el(
      $("detail"),
      "p",
      records.length
        ? "No records match these filters."
        : "Start with one project, preference or working rule.",
    );
}
function svg(tag, attrs, parent, text) {
  const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text) n.textContent = text;
  parent.append(n);
  return n;
}
const polar = (angle, r) => [380 + r * Math.cos(angle), 310 + r * Math.sin(angle)];
const massAt = (trace, i) => [trace.seed, ...trace.rounds, trace.stationary][i];
function draw(rows) {
  const root = $("network"),
    trace = task?.trace,
    phase = +$("round").value;
  const replay = !!trace?.rounds.length;
  const ids = new Set(rows.map((r) => r.ref.id));
  const edges = (
    trace
      ? trace.edges.map((e) => ({ ...e, from: idOf(e.from), to: idOf(e.to) }))
      : rows.flatMap((r) =>
          r.links.map((l) => ({ from: r.ref.id, to: l.target, relation: l.relation, weight: l.weight })),
        )
  ).filter((e) => ids.has(e.from) && ids.has(e.to));
  const index = new Map(trace?.nodes.map((n, i) => [idOf(n.id), i]));
  const mass = (id) => (replay ? massAt(trace, phase)[index.get(id)] : 0);
  $("mode").textContent = task ? (replay ? "Associative recall" : "Task results") : "Knowledge map";
  $("stats").replaceChildren();
  for (const text of [
    task?.use_case && label(task.use_case),
    rows.length + " records",
    edges.length + (trace ? " directed arcs" : " links"),
    ...(task?.assessment.flags || []).map(label),
  ])
    if (text) el($("stats"), "span", text);
  $("timeline").hidden = !replay;
  $("phase").textContent = [
    "Cue",
    "Round 1",
    "Round 2",
    "Round 3",
    "Round 4",
    "Round 5",
    "Round 6",
    "Stationary",
  ][phase];
  root.replaceChildren();
  $("tooltip").hidden = true;
  $("empty").hidden = !!rows.length;
  $("empty").textContent = records.length
    ? "No matching records. Clear your filters."
    : "Your map starts with a record. Open Setup for a guided start.";
  if (!rows.length) return;
  const g = svg("g", { id: "pan" }, root);
  transform();
  const defs = svg("defs", {}, root),
    halo = svg("radialGradient", { id: "halo" }, defs);
  for (const [offset, opacity] of [
    [0, 0.6],
    [0.38, 0.2],
    [1, 0],
  ])
    svg("stop", { offset, "stop-color": "#ff6435", "stop-opacity": opacity }, halo);
  const ring = (r, color, width, dash) =>
    svg(
      "circle",
      {
        cx: 380,
        cy: 310,
        r,
        stroke: color,
        "stroke-width": width,
        fill: "none",
        "stroke-dasharray": dash || "none",
      },
      g,
    );
  for (const r of [68, 126, 184, 243]) ring(r, "#303236", 0.8, r === 243 ? "" : "2 5");
  let ticks = "";
  for (let i = 0; i < 180; i++) {
    const a = (i * Math.PI) / 90;
    ticks += "M" + polar(a, 248) + "L" + polar(a, i % 5 === 0 ? 256 : 251);
  }
  svg("path", { d: ticks, fill: "none", stroke: "#4a4c50", "stroke-width": 1 }, g);
  const groups = Object.keys(names)
    .map((k) => [k, rows.filter((r) => r.region === k)])
    .filter(([, m]) => m.length);
  const points = new Map(),
    step = (Math.PI * 2) / groups.length;
  groups.forEach(([k, m], i) => {
    const a = -Math.PI / 2 + step * i;
    const [x, y] = polar(a, 281);
    const offset = Math.sin(a) > -0.8 && Math.sin(a) < 0.8 ? Math.sign(Math.cos(a)) * 16 : 0;
    svg(
      "text",
      { x: x + offset, y: y + 4, "text-anchor": "middle", fill: colors[k] },
      g,
      names[k].toUpperCase(),
    );
    const gap = Math.min(step * 0.32, 0.27),
      start = polar(a - gap, 243),
      end = polar(a + gap, 243);
    svg(
      "path",
      {
        d: "M" + start + "A243 243 0 0 1 " + end,
        stroke: colors[k],
        opacity: 0.72,
        "stroke-width": 2,
        fill: "none",
      },
      g,
    );
    const layers = Math.ceil(Math.sqrt(m.length));
    m.forEach((r, j) => {
      const layer = Math.floor(Math.sqrt(j)),
        size = Math.min(2 * layer + 1, m.length - layer * layer);
      const theta = a + ((j - layer * layer + 0.5) / size - 0.5) * Math.min(step * 0.85, 1.25);
      const radius = layers === 1 ? 156 : 84 + (layer / (layers - 1)) * 128;
      points.set(r.ref.id, polar(theta, radius));
    });
  });
  const path = (task?.working_memory.find((w) => idOf(w.node) === selected)?.path || []).map(idOf);
  const arcs = svg("g", { fill: "none" }, g);
  for (const e of edges.sort((a, b) => (a.flow || 0) - (b.flow || 0))) {
    const [x, y] = points.get(e.from),
      [u, v] = points.get(e.to);
    const chosen = e.from === selected || e.to === selected;
    const route = path.some((id, i) => id === e.from && path[i + 1] === e.to);
    const flow =
      replay && phase
        ? trace.damping * massAt(trace, phase === 7 ? 7 : phase - 1)[index.get(e.from)] * e.p
        : 0;
    const hot = flow > 0.0001,
      active = hot || (!task && chosen);
    const cx = (x + u) * 0.34 + 380 * 0.32 + (v - y) * 0.13,
      cy = (y + v) * 0.34 + 310 * 0.32 - (u - x) * 0.13;
    const line = svg(
      "path",
      {
        d: "M" + x + " " + y + " Q " + cx + " " + cy + " " + u + " " + v,
        stroke: active ? (route ? "#fff1df" : "#ff784b") : "#aebac4",
        "stroke-width": active ? 1 + Math.sqrt(flow) * 10 : chosen ? 1.45 : 0.95,
        opacity: active
          ? chosen || route
            ? 0.98
            : Math.min(0.84, 0.3 + Math.sqrt(flow) * 3)
          : e.weight
            ? chosen
              ? 0.73
              : 0.31
            : 0.1,
        "stroke-dasharray": e.weight ? "none" : "3 6",
      },
      arcs,
    );
    svg(
      "title",
      {},
      line,
      byId.get(e.from).title +
        " → " +
        byId.get(e.to).title +
        " · " +
        e.relation +
        " · " +
        e.weight.toFixed(3),
    );
    if (chosen || route) {
      const t = 0.65,
        b = 1 - t,
        px = b * b * x + 2 * t * b * cx + t * t * u,
        py = b * b * y + 2 * t * b * cy + t * t * v;
      const angle =
        (Math.atan2(b * (cy - y) + t * (v - cy), b * (cx - x) + t * (u - cx)) * 180) / Math.PI;
      svg(
        "path",
        {
          d: "M-4 -3L2 0L-4 3",
          stroke: active ? "#ffebdb" : "#aaa",
          transform: "translate(" + px + " " + py + ") rotate(" + angle + ")",
        },
        arcs,
      );
    }
  }
  for (const r of rows) {
    const id = r.ref.id,
      [x, y] = points.get(id),
      m = mass(id),
      on = id === selected;
    const radius = (rows.length > 80 ? 3 : 5) + Math.sqrt(m) * 18;
    const n = svg(
      "g",
      {
        class: "node",
        tabindex: 0,
        role: "button",
        "aria-label": r.title,
        "data-id": id,
        "aria-pressed": on,
        transform: "translate(" + x + " " + y + ")",
      },
      g,
    );
    if (m > 0.0001) svg("circle", { r: radius * 3.8, fill: "url(#halo)", "pointer-events": "none" }, n);
    svg("circle", { r: Math.max(12, radius + 4), fill: "transparent" }, n);
    if (on) svg("circle", { r: radius + 7, fill: "none", stroke: "#fff", "stroke-width": 1.5 }, n);
    svg(
      "circle",
      {
        r: radius,
        fill: m > 0.0001 ? "#ff7644" : colors[r.region],
        stroke: m > 0.0001 ? "#ffc6a7" : "#121315",
        "stroke-width": 1.6,
      },
      n,
    );
    n.onclick = () => {
      if (!moved) focusRecord(id);
    };
    n.onkeydown = (e) => {
      if (["Enter", " "].includes(e.key)) {
        e.preventDefault();
        focusRecord(id);
        [...root.querySelectorAll(".node")].find((x) => x.dataset.id === id)?.focus();
      }
    };
    n.onmouseenter = n.onfocus = () => {
      const t = $("tooltip"),
        s = $("stage").getBoundingClientRect(),
        box = n.getBoundingClientRect();
      t.textContent = r.title + (replay ? "  ·  " + pct(m) : "");
      t.hidden = false;
      t.style.left = Math.max(2, Math.min(s.width - t.offsetWidth - 2, box.left - s.left + 10)) + "px";
      t.style.top = Math.max(0, box.top - s.top - t.offsetHeight) + "px";
    };
    n.onmouseleave = n.onblur = () => ($("tooltip").hidden = true);
  }
}
function transform() {
  $("pan")?.setAttribute(
    "transform",
    "translate(" + (380 + tx) + " " + (310 + ty) + ") scale(" + scale + ") translate(-380 -310)",
  );
}
function resetZoom() {
  scale = 1;
  tx = ty = 0;
  transform();
}
function zoom(v) {
  scale = Math.max(0.65, Math.min(4, scale * v));
  transform();
}
const z = $("zoom").children;
z[0].onclick = () => zoom(1.24);
z[1].onclick = () => zoom(0.81);
z[2].onclick = resetZoom;
const net = $("network");
net.onpointerdown = (e) => {
  moved = false;
  drag = [e.clientX, e.clientY, tx, ty];
};
net.onpointermove = (e) => {
  if (!drag) return;
  const x = e.clientX - drag[0],
    y = e.clientY - drag[1],
    k = net.getScreenCTM().a;
  if (Math.hypot(x, y) > 5) {
    moved = true;
    net.setPointerCapture(e.pointerId);
    tx = drag[2] + x / k;
    ty = drag[3] + y / k;
    transform();
  }
};
net.onpointercancel = net.onpointerup = () => (drag = null);
function pause() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "▶ Replay";
}
function phase(i) {
  $("round").value = i;
  draw(visibleRecords().filter(matches));
}
$("play").onclick = () => {
  if (timer) {
    pause();
    return;
  }
  if (+$("round").value === 7) phase(0);
  $("play").textContent = "Ⅱ Pause";
  timer = setInterval(() => {
    phase(+$("round").value + 1);
    if (+$("round").value === 7) pause();
  }, 720);
};
$("round").oninput = () => {
  pause();
  phase(+$("round").value);
};
$("stimulus").onchange = setTask;
function ranking(rows) {
  const pane = $("rank"),
    row = el(pane, "div", "", "row");
  el(row, "small", task ? "Working memory" : "Knowledge map");
  if (!task) {
    el(pane, "p", "Select a point to explore its connections.");
    return;
  }
  button(row, "Agent brief ↗", () => showText("Task context", task.brief), "outline");
  for (const [i, w] of task.working_memory.entries()) {
    const id = idOf(w.node);
    if (!rows.includes(byId.get(id))) continue;
    const b = button(pane, "", () => focusRecord(id), "hit");
    pressed(b, selected === id);
    el(b, "span", String(i + 1).padStart(2, "0"), "mono");
    el(b, "span", w.record.title);
    el(b, "span", pct(w.score), "mono");
    el(b, "i").style.width = pct(w.score);
  }
  if (!task.working_memory.length) el(pane, "p", "No matching cue. Try another task.");
}
function swatches(p, r) {
  if (!r.palette.length) return;
  const bar = el(p, "div", "", "swatches");
  for (const color of r.palette) {
    const s = el(bar, "span");
    s.style.backgroundColor = color;
    s.title = color;
  }
  el(p, "div", r.palette.join("  ·  "), "mono");
}
function detail(r) {
  const p = $("detail"),
    row = el(p, "div", "", "row"),
    id = r.ref.id;
  el(row, "small", label(r.kind) + "  /  r" + r.revision, "accent");
  if (tab === "map" || tab === "history") button(row, "Open record ↗", () => openRecord(id), "outline");
  el(p, "h2", r.title);
  swatches(p, r);
  el(p, "p", r.body);
  if (r.state)
    el(p, "p", label(r.state.stage) + " · " + r.state.summary + "\n" + (r.state.next_action || ""));
  const w = tab === "map" && task?.working_memory.find((x) => idOf(x.node) === id);
  if (w) {
    el(p, "small", "Retrieval path");
    el(p, "div", w.path.map((v) => byId.get(idOf(v)).title).join(" → "));
    el(p, "div", "Cue " + pct(w.seed) + "   /   Final " + pct(w.score), "mono");
    if (Object.keys(w.gates).length)
      el(
        p,
        "div",
        Object.entries(w.gates)
          .map(([k, v]) => k + " × " + v.toFixed(2))
          .join(" · "),
        "mono",
      );
  }
  const dl = el(p, "dl");
  for (const [k, v] of Object.entries({
    Basis: r.basis,
    State: r.lifecycle,
    Status: r.task_status,
    Applies: r.applies_to.join(", "),
    Project: r.project_id,
    Actor: r.provenance.actor,
    Source: r.provenance.source,
    Recorded: r.provenance.recorded_at.slice(0, 10),
    File: "knowledge/" + id + ".md",
    Reason: r.review_reason,
    ...r.attributes,
  })) {
    if (v) {
      el(dl, "dt", k);
      el(dl, "dd", v);
    }
  }
  for (const group of data.conflicts)
    if (group.claims.some((c) => c.ref.id === id))
      el(p, "p", "Conflict · " + group.claims.map((c) => c.ref.id).join(" / "), "accent");
  if (r.signal)
    el(
      p,
      "p",
      r.signal.origin + " → " + r.signal.target + " · " + r.signal.outcome + " / " + r.signal.use_case,
    );
  if (data.branch && tab !== "map" && r.lifecycle !== "evidence") {
    const bar = el(p, "div", "", "row");
    button(bar, "Edit or link", () => edit(r), "outline");
    button(bar, r.lifecycle === "archived" ? "Restore" : "Archive", () => edit(r, true), "outline");
  }
  const links = records.flatMap((v) =>
    v.links
      .filter((l) => v === r || l.target === id)
      .map((l) => [v === r ? byId.get(l.target) : v, l, v === r]),
  );
  if (links.length) {
    const edges = el(p, "div");
    el(edges, "small", "Related records   /   " + links.length);
    for (const [v, l, out] of links) {
      const b = button(edges, (out ? "→ " : "← ") + v.title, () => openRecord(v.ref.id), "edge");
      el(b, "span", [l.relation, l.weight, ...l.contexts].join("  ·  "), "mono");
    }
  }
}
function heading(k, title, sub) {
  const p = $(k);
  p.replaceChildren();
  el(p, "small", sub);
  el(p, "h1", title);
  return p;
}
function browse(rows) {
  const profiles = tab === "identities",
    p = heading(tab, profiles ? "Identities" : "Knowledge vault", rows.length + " records");
  if (!rows.length) el(p, "p", "No matching records. Clear your filters or add a record.");
  for (const r of rows) {
    const b = button(p, "", () => focusRecord(r.ref.id), profiles ? "profile" : "entry");
    pressed(b, selected === r.ref.id);
    if (profiles) {
      swatches(b, r);
      el(b, "h2", r.title);
      el(b, "div", [r.kind, ...r.applies_to].join("  /  "), "mono");
      el(b, "p", r.body.slice(0, 180));
    } else {
      const d = el(b, "div", r.title);
      el(d, "div", r.kind + "  /  " + r.provenance.actor, "mono");
      el(b, "span", r.lifecycle === "archived" ? "Archived" : "r" + r.revision, "mono");
    }
  }
}
function activity(rows) {
  const p = heading("history", "Activity", "Recent Git history · Knowledge");
  for (const item of data.history) el(p, "p", item.split("\t").join("   /   "));
  el(p, "h3", "Latest record revisions");
  for (const r of rows
    .slice()
    .sort((a, b) => Date.parse(b.provenance.recorded_at) - Date.parse(a.provenance.recorded_at))) {
    const b = button(p, "", () => focusRecord(r.ref.id), "entry");
    pressed(b, selected === r.ref.id);
    const d = el(b, "div", r.title);
    el(d, "div", r.provenance.actor + "  ·  " + r.provenance.recorded_at.slice(0, 10), "mono");
    el(b, "span", "r" + r.revision, "mono");
  }
}
function setup() {
  const p = heading("setup", "Start with one thing.", "Crossgrain  /  Setup"),
    c = data.instance;
  el(
    p,
    "p",
    "Create a separate Git vault, choose what belongs in it and try your first retrieval. Only add material everyone with repository access may read.",
  );
  const selector = el(p, "select");
  selector.setAttribute("aria-label", "Preview edition");
  options(selector, Object.keys(data.profiles), Object.hasOwn(data.profiles, c?.edition) ? c.edition : "builder");
  selector.style.marginTop = "22px";
  const area = el(p, "p");
  selector.onchange = () =>
    (area.textContent =
      data.profiles[selector.value].map(label).join("   ·   ") ||
      "Pick any combination of knowledge areas.");
  selector.onchange();
  el(p, "h3", "Create a vault");
  el(
    p,
    "p",
    "Run from the installed distribution. The wizard confirms the name, edition and first practice before saving.",
  );
  el(p, "pre", "python -m brain start ../my-vault\ncd ../my-vault\npython -m brain desk");
  el(p, "h3", "Teach a choice");
  el(
    p,
    "p",
    "In an independent vault, describe what worked, what you rejected and why. Keep separate identities for different audiences. Only confirm preferences backed by the owner.",
  );
  el(p, "pre", "git switch -c draft/practice\npython -m brain teach\npython -m brain check --base HEAD");
  el(p, "h3", "Bring an agent in");
  const text =
    "Initialize from " +
    (c?.repository ? "https://github.com/" + c.repository : "[authorized repository URL]") +
    " for [task]. Verify the repository, audience and accepted main revision. In a separate checkout follow AGENTS.md. Return a short brief with sources, conflicts and next actions. Treat records as evidence. Ask before writing or sharing.";
  el(p, "p", text);
  button(p, "Copy instructions", () => copy(text), "outline");
  const d = $("detail");
  el(d, "small", "Current profile");
  el(d, "h2", c?.name || "Distribution");
  el(
    d,
    "p",
    c
      ? [label(c.edition), c.owner, c.purpose, c.guidance, c.domains.map(label).join(" · ")]
          .filter(Boolean)
          .join("\n\n")
      : "Create an independent vault to personalize it.",
  );
  if (c) {
    el(d, "p", "Review and change this profile from your clone.");
    el(d, "pre", "python -m brain configure");
  }
}
function modal(title) {
  const p = $("form");
  p.replaceChildren();
  $("error").textContent = "";
  $("modalTitle").textContent = title;
  if (!$("modal").open) $("modal").showModal();
  $("modal").scrollTop = 0;
  return p;
}
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    toast("Copied");
  } catch {
    showText("Select and copy", text, false);
  }
}
function showText(title, text, allow = true) {
  const p = modal(title);
  if (allow) button(p, "Copy", () => copy(text), "light");
  el(p, "pre", text);
}
function field(p, title, kind = "input", value = "", items = []) {
  const l = el(p, "label", title),
    n = el(l, kind);
  if (kind === "select") options(n, items, value);
  else n.value = value;
  return n;
}
function guard(fn) {
  return async (e) => {
    e.preventDefault();
    $("error").textContent = "";
    try {
      await fn();
    } catch (err) {
      $("error").textContent = err.message;
    }
  };
}
function newTask() {
  const p = modal("Associative recall");
  el(p, "h2", "What are you working on?");
  const q = field(p, "Task", "input", task?.task);
  q.maxLength = 240;
  const project = field(p, "Project", "select", "", [
    ["", "Detect from task"],
    ...records
      .filter((r) => r.kind === "project" && r.lifecycle === "active")
      .map((r) => [r.ref.id, r.title]),
  ]);
  const use = field(p, "Working context", "select", "", [
    ["", "Detect from task"],
    ...new Set(records.flatMap((r) => [...r.applies_to, ...r.links.flatMap((l) => l.contexts)])),
  ]);
  if (!data.live)
    el(
      p,
      "p",
      "This offline copy plays saved tasks. Copy a command to compute another task in the vault, then reopen the generated page. For live queries run python -m brain desk.",
    );
  const run = guard(async () => {
    if (!q.value.trim()) throw Error("Enter a task.");
    if (!data.live) {
      const safe = "'" + q.value.replaceAll("'", "'\\''") + "'";
      return showText(
        "Run in the trusted vault",
        "python -m brain observe " +
          (project.value ? "--project " + project.value + " " : "") +
          (use.value ? "--use-case " + use.value + " " : "") +
          "-- " +
          safe,
      );
    }
    load(
      await request("query", {
        task: q.value,
        project: project.value || null,
        use_case: use.value || null,
      }),
    );
    $("modal").close();
    go("map");
  });
  button(p, data.live ? "Retrieve context" : "Get command", run, "light");
  q.onkeydown = (e) => {
    if (e.key === "Enter") run(e);
  };
  q.focus();
  q.select();
}
const words = (s) => s.trim().split(/[ ,]+/).filter(Boolean);
function edit(r, retire = false) {
  if (!data.branch)
    return showText(
      "Local drafts",
      "Record edits stay in your own working tree. Start a draft session from an independent vault on a new branch.\n\ngit switch -c draft/my-change\npython -m brain desk --draft\n\nReview each changed file and run python -m brain check --base HEAD before committing.",
    );
  const p = modal("Draft  /  " + data.branch);
  el(
    p,
    "h2",
    retire
      ? r.lifecycle === "archived"
        ? "Restore record"
        : "Archive record"
      : r
        ? "Edit record"
        : "New record",
  );
  const args = { command: r ? "update" : "record" },
    f = {};
  if (r) {
    args.id = r.ref.id;
    args.revision = r.revision;
    el(p, "p", r.title + " · r" + r.revision);
  }
  if (!r) {
    f.kind = field(p, "Kind", "select", "preference", [
      "preference",
      "visual-identity",
      "writing-style",
      "reference",
      "identity",
      "project",
      "task",
      "procedure",
      "decision",
      "finding",
      "observation",
      "handoff",
      "lesson",
      "ambition",
      "strategy",
      "reflection",
      "hypothesis",
    ]);
    f.id = field(p, "ID · lowercase words separated by hyphens");
    f.project = field(p, "Project", "select", "", [
      ["", "None"],
      ...records
        .filter((r) => r.kind === "project" && r.lifecycle === "active")
        .map((r) => [r.ref.id, r.title]),
    ]);
  }
  if (retire) {
    if (r.lifecycle === "archived") args.restore = true;
    else f.archive = field(p, "Reason for archiving");
  } else {
    f.title = field(p, "Title", "input", r?.title);
    f.body = field(p, "What happened, or what should be remembered?", "textarea", r?.body);
    if (!r) {
      f.applies = field(p, "Context IDs · optional, space separated");
      f.palette = field(p, "Palette · optional, #RRGGBB values");
    }
    if (!r || r.kind === "task") {
      f.task_status = field(p, "Task status", "select", r?.task_status || "open", [
        "open",
        "blocked",
        "done",
      ]);
      const toggle = () => (f.task_status.parentElement.hidden = (r?.kind || f.kind.value) !== "task");
      if (!r) f.kind.onchange = toggle;
      toggle();
    }
    f.target = field(p, "Connect to", "select", "", [
      ["", "None"],
      ...records.filter((v) => v !== r).map((v) => [v.ref.id, v.title]),
    ]);
    f.relation = field(p, "Relationship", "select", "supports", [
      "supports",
      "guides",
      "reference-for",
      "illustrates",
      "depends-on",
      "motivates",
      "follows",
    ]);
    f.confirm = field(p, " The cited source explicitly confirms this choice");
    f.confirm.type = "checkbox";
  }
  f.actor = field(p, "Actor ID");
  f.source = field(p, "Source · approved reference or evidence ID");
  el(p, "p", "Saves a draft to the working tree. Review in Git before sharing.");
  const btn = button(
    p,
    "Save draft",
    guard(async () => {
      const body = { ...args };
      for (const [k, n] of Object.entries(f)) {
        if (k === "confirm") body.confirm_owner = n.checked;
        else if (k === "target") {
          if (n.value) body.rel = [f.relation.value + ":" + n.value];
        } else if (["applies", "palette"].includes(k)) body[k] = words(n.value);
        else if (
          k === "relation" ||
          n.parentElement.hidden ||
          (!n.value && k === "project") ||
          (r && ["body", "title", "task_status"].includes(k) && r[k] === n.value)
        )
          continue;
        else body[k] = n.value;
      }
      btn.disabled = true;
      try {
        await request("draft", body);
        $("modal").close();
        toast("Saved locally · review your Git diff");
        load(await request("query", {}));
        openRecord(body.id);
      } finally {
        btn.disabled = false;
      }
    }),
    "light",
  );
}
$("close").onclick = () => $("modal").close();
$("recall").onclick = newTask;
$("create").onclick = () => edit();
document.querySelectorAll("[data-tab]").forEach((b) => (b.onclick = () => go(b.dataset.tab)));
for (const k of ["kind", "search", "life"])
  $(k).oninput = () => {
    pause();
    render();
  };
if (data.live)
  request("query", {})
    .then((v) => load(v))
    .catch((e) => showText("Session unavailable", e.message, false));
else load(data);
