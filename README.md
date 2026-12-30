![R in Blood — a red blood cell drawn as a curved wireframe](assets/brand/header.png)

**R in Blood** is an independent R interpreter. Use `rblood`
to run R scripts, fit models and draw plots without installing GNU R or Rust.

## Get started

Install the [Blood toolchain manager](https://github.com/anomalyco/blood),
then build the interpreter from the repository root.

```sh
git clone https://github.com/bernaferrari/R-blood.git
cd R-blood
blood toolchain install 0.0.25
blood build --release -o ./rblood
```

Fit a linear model to the 32 cars in the bundled `mtcars` dataset.

```sh
./rblood -e 'fit <- lm(mpg ~ wt, mtcars); round(coef(fit), 4)'
```

```text
(Intercept)          wt
    37.2851     -5.3445
```

The model predicts **5.34 fewer miles per gallon** for every additional
1,000 pounds of weight. Both coefficients match GNU R to four decimal places.

For a larger example, run [models.R](examples/models.R) with
`./rblood examples/models.R`. It compares a decision tree and multinomial
regression on 30 held-out iris flowers, then fits a cubic spline to fuel
economy and weight.

## Draw a plot

This view of Mount Eden uses R’s built-in `volcano` dataset. The
[plotting script](examples/volcano.R) projects the elevation grid onto
the page and shades each face by height and slope.

[![Mount Eden’s crater and ridges drawn in a coral and gold mesh on dark plum](examples/volcano.png)](examples/volcano.R)

```sh
./rblood --export volcano.png volcano.png examples/volcano.R
```

Scripts write files in memory. With `--export`, the first path names the file
inside R and the second tells `rblood` where to save it on your machine.

More examples include a [density plot](examples/density.R), a
[sales heatmap with trend lines](examples/sales.R) and
[clustered data](examples/heatmap.R).

## How fast is it?

Large matrix products, linear solves and Cholesky factorizations use
[multiple CPU cores](GUIDE.md#multicore-matrices) automatically. Set
`RBLOOD_THREADS=1` for serial execution.

On an Apple M2 Max, R in Blood used **about half the CPU time** of GNU R
to fit the same linear model 1,000 times in one process. Each bar shows
the median of 11 runs and includes startup and exit.

[![Median CPU time in milliseconds for R in Blood and GNU R across startup, one fit and 1,000 fits](benchmarks/cpu.svg)](benchmarks/README.md)

<details>
<summary>Timings and benchmark method</summary>

| Work per process | R in Blood | GNU R 4.6.2 |
| --- | ---: | ---: |
| Start and print `1` | 13.6 ms | 106.7 ms |
| Fit `lm(mpg ~ wt, mtcars)` once | 14.2 ms | 110.9 ms |
| Fit it 1,000 times | 144.8 ms | 289.5 ms |

After two warmups, the [benchmark harness](benchmarks/) alternated which
interpreter ran first. Each printed the final coefficients once, and the
harness checked that the outputs were identical. See the [raw timings](benchmarks/results.json).

</details>

[Warmed benchmarks](benchmarks/README.md#sustained-throughput) exclude
startup and input generation. They cover vector operations, statistics and
[dense matrix operations](benchmarks/README.md#warmed-matrix-operations)
with both interpreters using automatic threading and then one thread.

## Compatibility

R in Blood implements part of R. Check the [known limits](GUIDE.md#known-limits)
before relying on a specific package or native extension.

| Test suite | Result |
| --- | --- |
| Shared conformance cases | 1,309 of 1,309 matched |
| Unit tests | 808 passed |
| Runtime fixtures | 110 exited successfully |
| Upstream R scripts | 68 exited successfully |

The upstream suite checks exit status only. Some network tests replay
captured responses. See the [validation report](migration/README.md#current-validation).

<details>
<summary>Run the tests</summary>

```sh
blood test --release
blood build rblood.verify.main --release -o ./verify
./verify > results.tsv
tail -n 1 results.tsv
```

The [test guide](tests/README.md) covers the runtime and upstream suites.

</details>

## Inside the interpreter

The [interpreter guide](GUIDE.md) covers debugging, package imports,
embedding and the object model.

| Source | Responsibility |
| --- | --- |
| [syntax](src/syntax/) | Parse R code and track source locations |
| [eval](src/eval/) | Resolve names, force promises and dispatch methods |
| [compiler](src/compiler/) | Compile expressions to bytecode |
| [sexp](src/sexp/) | Store R objects, attributes and shared references |
| [altrep](src/altrep/) | Keep ranges compact and materialize values on demand |
| [resources](src/resources/) | Trace reachable objects and run finalizers |
| [graphics](src/graphics/) | Render plots to PNG, SVG, PDF and other formats |

## Origins and license

This project began as the Blood port of [R-rust](https://github.com/bernaferrari/R-rust).
It builds and runs independently. The [GNU R sources](https://github.com/wch/r-source)
provide reference behavior, test inputs and datasets. See the [license](LICENSE)
and [data sources](assets/recommended/SOURCES.md).

[![A spiral galaxy with two luminous coral arms and a golden core, drawn in R in Blood](examples/galaxy.png)](examples/galaxy.R)

<details>
<summary>View the R code for the spiral galaxy</summary>

```r
# Render with ./rblood --export galaxy.png galaxy.png examples/galaxy.R
set.seed(42)
png("galaxy.png", width = 1600, height = 880, bg = "#0B0717")
par(mar = rep(0, 4), xaxs = "i", yaxs = "i")
plot(c(-1, 1), c(-0.55, 0.55), type = "n", axes = FALSE, ann = FALSE)

# Tilt the disk toward the viewer, then rotate it in the picture plane.
disk <- function(x, y, size, colour) {
    y <- 0.46 * y
    points(0.84*x - 0.23*y, 0.23*x + 0.84*y, pch = 16, cex = size, col = colour)
}

# Scatter points along two logarithmic arms.
arms <- function(n, spread, offset, size, colour) {
    r <- sqrt(runif(n)) * runif(n, 0.5, 1.18)
    angle <- 5 * log(r + 0.09) + 0.12*sin(13*r) - 0.61 +
             rep(c(0, pi), n/2) + offset + rnorm(n, 0, spread)
    r <- r + rnorm(n, 0, 0.014)
    disk(r*cos(angle), r*sin(angle), size, colour)
}

points(runif(2800, -1, 1), runif(2800, -0.55, 0.55),
       pch = 16, cex = runif(2800, 0.08, 0.3), col = "#FFEBD948")

# Layer translucent gas, a dark dust lane and individual stars.
arms(20000, 0.62, 0, 4, "#892B7C0D")
arms(20000, 0.35, 0, 2.1, "#FF402916")
arms(12000, 0.13, 0.08, 1.3, "#FF854624")
arms(9000, 0.12, -0.24, 1.4, "#120A243A")
arms(24000, 0.46, 0, 0.14, "#FFA87978")
arms(6000, 0.18, 0.04, 0.24, "#FFF0CACA")

# A dense, warm bulge at the centre.
for (i in 1:3) {
    width <- c(0.19, 0.088, 0.034)[i]
    colour <- c("#FF55280C", "#FFA34C16", "#FFF4BD38")[i]
    disk(rnorm(4000, 0, width), rnorm(4000, 0, width), 3/i, colour)
}

# A few foreground stars with halos and diffraction spikes.
x <- runif(25, -0.97, 0.97)
y <- runif(25, -0.53, 0.53)
s <- runif(25, 0.25, 1.22)
for (i in 1:12) {
    points(x, y, pch = 16, cex = 6*s*(13-i)/12, col = "#FF96630A")
}
segments(x - 0.015*s, y, x + 0.015*s, y, col = "#FFDBBC80")
segments(x, y - 0.023*s, x, y + 0.023*s, col = "#FFDBBC80")
points(x, y, cex = s, pch = 16, col = "#FFFADB")
dev.off()
```

</details>
