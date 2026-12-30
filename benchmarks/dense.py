"""Compare dense matrix scripts in fresh processes, including startup."""

import argparse
import json
import math
import platform
import statistics
import struct
import subprocess
import tempfile
import time
from pathlib import Path

OPS = {"multiply": "x %*% y", "solve": "solve(a,b)", "chol": "chol(a)"}
WARMUPS, RUNS = 2, 11


def script(op, n, reps, export):
    setup = f"set.seed(42);n<-{n}L;x<-matrix(runif(n*n,-1,1),n);"
    if op == "multiply":
        setup += "y<-matrix(runif(n*n,-1,1),n);"
    else:
        setup += "a<-x+t(x)+diag(2*n,n);b<-runif(n);"
    output = ('writeBin(as.double(z),"out.bin",size=8,endian="little")'
              if export else "cat(round(sum(z),5))")
    return setup + f"for (i in seq_len({reps}L)) z<-{OPS[op]};" + output


def run(command, code, export=False):
    with tempfile.TemporaryDirectory() as tmp:
        args = list(command)
        dest = Path(tmp, "out.bin")
        if export and "--vanilla" not in args:
            args.extend(["--export", "out.bin", str(dest)])
        args.extend(["-e", code])
        start = time.perf_counter_ns()
        p = subprocess.run(args, cwd=tmp, capture_output=True, check=True)
        elapsed = (time.perf_counter_ns() - start) / 1e6
        if p.stderr:
            raise RuntimeError(p.stderr.decode())
        return elapsed, dest.read_bytes() if export else float(p.stdout)


def validate(commands, op, n):
    code = script(op, n, 1, True)
    values = {k: run(cmd, code, True)[1] for k, cmd in commands.items()}
    if "previous" in values and values["previous"] != values["Blood"]:
        raise ValueError(f"{op} differs from the previous build")
    count = n if op == "solve" else n*n
    actual = struct.unpack(f"<{count}d", values["Blood"])
    reference = struct.unpack(f"<{count}d", values["GNU R"])
    for i, (a, b) in enumerate(zip(actual, reference)):
        if not math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-11):
            raise ValueError((op, i, a, b))
    return max(abs(a-b) for a, b in zip(actual, reference))


def measure(commands, code):
    samples = {name: [] for name in commands}
    order = list(commands)
    for i in range(-WARMUPS, RUNS):
        checksums = []
        for name in order:
            elapsed, checksum = run(commands[name], code)
            checksums.append(checksum)
            if i >= 0:
                samples[name].append(elapsed)
        if not all(math.isclose(v, checksums[0], rel_tol=0, abs_tol=1e-5)
                   for v in checksums):
            raise ValueError(checksums)
        order = order[1:] + order[:1]
    return samples


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rblood", type=Path)
    parser.add_argument("rscript", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--size", type=int, default=384)
    args = parser.parse_args()
    commands = {"Blood": [str(args.rblood.resolve())],
                "GNU R": [str(args.rscript.absolute()), "--vanilla"]}
    if args.previous:
        commands["previous"] = [str(args.previous.resolve())]
    info = subprocess.check_output(commands["GNU R"] + [
        "-e", 'cat(R.version.string,extSoftVersion()["BLAS"],La_library(),sep="\\n")'
    ], text=True).splitlines()
    result = dict(size=args.size, platform=platform.platform(), reference=info,
                  warmups=WARMUPS, runs=RUNS, cases={})
    for op in OPS:
        error = validate(commands, op, args.size)
        for reps in (5, 25):
            group = {k: v for k, v in commands.items() if reps == 5 or k != "previous"}
            code = script(op, args.size, reps, False)
            samples = measure(group, code)
            medians = {k: round(statistics.median(v), 3) for k, v in samples.items()}
            print(op, reps, medians, flush=True)
            result["cases"][f"{op}-{reps}"] = dict(
                code=code, max_abs_error=error, median_ms=medians, wall_ms=samples)
            args.destination.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
