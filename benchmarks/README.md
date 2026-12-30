# Reproduce the linear model benchmark

Run from the Blood package directory on macOS. The recorded run used
Blood 0.0.25 in release mode and GNU R 4.6.2 with `--vanilla`. The harness
needs Python 3, Git and an Rscript executable.

```sh
blood build --release -o ./rblood
python3 benchmarks/measure.py ./rblood "$(command -v Rscript)" /tmp/rblood-results.json
```

Before timing, the harness compares the two input columns from all 32 rows
of `mtcars`. For each workload it alternates which interpreter starts first,
discards two warmup pairs and records 11 pairs. It stops on a failed exit,
any stderr or a difference in stdout. The regression workloads print the
final coefficients rounded to four decimal places.

[results.json](results.json) records each process's user plus system CPU
time and wall time in milliseconds. The chart and table in the [README](../README.md)
show median CPU time. Startup, evaluation, printing and exit are included.
The CLIs initialize different environments, so the first workload is useful
for interpreting the cost of a single fit.

Run `python3 benchmarks/chart.py` with Python 3.10 or later to regenerate
[the chart](cpu.svg) from the checked-in samples.

The recorded [source snapshot](https://github.com/bernaferrari/R-rust/tree/9c3836b9759d084a68bc3046b35e8b1a81d0a55d/blood)
is identified by its Git tree in the results file.

## Dense linear algebra

Run the following from the same directory with a release build. The optional
`--previous /path/to/old/rblood` adds an older executable to the five-operation
runs and checks its binary floating-point output against the current build.

```sh
python3 benchmarks/dense.py ./rblood "$(command -v Rscript)" /tmp/dense.json
```

The scripts create seeded 384 × 384 matrices once per process. They multiply
two dense matrices, solve a positive definite system with a vector right-hand
side, or compute its upper Cholesky factor. Each process repeats one operation
five or 25 times and prints a checksum. The harness rotates process order,
discards two warmups and records 11 elapsed times per executable and batch
size. Before timing, it compares every output element with GNU R using a
relative tolerance of 1e-10 and an absolute tolerance of 1e-11.

Elapsed time includes startup, input generation, computation and exit.
The longer batch helps distinguish startup cost from repeated computation.

### Results on Apple M2 Max

[Recorded samples](dense-results.json) compare Blood 0.0.25 release builds
[before](https://github.com/bernaferrari/R-blood/commit/8dadb2f) and
[after](https://github.com/bernaferrari/R-blood/commit/c68e9e0) the dense
kernel changes with GNU R 4.6.2 using OpenBLAS 0.3.34 on macOS 27.3.
Each cell shows median elapsed milliseconds per process. The previous build
was measured only for five operations.

| Work per process | Previous Blood | Optimized Blood | GNU R |
| --- | ---: | ---: | ---: |
| 5 matrix products | 1,328.1 | 125.7 | 137.6 |
| 25 matrix products | — | 501.4 | 162.6 |
| 5 linear solves | 233.8 | 53.7 | 142.9 |
| 25 linear solves | — | 152.4 | 184.3 |
| 5 Cholesky factorizations | 72.2 | 44.0 | 141.3 |
| 25 Cholesky factorizations | — | 95.7 | 165.8 |

Blood finished all three five-operation scripts sooner. At 25 operations,
GNU R finished the matrix products sooner. For all three workloads the
additional 20 operations cost less elapsed time in GNU R. These measurements
do not establish an advantage for Blood in long-running sessions.
