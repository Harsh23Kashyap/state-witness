# State Witness: prospective released-monologue audit

## Question and scope

SemCoder AppendixA asks for process supervision because final-answer correctness does not ensure intermediate reasoning correctness. On a fixed sample of released PyX forward monologues, how often does a final-answer-only acceptance coincide with a named literal-state claim that has no match in the bounded observed execution?

This is an annotation-review diagnostic, not a model-training experiment, reproduction of SemCoder benchmark scores, general prose verifier or improved code model. The primary result is a count/proportion with denominators, not detection accuracy against independently adjudicated human reasoning labels.

## Inputs and selection, before execution

PyX MIT release revision7f328668db983ff1d52deec102f65c4ca117e094,223306899bytes,SHA25669c5ba87b1f02424270aa427a4f3185f7a4f82af8682a942b5056d7d6876a3ec. All93456rows parsed;29945forward rows. The frozen static intake records every exclusion. It gates to one ordinary function, supported pure builtin calls/methods, typing-only top-level imports, no nested definitions, no private names or indirect calls, no multiple statements on one source line, literal inputs and expected answer, matching input in prompt and answer, and at least one recognized claim.

12240eligible rows represent3420exact-code clusters. Within each code cluster, keep the minimum SHA256of `state-audit-input-v1|<id>`; select128clusters by the minimum SHA256of `state-audit-function-v1|<code_sha256>`. No execution outcome, final answer correctness or trace mismatch influenced membership. All selected inputs/claims/code and prose offsets are in inputs/cohort.json. There are807recognized claims. No replacements after execution.

## Recognized claims and semantics

Only within the Execution Simulation section, recognize code-span `name = literal` and `name` becomes/is now/is updated to/is initialized to `literal`. The variable name must be statically present among the function's arguments or Store names. Parsing does not claim comprehensive language understanding. Preserve exact response spans, literal Python representation and source-row hash.

Execute each function once in a fresh process with restricted builtins and no exposed import function. Remove top-level typing imports and function annotations only; preserve function-body logic. Arguments and expected values are reconstructed with ast.literal_eval from Python representations to preserve tuple/list and dictionary-key types. Inputs are not recovered through a lossy JSON roundtrip.

CPython opcode tracing captures changes to main-function locals at call/opcode/line/return events. Values are snapshotted as repr strings before mutation can change earlier snapshots. Nested comprehension frames are not claimed covered. Per-record caps:50000trace callbacks,5000change events,20000characters per value/output,2seconds cooperative trace wall clock,3CPU seconds and5seconds subprocess timeout. Exceptions, unsupported output literals, caps and process failures remain unresolved and stay in the denominator. No automatic rerun or budget increase.

Each recognized claim is trace_match if the same Python value and top-level type appears for that name in observed snapshots; unsupported if the name is absent or any opaque observation could hide it; otherwise no_trace_match. A match can occur at the wrong narrative time and is not a proof of chronological or causal correctness. A mismatch is a review flag about the captured named-state claim, not a definitive error label for the entire monologue. Claims about abstract semantics and all unrecognized prose remain unchecked.

## Reference and candidate disposition

Final-only reference accepts a completed run if Python equality matches the released asserted output. Trace gate rejects a failed final answer or a no_trace_match claim, abstains on unsupported recognized claims, and otherwise reports no_mismatch_observed, never fully verified reasoning. Publish both dispositions, all individual claims, unresolved outcomes and scope limits.

Primary: number of final-only accepted rows with at least one no_trace_match, divided by all final-only accepted rows. Also report denominator128, output failures, execution/cap failures, recognized-claim match/no-match/unsupported counts, static exclusions and paired gate dispositions. A descriptive Wilson95% interval may accompany the proportion but does not make the eligible sample representative of all PyX. No retraining gain claim.

## Checks and first outcomes

Six independently specified authored fixtures test overwritten intermediate states, alias mutation, loop accumulation, tuple/list distinction, integer-key dictionaries and opaque iterators. Claim text-span offsets roundtrip. The first control preflight callback-arity failure is preserved in sources/control-attempt-01.txt and corrected before freezing/source execution. No released program executed during preflight.

Freeze the protocol, cohort, intake, worker, verdict, controls and runner/analyzer before source execution. Save every first source outcome append-only in results/first-outcomes.jsonl. Independently reconstruct claim comparisons and aggregate arithmetic from traces without importing the candidate verdict code. A second fresh execution/replay may be a stability check, never an independent semantic proof. Any unexpected failure is preserved; no tuning on source outcomes. Publication is separate from experiment execution.

## Application

Build a useful annotation-review desk: source lines, literal-claim highlights with exact offsets, observable variable-state timeline, reference/candidate dispositions, unsupported prose warning, filters, local reviewer notes and evidence export. Default screen shows the question and one inspectable example; full study detail is disclosed on demand. No browser execution of pasted arbitrary Python, no credential-dependent inference and no email sends.
