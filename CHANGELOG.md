# Changelog

## [0.1.0] - 2026-12-20

### Added
- Declarative `Command` / `Arg` / nested `Subcommand` builder (`--flag`, `-f`, `-abc`, `--opt=val`, `--opt val`, repeated flags/options, defaults, positionals, `--` terminator, auto-generated `--help` and `--version`).
- Structured `ParseError` (`UnknownFlag`, `MissingValue`, `MissingRequired`, `UnknownSubcommand`, `UnexpectedPositional`, `HelpRequested`, `VersionRequested`, `InvalidSchema`).
- `#![total]` AnTT-proved kernel (`verify_cli.rt` + `proofs.antt`, `0 axioms`, `0 holes`) with 5 automated negative mutation tests across `arm64-macos`, `aarch64-linux` (0 LSE, `FROM scratch`), and `x86_64-linux`.
- Direct proof-to-code `rattle_cli::laws` invoked live during schema validation, token classification, parsing, and help generation.
- Flagship `examples/rg_like` demo, `maraca.dev` `VERIFIED: yes` seed, and multi-page documentation site.
