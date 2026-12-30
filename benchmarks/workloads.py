"""Time vector operations, matrix statistics and symmetric eigenvalues."""

import argparse
import json
import math
import platform
import statistics
import struct
from pathlib import Path

from dense import RUNS, WARMUPS, measure, run

# Generate the data once per fresh process. Compare every element before
# timing, since a checksum alone cannot catch an incorrect permutation.
CASES = {
    "covariance": ("x<-matrix(runif(100000),1000)", "cov(x)", 8, 10000),
    "correlation": ("x<-matrix(runif(100000),1000)", "cor(x)", 8, 10000),
    "eigenvalues": ("x<-matrix(runif(256*256),256);a<-x+t(x)",
                    "eigen(a,symmetric=TRUE,only.values=TRUE)$values", 3, 256),
    "order": ("x<-runif(100000)", "order(x)", 10, 100000),
    "sort": ("x<-runif(100000)", "sort(x)", 10, 100000),
    "mean": ("x<-runif(500000)", "mean(x)", 50, 1),
    "arithmetic": ("x<-runif(200000)", "x*x+3*x-1", 25, 200000),
}


def validate(commands, name, expr, size):
    code = expr + ';writeBin(as.double(z),"out.bin",size=8,endian="little")'
    raw = {key: run(cmd, code, True)[1] for key, cmd in commands.items()}
    if "previous" in raw and name != "eigenvalues" and raw["Blood"] != raw["previous"]:
        raise ValueError(f"{name} differs from previous Blood output")
    actual = struct.unpack(f"<{size}d", raw["Blood"])
    reference = struct.unpack(f"<{size}d", raw["GNU R"])
    for i, (a, b) in enumerate(zip(actual, reference)):
        if not math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-11):
            raise ValueError((name, i, a, b))
    return max(abs(a-b) for a, b in zip(actual, reference))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rblood", type=Path)
    parser.add_argument("rscript", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--extended", action="store_true",
                        help="repeat each operation five times as often")
    args = parser.parse_args()
    commands = {"Blood": [str(args.rblood.resolve())],
                "GNU R": [str(args.rscript.absolute()), "--vanilla"]}
    if args.previous:
        commands["previous"] = [str(args.previous.resolve())]
    results = dict(platform=platform.platform(), warmups=WARMUPS, runs=RUNS, cases={})
    for name, (setup, op, reps, size) in CASES.items():
        if args.extended:
            reps *= 5
        setup = f"set.seed(42);{setup};"
        error = validate(commands, name, setup + "z<-" + op, size)
        code = setup + f"for(i in 1:{reps})z<-{op};cat(round(sum(z),5))"
        samples = measure(commands, code)
        medians = {k: round(statistics.median(v), 3) for k, v in samples.items()}
        print(name, medians, flush=True)
        results["cases"][name] = dict(code=code, max_abs_error=error,
                                      median_ms=medians, wall_ms=samples)
        args.destination.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
