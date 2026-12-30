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

[Recorded samples](dense-results.json) compare [Blood](https://github.com/bernaferrari/R-blood/commit/c68e9e0)
with GNU R 4.6.2 using OpenBLAS 0.3.34 on macOS 27.3. Each cell shows
median elapsed milliseconds per process, including startup. See
[sustained throughput](#sustained-throughput) for in-process measurements.

| Work per process | Blood | GNU R |
| --- | ---: | ---: |
| 5 matrix products | 125.7 | 137.6 |
| 25 matrix products | 501.4 | 162.6 |
| 5 linear solves | 53.7 | 142.9 |
| 25 linear solves | 152.4 | 184.3 |
| 5 Cholesky factorizations | 44.0 | 141.3 |
| 25 Cholesky factorizations | 95.7 | 165.8 |

Blood finished all three five-operation scripts sooner. At 25 operations,
GNU R finished the matrix products sooner. For all three workloads the
additional 20 operations cost less elapsed time in GNU R. These measurements
do not establish an advantage for Blood in long-running sessions.

## Vector operations and matrix statistics

```sh
python3 benchmarks/workloads.py ./rblood "$(command -v Rscript)" /tmp/workloads.json
```

Before timing, the harness compares each element of the result with GNU R.
The tolerance is 1e-10 relative or 1e-11 absolute.

Each process generates seeded data once, repeats one operation and prints
a checksum. Timings include startup, data generation, evaluation and exit.
The harness rotates interpreter order and takes the median of 11 runs
after two warmups. The results apply to these scripts and batch sizes.

### Short and extended batches on Apple M2 Max

The [short batches](workload-results.json) compare [Blood](https://github.com/bernaferrari/R-blood/commit/2f36c04)
with GNU R 4.6.2 on macOS 27.3. The
[extended batches](workload-extended.json) use `--extended` to repeat
each operation five times as often on the same input. All times are
median milliseconds per process. The two counts give the number of
operations in the short and extended batches.

| Workload | Counts | Blood | GNU R | Blood extended | GNU R extended |
| --- | ---: | ---: | ---: | ---: | ---: |
| Covariance, 1,000 × 100 | 8 / 40 | 34.5 | 188.4 | 87.7 | 382.6 |
| Correlation, 1,000 × 100 | 8 / 40 | 33.5 | 184.7 | 86.0 | 372.3 |
| Symmetric eigenvalues, 256 × 256 | 3 / 15 | 40.2 | 165.5 | 120.9 | 221.2 |
| Order, 100,000 values | 10 / 50 | 50.4 | 161.7 | 156.8 | 243.5 |
| Sort, 100,000 values | 10 / 50 | 62.5 | 163.9 | 221.2 | 271.8 |
| Mean, 500,000 values | 50 / 250 | 105.9 | 186.8 | 385.8 | 370.6 |
| Polynomial, 200,000 values | 25 / 125 | 49.9 | 149.6 | 128.6 | 195.0 |

Blood finished all seven short batches and six extended batches sooner.
GNU R finished 250 means about 15 ms sooner. Comparing the increase in
elapsed time between batches also favors GNU R for repeated eigenvalues,
ordering, sorting, means and polynomial arithmetic. Covariance and
correlation showed the clearest gains even after accounting for startup.

The polynomial is `x*x + 3*x - 1`. The eigenvalue workload requests no
eigenvectors. Its largest absolute difference from GNU R was 2.85e-13
or less. Ordering, sorting and polynomial arithmetic matched GNU R exactly
on these inputs.

## Sustained throughput

```sh
blood build rblood.throughput.main --release -o /tmp/rblood-throughput
python3 benchmarks/throughput.py /tmp/rblood-throughput "$(command -v Rscript)" /tmp/throughput.json
```

Each interpreter generates its input and runs three warmup iterations
before the timer starts. The timed region covers one R loop, including
assignment and any garbage collection. It excludes startup, input generation,
warmup, the final checksum and shutdown. GNU R uses elapsed `proc.time()`.
Blood's standalone driver reads the host clock around `Session.run` because
the normal CLI supplies a fixed time to the guest. That interval includes
parsing the loop once. Both interpreters use the same input seed and loop.

The harness rotates the run order and reports median milliseconds per
operation across nine batches. It checks the checksum of every batch.

### Warmed results on Apple M2 Max

[Raw batch times](throughput-results.json) compare [Blood](https://github.com/bernaferrari/R-blood/commit/90e2677) with GNU R 4.6.2 on macOS 27.3. Lower times are better.
The last column divides GNU R time by Blood time.

| Operation | Iterations | Blood (ms) | GNU R (ms) | Throughput vs GNU R |
| --- | ---: | ---: | ---: | ---: |
| Covariance, 1,000 × 100 | 48 | 1.575 | 6.042 | 3.84× |
| Correlation, 1,000 × 100 | 48 | 1.578 | 6.021 | 3.82× |
| Symmetric eigenvalues, 256 × 256 | 18 | 3.483 | 5.222 | 1.50× |
| Order, 100,000 values | 60 | 1.621 | 2.050 | 1.26× |
| Sort, 100,000 values | 60 | 1.410 | 2.517 | 1.78× |
| Mean, 500,000 values | 300 | 0.465 | 0.910 | 1.96× |
| Polynomial, 200,000 values | 150 | 0.279 | 0.373 | 1.34× |

These measurements cover dense random doubles, symmetric eigenvalues
without eigenvectors, and the expression `x*x + 3*x - 1`. They do not
measure matrix multiplication, solves or Cholesky. Full outputs were
compared separately with GNU R. The largest absolute differences were
4.55e-13 for eigenvalues and 2.23e-15 for the mean, rounded up. Ordering,
sorting and polynomial results matched exactly on these inputs.

### Warmed matrix operations

```sh
python3 benchmarks/throughput.py /tmp/rblood-throughput "$(command -v Rscript)" /tmp/default.json --matrix-size 384
RBLOOD_THREADS=1 OMP_NUM_THREADS=1 python3 benchmarks/throughput.py /tmp/rblood-throughput "$(command -v Rscript)" /tmp/one.json --matrix-size 384
```

The first run uses [automatic threading](matrix-default.json). The second
sets [both interpreters to one thread](matrix-one.json). Each cell shows
median milliseconds per operation across nine warmed batches of 384 × 384
doubles on an M2 Max. Both runs use the [same Blood build](https://github.com/bernaferrari/R-blood/commit/a679613)
and GNU R 4.6.2 with OpenBLAS 0.3.34.

| Operation | Iterations | Blood | GNU R | Blood, one thread | GNU R, one thread |
| --- | ---: | ---: | ---: | ---: | ---: |
| Multiply, default | 30 | 2.975 | 1.000 | 21.594 | 2.700 |
| Multiply, `matprod="blas"` | 30 | 0.670 | 0.900 | 3.632 | 2.667 |
| Solve, default | 60 | 1.914 | 2.017 | 2.965 | 1.683 |
| Solve, `matprod="blas"` | 60 | 1.761 | 1.983 | 2.321 | 1.683 |
| Cholesky, default | 60 | 1.109 | 1.283 | 1.314 | 0.850 |
| Cholesky, `matprod="blas"` | 60 | 1.019 | 1.283 | 0.981 | 0.850 |

GNU R was faster in every single-thread case on this machine. With
automatic threading, Blood finished solve and Cholesky sooner in both
modes. GNU R led on default multiplication, and Blood led with
`matprod="blas"`.

The solve uses one right-hand side. Both interpreters receive the same
`matprod` setting in each row. GNU R uses LAPACK for solve and Cholesky
in either mode. Its OpenMP build of OpenBLAS uses `OMP_NUM_THREADS`
for the thread limit.

Blood compensates for rounding when summing floating-point products
by default. Setting `options(matprod="blas")` enables pure Blood fused
multiply-add for products and trailing updates in LU and Cholesky.
This can change rounding and lose accuracy when large terms cancel.
Restore the default with `options(matprod="default")`.

On these seeded inputs, all six full results matched byte for byte
between serial and parallel Blood. The largest absolute difference
from GNU R was below 4.3e-14.
