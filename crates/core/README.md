# rattle_cli

Zero-dependency, AnTT-verified declarative CLI & subcommand parser for Rattle (`clap`-style API).

- Proved token classification (`--` terminator discipline), monotonic parser stepping, duplicate-flag conflict detection, required-arg completeness, and short-flag slot mapping (`0` axioms, `0` proof holes).
- Supports short/long flags, `--key=value` options, defaults, required positionals, subcommands, and generated `--help` output.
- Zero C, zero `unsafe`.
