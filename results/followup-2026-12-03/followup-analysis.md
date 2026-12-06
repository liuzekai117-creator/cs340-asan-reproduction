# AddressSanitizer overhead in bzip2

**ASan added 1.198 seconds per compression on average.** Across 20 paired runs, the monotonic clock measured a 60.7% increase in elapsed time. A separate experiment measured a 93.7% increase in peak resident memory. Both experiments used the same 32 MiB input at compression level 9 on Ubuntu under WSL2.

![Two GNU time spikes in rounds 12 and 18, paired monotonic differences, and mean peak resident memory](followup-analysis.png)

## Results

Each cell gives the mean ± sample standard deviation for 20 runs per build. Ratios divide the ASan mean by the baseline mean before rounding.

| Batch and metric | Baseline | ASan | Ratio |
|---|---:|---:|---:|
| Timing · monotonic (s) | 1.972 ± 0.018 | 3.170 ± 0.015 | 1.6075× |
| Timing · system clock (s) | 1.972 ± 0.018 | 3.627 ± 1.511 | 1.8391× |
| Timing · GNU time (s) | 1.966 ± 0.020 | 3.621 ± 1.511 | 1.8418× |
| Memory · peak RSS (KiB) | 7,699.0 ± 2.2 | 14,911.2 ± 88.6 | 1.9368× |
| Memory · sampled VmPeak (KiB) | 10,084 ± 0 | 21,474,901,152 ± 0 | 2,129,601.5× |

The monotonic clock measures elapsed intervals without following adjustments to the system clock. In every timing pair the ASan build took longer. Subtracting baseline from ASan within each round gave 1.198 ± 0.026 s, with individual differences from 1.139 to 1.263 s. This agrees closely with the [earlier end-to-end ratio](../../docs/figures/bzip2-batch-stats.csv) of 1.6080×.

## Why the choice of clock matters

| ASan round | GNU time (s) | System clock (s) | Monotonic (s) | Recorded clock gap (s) |
|---|---:|---:|---:|---:|
| 12 | 9.40 | 9.405 | 3.222 | +6.182 |
| 18 | 6.11 | 6.115 | 3.162 | +2.953 |

The recorded gaps were calculated before rounding and sum to 9.135 s. They raised the ASan system-clock mean by about 0.457 s relative to the monotonic mean. As a sensitivity check, omitting both builds in these two rounds gives 1.6067× for GNU time and 1.6049× for the monotonic clock. The primary estimates retain all 20 pairs. These data establish that the clocks diverged during those runs. They cannot identify the underlying cause or explain earlier runs recorded with a single clock.

## Memory interpretation

Peak RSS rose by 7,212.2 KiB per process on average. The roughly 20 TiB ASan VmPeak describes virtual address space. Only a fraction of that space occupied physical memory. Sampling approximately every 50 ms may miss a late increase before process exit. The virtual-memory ratio therefore depends on the runtime and sampling method. All 40 measured processes in this memory batch recorded exit status zero.

## Reproduce the figures and statistics

The [experiment notes](README.md) describe the setup. The [timing data](timing.csv) and [memory data](measurements.csv) came from separate experiments at commit [d94cca2](https://github.com/liuzekai117-creator/cs340-asan-reproduction/commit/d94cca2581fc6759dee492076fec0af5e116efdd). Each file contains one warmup pair (round 0) and 20 measured pairs (rounds 1–20). Pairing applies only within each file.

From the repository root, use Python 3 with Matplotlib installed.

```sh
python3 results/followup-2026-12-03/summarize_followup.py
```

The script checks the round and build labels, then regenerates the [summary CSV](followup-statistics.csv) and [figure](followup-analysis.png). The last two CSV rows contain the 18-pair sensitivity check. They reuse observations from the timing batch. The CSV reports sample standard deviations with divisor n − 1 and percentage overhead as 100 × (ratio − 1).

ChatGPT assisted with the analysis, plotting script and text using the team's existing experimental records.
