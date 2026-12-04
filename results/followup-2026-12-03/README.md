# Follow-up experiments — 3 December 2026

Author: Liu Zekai (1240002302)

## Environment

- Intel Core i7-14700KF
- Ubuntu 24.04.5 LTS under WSL2
- Clang 18.1.3
- bzip2 1.0.8
- Deterministic 32 MiB input
- Compression level 9

## Memory experiment

measurements.csv contains peak RSS, sampled VmPeak,
CPU time, elapsed time, major page faults and
involuntary context switches.

VmPeak was sampled approximately every 50 ms.

The peak RSS ratio was approximately 1.937x.

## Dual-clock experiment

timing.csv contains GNU time, system-clock and
monotonic-clock measurements.

Rounds 12 and 18 showed discrepancies between clocks.
The monotonic time ratio was approximately 1.6075x.

## Statistical method

Each experiment contains one warmup pair and
20 formal rounds per build.

Round 0 is excluded from formal statistics.
All 20 formal rounds are retained.

Results use arithmetic means, sample standard
deviations and ratios of ASan to baseline means.
