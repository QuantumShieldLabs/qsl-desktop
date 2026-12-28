"""Reject a return of Chrono after the lockfile exception was retired."""
import subprocess
import tomllib
from pathlib import Path


def check_exception(packages, tree):
    if any(p["name"] == "chrono" for p in packages):
        raise SystemExit("chrono returned to the lockfile")
    active = {line.split()[0] for line in tree.splitlines() if line.strip()}
    if "qsl-desktop-app" not in active or "chrono" in active:
        raise SystemExit("missing workspace root or active chrono dependency")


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
    print("Verified chrono is absent from the lock and active tree.")
