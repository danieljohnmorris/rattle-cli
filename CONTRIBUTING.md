# Contributing to `rattle-cli`

Every contribution to `rattle-cli` adheres to the Rattle Verified Stack engineering standard:
1. Plain `.rt` crate roots only (0 `.rs` files).
2. `crates/core` strictly `<= 1,000 LOC` and **zero OS dependencies** (`python3 scripts/ci_check.py`).
3. Zero `unsafe` pinning, zero C code, zero FFI axioms, stock Rattle `0.1.0` / `maraca.dev` compatibility.
4. Zero proof cheating: every proved invariant in `verify_cli.rt` must pass AnTT (`0 axioms`, `0 holes`) across all 3 targets and be guarded by automated negative mutation tests in `scripts/prove.py`.
