"""Time warmed loops inside each interpreter, excluding startup and setup."""
import argparse
import json
import math
import statistics
import subprocess
from pathlib import Path

from workloads import CASES
from dense import OPS


def matrix_cases(n):
    common = f"n<-{n}L;x<-matrix(runif(n*n,-1,1),n);"
    cases = {}
    for key, op in OPS.items():
        data = ("y<-matrix(runif(n*n,-1,1),n)" if key == "multiply"
                else "a<-x+t(x)+diag(2*n,n);b<-runif(n)")
        cases[key] = (common + data, op, 5 if key == "multiply" else 10, n)
        if key == "multiply":
            cases["multiply_blas"] = (common + data + ';options(matprod="blas")', op, 5, n)
    return cases


def sample(cmd, setup, warm, loop, gnu):
    if gnu:
        code = (f"{setup};{warm};t0<-proc.time()[3];{loop};"
                "elapsed<-(proc.time()[3]-t0)*1000;cat(elapsed,round(sum(z),5))")
        args = [cmd, "--vanilla", "-e", code]
    else:
        args = [cmd, setup, warm, loop]
    p = subprocess.run(args, capture_output=True, check=True)
    if p.stderr:
        raise RuntimeError(p.stderr.decode())
    ms, checksum = map(float, p.stdout.split())
    if not math.isfinite(ms) or ms <= 0:
        raise ValueError(ms)
    return ms, checksum


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("driver")
    parser.add_argument("rscript")
    parser.add_argument("output", type=Path)
    parser.add_argument("--runs", type=int, default=9)
    parser.add_argument("--matrix-size", type=int, help="time matrix products, solve and chol at this order")
    args = parser.parse_args()
    commands = {"Blood": args.driver, "GNU R": args.rscript}
    results = {}
    cases = matrix_cases(args.matrix_size) if args.matrix_size else CASES
    for name, (data, op, count, _) in cases.items():
        setup = "set.seed(42);" + data
        reps = count * 6
        warm = f"for(i in 1:3)z<-{op}"
        loop = f"for(i in 1:{reps})z<-{op}"
        times = {k: [] for k in commands}
        keys = list(commands)
        reference = None
        for _ in range(args.runs):
            for k in keys:
                ms, checksum = sample(commands[k], setup, warm, loop, k == "GNU R")
                if reference is None:
                    reference = checksum
                if not math.isclose(checksum, reference, rel_tol=1e-6, abs_tol=1e-5):
                    raise ValueError((name, k, checksum, reference))
                times[k].append(ms)
            keys = keys[1:] + keys[:1]
        medians = {k: round(statistics.median(t) / reps, 4) for k, t in times.items()}
        print(name, medians, flush=True)
        results[name] = dict(setup=setup, warm=warm, loop=loop, batch_ms=times,
                             median_ms_per_operation=medians)
        args.output.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
