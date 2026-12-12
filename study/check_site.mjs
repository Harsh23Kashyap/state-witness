import fs from "node:fs";
import assert from "node:assert/strict";
import crypto from "node:crypto";
import {
  disposition,
  filtered,
  snapshots,
  claimEvents,
  packet,
} from "../website/engine.mjs";
const read = (p) => JSON.parse(fs.readFileSync(p));
for (const seal of ["FREEZE.json", "FIRST_RESULTS_SEAL.json"])
  for (const [path, hash] of Object.entries(read(seal)))
    assert.equal(
      crypto.createHash("sha256").update(fs.readFileSync(path)).digest("hex"),
      hash,
      path,
    );
const evidence = read("website/evidence.json"),
  cohort = read("inputs/cohort.json"),
  results = fs
    .readFileSync("results/first-outcomes.jsonl", "utf8")
    .trim()
    .split("\n")
    .map(JSON.parse);
assert.equal(evidence.cases.length, 128);
let exports = 0,
  claims = 0;
for (let i = 0; i < 128; i++) {
  const item = evidence.cases[i];
  assert.deepEqual(item, { ...cohort[i], result: results[i] });
  const frames = snapshots(item);
  for (let c = 0; c < item.result.verdict.claims.length; c++) {
    const claim = item.result.verdict.claims[c];
    assert.equal(item.response.slice(claim.start, claim.end), claim.text);
    for (const event of claimEvents(item, claim))
      assert.equal(frames[event].values[claim.name], claim.literal);
    for (let cursor = 0; cursor < frames.length; cursor++) {
      const out = packet(item, cursor, c, "Review note", evidence);
      assert.equal(out.case_id, item.id);
      assert.deepEqual(out.claims, item.result.verdict.claims);
      assert.equal(out.selected_capture_index, cursor);
      assert.equal(out.selected_claim_index, c);
      assert.deepEqual(out.captured_states, frames);
      assert.equal(out.original_explanation, item.response);
      exports++;
    }
    claims++;
  }
}
for (const [state, total] of [
  ["flagged", 2],
  ["unsupported", 1],
  ["observed", 125],
  ["all", 128],
])
  assert.equal(filtered(evidence.cases, "", state).length, total);
assert.equal(filtered(evidence.cases, "no-such-function").length, 0);
assert.equal(filtered(evidence.cases, "80074").length, 1);
assert.equal(claims, 807);
console.log(
  JSON.stringify({
    records: 128,
    claims,
    review_export_states: exports,
    all_projection_and_seals: "passed",
  }),
);
