# Security & Formal Verification Policy

Report vulnerabilities via a Private Security Advisory on [danieljohnmorris/rattle-cli](https://github.com/danieljohnmorris/rattle-cli/security/advisories/new).

## Explicit AnTT Verification Boundary

| Layer | Status | Guarantees |
| :--- | :--- | :--- |
| `verify_cli.rt` (`#![total]`, `0 axioms`, `0 holes`) | **Formally Proved (3 targets + 5 neg mutations)** | Strict cursor progress (parser termination), short-flag collision detection, required-arg population iff `Ok`, `--` terminator & dash-flag classification, exact `--help` coverage. |
| `rattle_cli::laws` | **Proved & Executed Live** | Pure `#![total]` functions called directly by `Command::validate`, `Command::try_parse`, and `Command::render_help`. |
| `crates/core` (`rattle_cli`) | **Server-Verified on `maraca.dev` (`VERIFIED: yes`)** | Zero OS dependencies, zero `unsafe`, memory-safe Rattle string/slice parsing. |
