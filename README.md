<p align="center">
  <img src="docs/assets/banner.svg" alt="rattle-cli v0.2.0 architecture banner" width="980">
</p>

<p align="center">
  <a href="https://danieljohnmorris.github.io/rattle-cli/"><img src="https://img.shields.io/badge/docs-rattle--cli-C25120?style=flat-square" alt="Docs"></a>
  <a href="https://maraca.dev/#/seeds/rattle_cli"><img src="https://maraca.dev/badge/rattle_cli.svg" alt="rattle_cli proof"></a>
  <a href="https://maraca.dev/#/seeds/rattle_cli"><img src="https://maraca.dev/badge/rattle_cli.svg?metric=score" alt="rattle_cli score"></a>
  <img src="https://img.shields.io/badge/AnTT-0%20axioms%20%7C%205%2F5%20neg%20tests-1B6B4A?style=flat-square" alt="AnTT Verified">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue?style=flat-square" alt="Apache-2.0">
</p>

# `rattle-cli`

**`clap` for Rattle** — a zero-dependency, pure-Rattle, `#![total]` AnTT-verified declarative CLI & subcommand parser supporting `arm64-macos`, `aarch64-linux` (0 ARMv8.1 LSE, `FROM scratch`), and `x86_64-linux`.

- **Documentation site:** [danieljohnmorris.github.io/rattle-cli](https://danieljohnmorris.github.io/rattle-cli/)
- **Registry (`maraca.dev`):** `maraca add rattle_cli` (`VERIFIED: yes`)

## Features

- Declarative `Command` / `Arg` / nested `Subcommand` builder (`--flag`, `-f`, `-abc`, `-vvv`, `--opt=val`, `--opt val`, `-o val`, `-o=val`, `-oval`, defaults, repeated options, positionals).
- Strict `--` end-of-options terminator (`-- -weird-file.rt` parsed strictly as positional).
- Automatic `--help` / `-h` and `--version` / `-V` rendering covering 100% of registered args & subcommands.
- Structured `ParseError` (`UnknownFlag`, `MissingValue`, `MissingRequired`, `UnknownSubcommand`, `UnexpectedPositional`, `HelpRequested`, `VersionRequested`, `InvalidSchema`).
- Direct proof-to-code `rattle_cli::laws` checked by AnTT (`0 axioms`, `0 holes`, `5/5` automated negative mutation tests rejected).

## Quickstart

```rattle
use rattle_cli::{Arg, Command};

let app = Command::new("rg-like")
    .version("0.1.0")
    .about("Fast verified pattern search")
    .arg(Arg::flag("verbose").short(b'v').multiple(true).help("Increase verbosity"))
    .arg(Arg::option("threads").short(b'j').default_value("4").value_name("N"))
    .subcommand(
        Command::new("search")
            .about("Search files for a literal pattern")
            .arg(Arg::flag("ignore-case").short(b'i'))
            .arg(Arg::positional("pattern").required(true))
            .arg(Arg::positional("paths").multiple(true)),
    );

let matches = app.try_parse_strs(&["-vv", "search", "-i", "AnTT", "--", "-weird.rt"])?;
```

## Formal Verification (`0 axioms`, `0 holes`)

```bash
python3 scripts/prove.py --target arm64-macos --negative
python3 scripts/prove.py --target aarch64-linux --negative
python3 scripts/prove.py --target x86_64-linux --negative
```

| Proved Invariant (`verify_cli.rt`) | Negative Mutation Guard | Status |
| :--- | :--- | :---: |
| Parser cursor strict progress (`parser_step`) | `parser-non-terminating` | Rejected |
| Short-flag uniqueness (`register_flag_bit`) | `duplicate-short-flag-allowed` | Rejected |
| Required-arg population (`required_args_satisfied`) | `missing-required-returns-ok` | Rejected |
| `--` terminator & dash-flag discipline (`classify_token`) | `dashdash-ignored` | Rejected |
| Complete `--help` coverage (`help_coverage_complete`) | `help-drops-arg` | Rejected |

---

### Rattle Verified Stack

| Project | Role | Docs |
| :--- | :--- | :--- |
| **[`rattle-async`](https://github.com/danieljohnmorris/rattle-async)** | 6-mode, inline-reactor, AnTT-verified async runtime | [docs](https://danieljohnmorris.github.io/rattle-async/) |
| **[`rattle-cli`](https://github.com/danieljohnmorris/rattle-cli)** | Zero-dep AnTT-proved CLI & subcommand parser | [docs](https://danieljohnmorris.github.io/rattle-cli/) |
| **[`rattle-tls`](https://github.com/danieljohnmorris/rattle-tls)** | Pure-Rattle AnTT-verified TLS 1.3 (RFC 8446) | [docs](https://danieljohnmorris.github.io/rattle-tls/) |
| **[`rattle-h2`](https://github.com/danieljohnmorris/rattle-h2)** | Pure-Rattle AnTT-verified HTTP/2 (RFC 9113) & WebSocket | [docs](https://danieljohnmorris.github.io/rattle-h2/) |
