# State Witness

A source-bound annotation review study extending the process-supervision question in Ding et al., *SemCoder* (NeurIPS2024).

Every final answer in a prospectively selected128-function PyX sample matched execution. Two explanations still contain8recognized literal-state claims with no match in captured main-function locals. Three other claims are explicitly unsupported because their generator scope was not traced. This checks a narrow class of observed claims; it does not certify the whole explanation or show a model-training gain.

- [Protocol](PROTOCOL.md): fixed scope, selection, extraction and execution limits.
- [Findings](FINDINGS.md): full counts, examples and limitations.
- [Reading ledger](READING_LEDGER.json): full paper text coverage and explicit repository reading boundaries.
- [Cohort](inputs/cohort.json): released code, selected inputs, source-bound explanation spans and hashes.
- [First results](results/first-outcomes.jsonl): immutable execution records and claim dispositions.
- [Independent reconstruction](results/independent-check.json): separate saved-trace checker.

## Verify the saved study

Use Python3.14(the recorded first run is3.14.7onmacOSarm64):

```
python3 study/check_controls.py
python3 study/check_saved.py
```

The experiment is already complete. `study/run.py` refuses to overwrite first outcomes. The separate replay also refuses to overwrite its saved output. First results and scientific inputs are protected by SHA256seals. The public application is still under construction; no live-site claim yet.

## Sources and attribution

- [SemCoder paper, pinnedv2](https://arxiv.org/abs/2406.01006v2).
- [ARiSE-Lab/SemCoder](https://github.com/ARiSE-Lab/SemCoder), pinned `edc4ad39643b102ec9ccd5d1cdc3448a5c1c1023`.
- [Released PyX dataset](https://huggingface.co/datasets/semcoder/pyx), pinned `7f328668db983ff1d52deec102f65c4ca117e094`, MITlicensed. Selected rows are redistributed with the retained [source notice](third_party/SEM_CODER_LICENSE.txt).

Full acquired artifacts stay outside the public repository. No model weights, private contact records or credentials are included. No outreach was sent by this project.
