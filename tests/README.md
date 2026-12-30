# Test inputs

Run the commands from the repository root. The [conformance cases](conformance/)
and [runtime scripts](runtime/) come from [the original comparison tree](https://github.com/bernaferrari/R-rust/tree/563a8e5b1).
The datasets archive in `assets/datasets/values.rds` comes from that tree's
[dataset collection](https://github.com/bernaferrari/R-rust/tree/563a8e5b1/crates/r-base/src/assets/datasets).
The verifier checks output and expected errors. The runtime driver checks
that scripts complete in separate sessions.

```sh
blood build --release -o ./rblood
blood build rblood.upstream.main --release -o ./rblood-upstream
sh migration/runtime.sh
```

The [upstream corpus](upstream-r/vendor/) preserves GNU R's test directory at
[bac583951](https://github.com/wch/r-source/tree/bac583951b728e97b9786804d3b4081f0fe18df5/tests).
See its [file checksums](upstream-r/inventory.tsv). This suite also needs
GNU R's documentation and example files. Set `R_SOURCE` to that source tree
and `R_HTTP_CACHE` to the directory prepared by
[the capture script](../migration/capture-http.sh), then run
`sh migration/upstream.sh`. The upstream suite checks exit status.
See the [validation notes](../migration/README.md#current-validation) for coverage.
