# Correct output, different intermediate story

The frozen128-program PyX sample reproduced every released final answer. The narrow state-claim checker found8claims with no captured match, concentrated in2monologues.796claims matched at least one observed main-function state;3claims in a generator's separate scope remained unsupported.125rows had no mismatch observed,2were review-flagged and1was unresolved. A match is not proof that the explanation's timing or causal logic is correct.

The primary descriptive rate is2/128(1.56%); the Wilson95%interval is0.43–5.52%. It describes this sampled, statically supported/extractable subset, not a prevalence estimate for all PyX or all code-model explanations. The corpus contains93456rows/29945forward monologues; the supported static pool represents3420exact-code clusters. Hash-based selection occurred before any source execution.

## Flagged examples: post-run inspection

`fwd_mnl_124309_ipt2`: the explanation describes the third loop value as−3. In the released function, the list is mutated during iteration. For the recorded input `[3,1,5,1,3,4,2,3,4]`, the first two iterations change indices2and0. The third fetched value is−5, normalized to5;−3is not an observed value of `n`. The released final answer1still matches execution. This paragraph is a post-run interpretation of the flagged passage, not a separately blinded human-label study.

`fwd_mnl_80074_ipt5`: the explanation continues factor values6through11and reduces `number` to1. The actual function exits once the remaining number is11and the trial factor is5because25>11. Its return value is nevertheless11. Seven recognized claims do not match the recorded locals. This is a source-bound review finding, not an independently estimated false-positive rate.

`fwd_mnl_46573_ipt1`: three `word` claims belong to a generator expression. The main-function trace does not capture that generator frame, so they are explicitly unsupported rather than labeled wrong. No instrumentation change or rerun for a better headline was made.

## What has and has not been tested

All128first outcomes and807claim comparisons were independently reconstructed from saved trace changes by a separate checker implementation. This checks stored evidence and arithmetic, not an independent execution semantics implementation. Six authored fixtures cover overwritten values, alias mutation, loops, tuple/list distinctions, integer dictionary keys and opaque iterators. The first callback-arity control failure was corrected before protocol freeze and is retained in the local acquisition history.

A separate fresh-process replay checks output and disposition stability, without changing first records. Timing is not a primary performance result. No SemCoder checkpoint was run, no model was retrained, and no code-generation improvement is claimed. The extension is a review instrument responding to the source paper's explicitly acknowledged process-supervision limitation.
