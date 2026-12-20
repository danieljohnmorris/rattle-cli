#!/usr/bin/env python3
# Copyright 2026 Daniel Morris
# SPDX-License-Identifier: Apache-2.0
"""CI & guardrail verification script for `rattle-cli`."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LOC = 1000
BANNED_RT = ["Pin::new_unchecked", "get_unchecked_mut", "Waker::from_raw", "RawWaker"]
BANNED_ANTT = ["sorry", "admit", "postulate"]


def main() -> None:
    seed = tomllib.loads((ROOT / "Seed.toml").read_text(encoding="utf-8"))
    ver = seed["seed"]["version"]
    for rel in ["Seed.toml", "crates/core/Seed.toml", "Rattle.toml", "maraca.toml", "snekpm.toml"]:
        p = ROOT / rel
        assert p.exists(), f"missing {rel}"
        d = tomllib.loads(p.read_text(encoding="utf-8"))
        v = d.get("seed", d.get("package", {})).get("version")
        assert v == ver, f"{rel} version {v} != {ver}"
    assert (ROOT / "rattlebell.json").exists()
    assert (ROOT / "MODULE.bazel").exists() and (ROOT / "crates/core/BUILD.bazel").exists()
    rs = list((ROOT / "crates").rglob("*.rs")) + list((ROOT / "examples").rglob("*.rs"))
    assert not rs, f"found .rs files: {rs}"

    loc = 0
    for rt in sorted((ROOT / "crates/core/src").rglob("*.rt")):
        lines = rt.read_text(encoding="utf-8").splitlines()
        loc += len(lines)
        for i, line in enumerate(lines, 1):
            code = line.split("//", 1)[0]
            for tok in BANNED_RT:
                assert tok not in code, f"banned {tok} in {rt}:{i}"
    assert loc <= MAX_LOC, f"crates/core is {loc} LOC > {MAX_LOC}"

    for antt in sorted((ROOT / "crates").rglob("*.antt")):
        for line in antt.read_text(encoding="utf-8").splitlines():
            words = line.split("--", 1)[0].split()
            for tok in BANNED_ANTT:
                assert tok not in words, f"banned {tok} in {antt}"
    print(f"[ci] PASS: rattle-cli v{ver} ({loc}/{MAX_LOC} LOC, all manifests valid, 0 banned tokens, 0 .rs roots)")


if __name__ == "__main__":
    main()
