import {
  stateNames,
  disposition,
  title,
  filtered,
  snapshots,
  claimEvents,
  packet,
} from "./engine.mjs";
const $ = (id) => document.getElementById(id);
let evidence,
  selected,
  frames = [],
  cursor = 0,
  claimIndex = 0,
  limit = 20,
  timer = null,
  undo = null,
  large = false;
const element = (tag, text, cls) => {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
};
const names = {
  flagged: "Review flagged",
  unsupported: "Outside captured scope",
  observed: "No mismatch observed",
};
function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  $("play").textContent = "Play captured states";
}
function readNote(id) {
  try {
    return localStorage.getItem("state-witness:" + id) || "";
  } catch {
    return "";
  }
}
function saveNote() {
  if (!selected) return;
  try {
    localStorage.setItem("state-witness:" + selected.id, $("note").value);
    $("note-state").textContent = "Saved in this browser.";
  } catch {
    $("note-state").textContent =
      "Storage unavailable. Export to keep your note.";
  }
}
function list() {
  const rows = filtered(evidence.cases, $("search").value, $("filter").value);
  $("case-count").textContent =
    `${rows.length} explanations · showing ${Math.min(limit, rows.length)}`;
  $("case-list").replaceChildren();
  for (const item of rows.slice(0, limit)) {
    const b = element("button");
    b.append(
      element("span", title(item)),
      element("small", names[disposition(item)]),
    );
    b.setAttribute("aria-current", String(item.id === selected?.id));
    b.addEventListener("click", () => select(item));
    $("case-list").append(b);
  }
  if (!rows.length)
    $("case-list").append(
      element(
        "p",
        "No matching explanations. Clear the search or change the filter.",
        "small",
      ),
    );
  $("more").hidden = limit >= rows.length;
}
function select(item) {
  saveNote();
  stop();
  selected = item;
  frames = snapshots(item);
  cursor = 0;
  const claims = item.result.verdict.claims;
  claimIndex = Math.max(
    0,
    claims.findIndex(
      (c) => c.state === "no_trace_match" || c.state === "unsupported",
    ),
  );
  undo = null;
  $("undo").disabled = true;
  $("note").value = readNote(item.id);
  $("note-state").textContent = "";
  $("case-id").textContent = item.id;
  $("case-title").textContent = title(item);
  $("case-badge").textContent = names[disposition(item)];
  $("case-badge").className = "badge " + disposition(item);
  $("output").textContent = item.result.run.output_literal;
  $("input").textContent = item.args_literal;
  $("gate-summary").textContent =
    disposition(item) === "flagged"
      ? "Final-output check: matched. State review: flagged."
      : disposition(item) === "unsupported"
        ? "Final-output check: matched. State review: unresolved."
        : "Final-output check: matched. No recognized mismatch observed.";
  $("code").replaceChildren(
    ...item.code.split("\n").map((line, i) => {
      const e = element("span", undefined, "source-line");
      e.dataset.line = String(i + 1);
      e.append(
        element("span", String(i + 1), "line-number"),
        element("span", line),
      );
      return e;
    }),
  );
  $("cursor").max = String(frames.length - 1);
  $("original").textContent = item.response;
  $("provenance").replaceChildren(
    ...[
      evidence.scope,
      "Source revision: " + evidence.source_revision,
      "Raw row SHA-256: " + item.raw_row_sha256,
      "Function SHA-256: " + item.code_sha256,
      "Protocol freeze: " + evidence.protocol_commit,
      `Recorded interpreter: ${evidence.execution.python}. The public page replays saved states; it does not execute Python.`,
      "Claim matches use Python values and top-level types. The jump shortcut uses exact recorded representations, so equivalent spellings may have a match without an exact jump.",
    ].map((t) => element("p", t)),
  );
  list();
  renderClaims();
  drawFrame();
  document
    .querySelectorAll("#case-map span")
    .forEach((b) => b.classList.toggle("current", b.dataset.id === item.id));
}
function renderClaims() {
  const claims = selected.result.verdict.claims;
  $("claim-count").textContent = claims.length + " claims";
  $("claims").replaceChildren();
  claims.forEach((claim, i) => {
    const b = element("button", undefined, claim.state);
    b.setAttribute("aria-pressed", String(i === claimIndex));
    b.append(
      element("code", claim.text),
      element("small", stateNames[claim.state]),
    );
    b.addEventListener("click", () => {
      claimIndex = i;
      renderClaims();
    });
    $("claims").append(b);
  });
  const active = $("claims").children[claimIndex];
  $("claims").scrollTop = active.offsetTop;
  const claim = claims[claimIndex];
  $("claim-status").textContent = stateNames[claim.state];
  $("claim-status").className = claim.state;
  const start = Math.max(0, claim.start - 145),
    end = Math.min(selected.response.length, claim.end + 145);
  $("excerpt").replaceChildren(
    document.createTextNode(
      (start ? "…" : "") + selected.response.slice(start, claim.start),
    ),
    element("mark", selected.response.slice(claim.start, claim.end)),
    document.createTextNode(
      selected.response.slice(claim.end, end) +
        (end < selected.response.length ? "…" : ""),
    ),
  );
  const values = [
    ...new Set(
      frames.flatMap((f) =>
        f.values[claim.name] === undefined ? [] : [f.values[claim.name]],
      ),
    ),
  ];
  $("claim-evidence").textContent =
    claim.state === "unsupported"
      ? `The captured main-function scope cannot assess this claim about ${claim.name}. It is not labeled wrong.`
      : `Observed representations for ${claim.name}: ${values.join(" → ")}. ${claim.state === "trace_match" ? "A value match does not establish the correct narrative time." : "No match was found in this captured scope. Review the original passage before deciding."}`;
  $("jump").disabled = !claimEvents(selected, claim).length;
}
function drawFrame() {
  const frame = frames[cursor];
  $("cursor").value = String(cursor);
  $("cursor-value").value = `${cursor + 1} / ${frames.length}`;
  $("capture-state").textContent =
    `Recorded ${frame.event} capture, source line ${frame.line}. Only state changes and entry/return are saved.`;
  $("next").disabled = cursor === frames.length - 1;
  $("code")
    .querySelectorAll(".source-line")
    .forEach((line) =>
      line.classList.toggle(
        "current",
        Number(line.dataset.line) === frame.line,
      ),
    );
  $("locals").replaceChildren();
  for (const [name, value] of Object.entries(frame.values)) {
    const row = element(
      "div",
      undefined,
      Object.hasOwn(frame.changed, name) ? "local changed" : "local",
    );
    row.append(element("code", name), element("code", value));
    $("locals").append(row);
  }
  if (!Object.keys(frame.values).length)
    $("locals").append(
      element("p", "No local values captured at this point.", "small"),
    );
}
function map() {
  const container = $("case-map");
  container.replaceChildren();
  container.setAttribute("role", "img");
  container.setAttribute(
    "aria-label",
    "128 selected explanations:125 with no recognized mismatch,2 flagged,1 unsupported. Choose examples in the review desk below.",
  );
  const ordered = [...evidence.cases].sort(
    (a, b) =>
      ({ flagged: 0, unsupported: 1, observed: 2 })[disposition(a)] -
      { flagged: 0, unsupported: 1, observed: 2 }[disposition(b)],
  );
  for (const item of ordered) {
    const cell = element("span", undefined, disposition(item));
    cell.dataset.id = item.id;
    cell.setAttribute("aria-hidden", "true");
    container.append(cell);
  }
}

