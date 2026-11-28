"""Bound the Desktop chrono advisory exception to its reviewed inactive edge."""

import subprocess
import tomllib
from pathlib import Path


def check_exception(packages, tree):
    chrono = [p for p in packages if p["name"] == "chrono"]
    if not chrono:
        raise SystemExit("chrono left the lockfile; retire RUSTSEC-2026-0543 and its guard")
    registry = "registry+https://github.com/rust-lang/crates.io-index"
    if [(p["version"], p.get("source")) for p in chrono] != [("0.4.45", registry)]:
        raise SystemExit("the locked chrono package changed; review RUSTSEC-2026-0543")

    parents = [
        (p["name"], p["version"], p.get("source"))
        for p in packages
        if any(dep.split()[0] == "chrono" for dep in p.get("dependencies", []))
    ]
    if parents != [("serde_with", "3.21.0", registry)]:
        raise SystemExit("the locked dependency on chrono changed; review RUSTSEC-2026-0543")

    active = {line.split()[0] for line in tree.splitlines() if line.strip()}
    if not {"qsl-desktop-app", "serde_with"} <= active:
        raise SystemExit("the resolved tree is missing the workspace or the expected parent")
    if "chrono" in active:
        raise SystemExit("chrono is active; the lockfile-only exception no longer applies")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    with (root / "Cargo.lock").open("rb") as lock:
        packages = tomllib.load(lock)["package"]
    tree = subprocess.run(
        ["cargo", "tree", "--workspace", "--locked", "--all-features", "--target", "all",
         "--edges", "normal,build,dev", "--prefix", "none", "--format", "{p}", "--color", "never"],
        cwd=root, check=True, stdout=subprocess.PIPE, text=True,
    ).stdout
    check_exception(packages, tree)
    print("Verified chrono is locked only through serde_with and absent from the active tree.")
