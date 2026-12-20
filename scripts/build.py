#!/usr/bin/env python3
# Copyright 2026 Daniel Morris
# SPDX-License-Identifier: Apache-2.0
"""Cross-target fast incremental + whole-graph build driver for `rattle-cli`."""

import argparse
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RATTLE = Path(os.environ.get("RATTLE_ROOT", "/Users/dan/code/rattle"))
LIBRARY_CRATES = "core,os,access,heap,global,alloc,std"
STD_ORDER = ["core", "os", "global", "access", "alloc", "heap", "std"]
STD_SPEC = [
    ("core", "core/src/lib.rt", []),
    ("os", "os/src/lib.rt", ["core"]),
    ("global", "global/src/lib.rt", ["core"]),
    ("access", "access/src/lib.rt", ["core", "os"]),
    ("alloc", "alloc/src/lib.rt", ["core", "global"]),
    ("heap", "heap/src/lib.rt", ["core", "os", "access", "alloc"]),
    ("std", "std/src/lib.rt", ["core", "os", "access", "heap", "global", "alloc"]),
]


def get_stdlib_cache(rattle_root: Path, rattle_bin: Path, threads: int) -> Path:
    shared = Path("/Users/dan/code/rattle-async/build/stdlib-cache")
    if shared.exists() and all((shared / f"{c}.mir").exists() for c in STD_ORDER):
        return shared
    cache = ROOT / "build" / "stdlib-cache"
    cache.mkdir(parents=True, exist_ok=True)
    if all((cache / f"{c}.mir").exists() for c in STD_ORDER):
        return cache
    cwd = rattle_root / "rattle"
    for name, rel, deps in STD_SPEC:
        flags = []
        for d in deps:
            flags += ["--interface", str(cache / f"{d}.interface"), "--codegen-interface", str(cache / f"{d}.rtc")]
        subprocess.run([str(rattle_bin), "interface", "--library-crates", LIBRARY_CRATES, "--threads", str(threads),
                        "--crate-name", name, "--output", str(cache / f"{name}.interface"),
                        "--codegen-output", str(cache / f"{name}.rtc"), *flags, str(cwd / "library" / rel)], cwd=cwd, check=True)
        subprocess.run([str(rattle_bin), "mir", "--library-crates", LIBRARY_CRATES, "--threads", str(threads),
                        "--crate-name", name, "--output", str(cache / f"{name}.mir"), *flags, str(cwd / "library" / rel)], cwd=cwd, check=True)
    return cache


def build_fast_arm64(entry: Path, output: Path, target: str, rattle_root: Path, rattle_bin: Path, threads: int) -> None:
    std_cache = get_stdlib_cache(rattle_root, rattle_bin, threads)
    work = ROOT / "build" / "fast-mir"
    work.mkdir(parents=True, exist_ok=True)
    cwd = rattle_root / "rattle"
    t0 = time.monotonic()

    # Build rattle_cli crate interface + MIR if stale
    lib_root = ROOT / "crates" / "core" / "src" / "lib.rt"
    newest = max(p.stat().st_mtime for p in (ROOT / "crates" / "core" / "src").rglob("*.rt"))
    cli_if = work / "rattle_cli.interface"
    cli_rtc = work / "rattle_cli.rtc"
    cli_mir = work / "rattle_cli.mir"
    std_flags = [
        "--interface", str(std_cache / "core.interface"), "--codegen-interface", str(std_cache / "core.rtc"),
        "--interface", str(std_cache / "std.interface"), "--codegen-interface", str(std_cache / "std.rtc"),
    ]
    if not (cli_if.exists() and cli_rtc.exists() and cli_mir.exists() and cli_mir.stat().st_mtime >= newest):
        subprocess.run([str(rattle_bin), "interface", "--library-crates", LIBRARY_CRATES, "--threads", str(threads),
                        "--crate-name", "rattle_cli", "--output", str(cli_if), "--codegen-output", str(cli_rtc),
                        *std_flags, str(lib_root.resolve())], cwd=cwd, check=True)
        subprocess.run([str(rattle_bin), "mir", "--library-crates", LIBRARY_CRATES, "--threads", str(threads),
                        "--crate-name", "rattle_cli", "--output", str(cli_mir),
                        *std_flags, str(lib_root.resolve())], cwd=cwd, check=True)

    app_name = entry.stem
    app_mir = work / f"{app_name}-{target}.mir"
    app_flags = [*std_flags, "--interface", str(cli_if), "--codegen-interface", str(cli_rtc)]
    subprocess.run([str(rattle_bin), "mir", "--library-crates", LIBRARY_CRATES, "--threads", str(threads),
                    "--crate-name", app_name, "--output", str(app_mir), *app_flags, str(entry.resolve())], cwd=cwd, check=True)

    output.parent.mkdir(parents=True, exist_ok=True)
    mirs = [str(std_cache / f"{c}.mir") for c in STD_ORDER] + [str(cli_mir), str(app_mir)]
    subprocess.run([str(rattle_bin), "arm64-link", "--unproved", "--target", target, "--crate-name", app_name, "--output", str(output.resolve()), *mirs], cwd=cwd, check=True)
    print(f"[build:fast] {app_name} -> {output} ({output.stat().st_size:,} bytes in {time.monotonic() - t0:.2f}s, target={target})")


def build_whole(entry: Path, output: Path, target: str, rattle_root: Path, rattle_bin: Path, threads: int, o3: bool) -> None:
    cwd = rattle_root / "rattle"
    lib = cwd / "library"
    t0 = time.monotonic()
    output.parent.mkdir(parents=True, exist_ok=True)
    lib_root = ROOT / "crates" / "core" / "src" / "lib.rt"
    specs = [
        f"core={lib / 'core/src/lib.rt'}",
        f"os={lib / 'os/src/lib.rt'},core",
        f"global={lib / 'global/src/lib.rt'},core",
        f"access={lib / 'access/src/lib.rt'},core,os",
        f"alloc={lib / 'alloc/src/lib.rt'},core,global",
        f"heap={lib / 'heap/src/lib.rt'},core,os,access,alloc",
        f"std={lib / 'std/src/lib.rt'},core,os,access,heap,global,alloc",
        f"rattle_cli={lib_root.resolve()},core,std",
        f"{entry.stem}={entry.resolve()},core,std,rattle_cli",
    ]
    cmd = [
        str(rattle_bin), "build", "--unproved", "--target", target,
        "--crate-name", entry.stem, "--output", str(output.resolve()),
        "--threads", str(threads), "--library-crates", LIBRARY_CRATES,
    ]
    if o3:
        cmd.append("-O3")
    cmd.extend(specs)
    subprocess.run(cmd, cwd=cwd, check=True)
    print(f"[build:whole] {entry.stem} -> {output} ({output.stat().st_size:,} bytes in {time.monotonic() - t0:.2f}s, target={target})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("entry", type=Path)
    ap.add_argument("--target", default="arm64-macos", choices=["arm64-macos", "aarch64-linux", "x86_64-linux"])
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--o3", action="store_true")
    ap.add_argument("-j", "--threads", type=int, default=8)
    args = ap.parse_args()
    rattle_bin = DEFAULT_RATTLE / "build" / "rattle"
    if args.target in ("arm64-macos", "aarch64-linux") and not args.o3:
        build_fast_arm64(args.entry, args.output, args.target, DEFAULT_RATTLE, rattle_bin, args.threads)
    else:
        build_whole(args.entry, args.output, args.target, DEFAULT_RATTLE, rattle_bin, args.threads, args.o3)


if __name__ == "__main__":
    main()