function chart() {
  const svg = $("claim-chart"),
    ns = "http://www.w3.org/2000/svg";
  svg.replaceChildren();
  let x = 0;
  for (const [state, count, color] of [
    ["trace_match", 796, "#a1b5aa"],
    ["no_trace_match", 8, "#f6b79b"],
    ["unsupported", 3, "#b8bac5"],
  ]) {
    const rect = document.createElementNS(ns, "rect");
    for (const [k, v] of Object.entries({
      x,
      y: 20,
      width: (540 * count) / 807,
      height: 38,
      fill: color,
    }))
      rect.setAttribute(k, v);
    svg.append(rect);
    x += (540 * count) / 807;
  }
  [
    ["796 trace matches", 92],
    ["8 no trace matches", 126],
    ["3 outside captured scope", 160],
  ].forEach(([label, y]) => {
    const text = document.createElementNS(ns, "text");
    text.setAttribute("x", 0);
    text.setAttribute("y", y);
    text.setAttribute("class", "chart-label");
    text.textContent = label;
    svg.append(text);
  });
}
async function load() {
  $("loading").hidden = false;
  $("retry").hidden = true;
  try {
    const r = await fetch("evidence.json", { cache: "no-store" });
    if (!r.ok) throw Error("Unavailable");
    evidence = await r.json();
    if (evidence.cases.length !== 128) throw Error("Incomplete");
    $("application").hidden = false;
    $("loading").hidden = true;
    map();
    select(evidence.cases.find((c) => c.id === "fwd_mnl_80074_ipt5"));
    chart();
  } catch {
    $("loading").textContent =
      "Saved evidence could not be loaded. Retry when your connection is available.";
    $("retry").hidden = false;
  }
}
$("retry").addEventListener("click", load);
for (const id of ["search", "filter"])
  $(id).addEventListener(id === "search" ? "input" : "change", () => {
    limit = 20;
    list();
  });
