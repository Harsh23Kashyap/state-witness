export const stateNames = {
  trace_match: "Trace match",
  no_trace_match: "No trace match",
  unsupported: "Outside captured scope",
};
export function disposition(item) {
  return item.result.verdict.trace_gate === "rejected"
    ? "flagged"
    : item.result.verdict.trace_gate === "unresolved"
      ? "unsupported"
      : "observed";
}
export function title(item) {
  return item.function.replaceAll("_", " ").replace(/([a-z])([A-Z])/g, "$1 $2");
}
export function filtered(cases, query = "", state = "all") {
  const term = query.trim().toLowerCase();
  return cases.filter(
    (c) =>
      (state === "all" || disposition(c) === state) &&
      (!term || `${c.id} ${c.function}`.toLowerCase().includes(term)),
  );
}
export function snapshots(item) {
  let values = {};
  return item.result.run.events.map((event) => {
    values = { ...values, ...event.changed };
    for (const key of event.removed) delete values[key];
    return { ...event, values: { ...values } };
  });
}
export function claimEvents(item, claim) {
  return snapshots(item)
    .map((frame, i) => (frame.values[claim.name] === claim.literal ? i : -1))
    .filter((i) => i >= 0);
}
export function packet(item, cursor, claimIndex, notes, evidence) {
  return {
    format: "state-witness-review-v1",
    case_id: item.id,
    code_sha256: item.code_sha256,
    raw_row_sha256: item.raw_row_sha256,
    source_revision: evidence.source_revision,
    source_file_sha256: evidence.source_file_sha256,
    code: item.code,
    input_literal: item.args_literal,
    expected_output_literal: item.expected_literal,
    recorded_output_literal: item.result.run.output_literal,
    claims: item.result.verdict.claims,
    selected_claim_index: claimIndex,
    selected_capture_index: cursor,
    captured_states: snapshots(item),
    original_explanation: item.response,
    notes,
    scope: evidence.scope,
  };
}
