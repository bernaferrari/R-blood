"""Time warmed loops inside each interpreter, excluding startup and setup."""
import argparse
import json
import math
import statistics
import subprocess
from pathlib import Path

from workloads import CASES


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
    parser.add_argument("--previous")
    parser.add_argument("--runs", type=int, default=9)
    args = parser.parse_args()
    commands = {"Blood": args.driver, "GNU R": args.rscript}
    if args.previous:
        commands["previous"] = args.previous
    results = {}
    for name, (data, op, count, _) in CASES.items():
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
