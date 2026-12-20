#!/usr/bin/env python3
# Copyright 2026 Daniel Morris
# SPDX-License-Identifier: Apache-2.0
"""AnTT theorem + verdict driver and automated 5-mutation negative proof harness for `rattle-cli`."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RATTLE = Path(os.environ.get("RATTLE_ROOT", "/Users/dan/code/rattle"))

NEGATIVE_MUTATIONS = [
    ("parser-non-terminating", "let next_pos = pos + consumed;", "let next_pos = pos;"),
    ("duplicate-short-flag-allowed", "FlagRegStep { next_seen: 1, conflict: 1 }", "FlagRegStep { next_seen: 1, conflict: 0 }"),
    ("missing-required-returns-ok", "if required_present == required_total { 1 } else { 0 }", "if required_present == required_total { 1 } else { 1 }"),
    ("dashdash-ignored", "if after_dashdash == 1 {\n        TOK_POSITIONAL", "if after_dashdash == 1 {\n        TOK_LONG"),
    ("help-drops-arg", "if rendered == registered { 1 } else { 0 }", "if rendered <= registered { 1 } else { 0 }"),
]


def run_prove(source: Path, proof: Path, output: Path, crate_name: str, target: str, rattle_root: Path, threads: int, expect_fail: bool = False) -> bool:
    prove_script = rattle_root / "rattle" / "bootstrap" / "macos" / "prove_macos.py"
    rattle_bin = rattle_root / "build" / "rattle"
    logic_cache = rattle_root / "build" / "logic-cache"
    work_dir = ROOT / "build" / "verify" / f"{crate_name}-{target}"
    work_dir.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    cmd = [
        sys.executable, str(prove_script),
        "--rattle", str(rattle_bin),
        "--logic-cache", str(logic_cache),
        "--work", str(work_dir),
        "--crate-name", crate_name,
        "--target", target,
        "-j", str(threads),
        "--proof", f"Lib.antt={proof.resolve()}",
        str(source.resolve()),
        str(output.resolve()),
    ]
    res = subprocess.run(cmd, capture_output=expect_fail, text=True)
    if expect_fail:
        rejected = res.returncode != 0 and not output.exists()
        if rejected:
            print(f"[negative-proof] PASS: AnTT rejected mutated `{crate_name}` (exit={res.returncode}, no binary emitted)")
            return True
        print(f"[negative-proof] FAIL: AnTT unexpectedly accepted mutated `{crate_name}`!", file=sys.stderr)
        print(res.stdout + res.stderr, file=sys.stderr)
        return False
    if res.returncode != 0:
        raise SystemExit(res.returncode)
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default="arm64-macos", choices=["arm64-macos", "aarch64-linux", "x86_64-linux"])
    ap.add_argument("--negative", action="store_true")
    ap.add_argument("-j", "--threads", type=int, default=8)
    args = ap.parse_args()

    src = ROOT / "crates" / "core" / "tests" / "verify_cli.rt"
    proof = ROOT / "crates" / "core" / "tests" / "proofs.antt"
    out = ROOT / "build" / f"rattle_cli_verify-{args.target}"
    run_prove(src, proof, out, "rattle_cli_verify", args.target, DEFAULT_RATTLE, args.threads, expect_fail=False)

    if args.negative:
        text = src.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory(prefix="rattle-cli-neg-") as tmp:
            for label, old, new in NEGATIVE_MUTATIONS:
                assert old in text, f"mutation target missing: {label}"
                mut = Path(tmp) / f"{label}.rt"
                mut_out = Path(tmp) / f"{label}.bin"
                mut.write_text(text.replace(old, new, 1), encoding="utf-8")
                print(f"[negative-proof] testing mutation `{label}` ...", flush=True)
                if not run_prove(mut, proof, mut_out, f"neg_{label}", args.target, DEFAULT_RATTLE, args.threads, expect_fail=True):
                    raise SystemExit(1)
        print(f"[negative-proof] ALL {len(NEGATIVE_MUTATIONS)}/{len(NEGATIVE_MUTATIONS)} NEGATIVE MUTATIONS REJECTED FOR {args.target}!")


if __name__ == "__main__":
    main()