$("more").addEventListener("click", () => {
  limit += 20;
  list();
});
document.querySelectorAll("[data-example]").forEach((b) =>
  b.addEventListener("click", () => {
    select(evidence.cases.find((c) => c.id === b.dataset.example));
  }),
);
$("cursor").addEventListener("input", () => {
  stop();
  cursor = Number($("cursor").value);
  drawFrame();
});
$("next").addEventListener("click", () => {
  stop();
  cursor = Math.min(frames.length - 1, cursor + 1);
  drawFrame();
});
$("reset").addEventListener("click", () => {
  stop();
  cursor = 0;
  drawFrame();
});
$("play").addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  if (matchMedia("(prefers-reduced-motion:reduce)").matches) {
    $("capture-state").textContent =
      "Reduced motion is enabled. Use Next capture for static inspection.";
    return;
  }
  cursor = 0;
  drawFrame();
  $("play").textContent = "Pause captured states";
  timer = setInterval(() => {
    cursor++;
    drawFrame();
    if (cursor === frames.length - 1) stop();
  }, 450);
});
$("jump").addEventListener("click", () => {
  stop();
  cursor =
    claimEvents(selected, selected.result.verdict.claims[claimIndex])[0] ??
    cursor;
  drawFrame();
});
$("save").addEventListener("click", saveNote);
$("clear").addEventListener("click", () => {
  undo = $("note").value;
  $("note").value = "";
  saveNote();
  $("undo").disabled = false;
});
$("undo").addEventListener("click", () => {
  if (undo !== null) {
    $("note").value = undo;
    saveNote();
    undo = null;
    $("undo").disabled = true;
  }
});
const dialog = $("ui-editor-modal");
$("edit").addEventListener("click", () => {
  $("editor-note").value = $("note").value;
  dialog.showModal();
});
$("apply").addEventListener("click", () => {
  $("note").value = $("editor-note").value;
  saveNote();
});
$("export").addEventListener("click", () => {
  saveNote();
  const data = packet(selected, cursor, claimIndex, $("note").value, evidence),
    url = URL.createObjectURL(
      new Blob([JSON.stringify(data, null, 2) + "\n"], {
        type: "application/json",
      }),
    ),
    link = element("a");
  link.href = url;
  link.download = "state-witness-" + selected.id + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
});
$("theme").addEventListener("click", () => {
  const light = document.documentElement.classList.toggle("light");
  $("theme").textContent = light ? "Dark" : "Light";
  $("theme").setAttribute(
    "aria-label",
    light ? "Use dark theme" : "Use light theme",
  );
});
$("text-size").addEventListener("click", () => {
  large = !large;
  document.documentElement.style.setProperty(
    "--font-scale",
    large ? "1.2" : "1",
  );
  $("text-size").textContent = large ? "A−" : "A+";
  $("text-size").setAttribute(
    "aria-label",
    large ? "Reset text size" : "Increase text size",
  );
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (entries.every((e) => !e.isIntersecting)) stop();
}).observe($("selected"));
load();
