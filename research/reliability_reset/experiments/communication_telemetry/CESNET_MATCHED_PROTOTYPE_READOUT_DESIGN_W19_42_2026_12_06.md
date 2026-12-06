# CESNET matched prototype-readout diagnostic: pre-run design

**Purpose.** Separate the effect of replacing the linear classifier from any effect specific to the frozen SNN representation. This is a bounded development-window diagnostic, not a confirmatory paper experiment.

## Question

The SNN prototype probe improved macro-F1 over its own linear head, while lowering accuracy. Does that improvement remain when the same prototype rule is applied to the frozen ANN-GRU and Deep Sets representations trained with the same labels?

## Frozen protocol

- Use the six already-frozen checkpoints and the exact two 4,000-label samples from the W11–W14 training condition. Verify checkpoint and sampled-row SHA-256 values against the W19–W42 lock and training summaries.
- For each architecture, capture the 32-dimensional input to its existing linear head. Do not update model parameters. Compute each observed class's arithmetic feature mean from the same 4,000 samples, L2-normalize class means and evaluation features, then classify by cosine similarity. A class absent from the training sample has no prototype and cannot be predicted.
- Score 2022 ISO W19–W42 with the existing frozen-vocabulary scorer. Reproduce each original linear-head prediction exactly and verify every prototype prediction against the corresponding baseline's dates, HDF5 row indices and flow count.
- Primary descriptive outcome: equally weighted mean of 24 weekly macro-F1 scores. Secondary outcomes: mean weekly accuracy, mean predicted-class count, and per-week paired differences. Show both seeds separately; weeks and classes are not independent experimental replicates.
- Do not read W43–W51 metrics, labels, model predictions or summaries. This comparison remains inside the already-open development window.

## Interpretation rule

Call the result an **SNN-specific readout signal under this prototype rule** only if SNN prototypes exceed Deep Sets prototypes by at least 0.010 mean weekly macro-F1 in both seeds and their mean weekly accuracy is no more than 0.010 lower in either seed. Otherwise report that no SNN-specific advantage was demonstrated under this matched rule. The threshold is a diagnostic gate, not a statistical significance claim or evidence of generalization.

## Limits and novelty

This probe cannot establish continual learning, semi-supervised learning, energy efficiency, or performance on another dataset. Prototype classification is an established approach in few-shot/class-incremental SNN work, while semi-supervised SNN and evolving encrypted-traffic classification are also existing lines. Any positive result only justifies a new frozen design with an untouched chronological holdout; it is not by itself an independent contribution. Scientific status remains **HOLD**.

## Audit outputs

Before execution, preserve this design. Save one prediction artifact per seed, architecture and week outside the repository; store hashes, checkpoint provenance, exact row-alignment checks and all per-week metrics in the corresponding JSON summary. No model API or external paid service is used.
