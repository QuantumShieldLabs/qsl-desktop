"""Guard the reviewed Desktop lock and reject exceptions or retired dependencies."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib


LOCK_SHA256 = "3531e73978964a94c2411d506104d7b8da9e0f4a27a1bff2dae79599e4d6fcf3"
REGISTRY = "registry+https://github.com/rust-lang/crates.io-index"
PINS = {
    "glib": ("0.22.11", "c9c4cbf1972a07741ae5ce9b23a582a90efc69745fc713f8b037b8d962f604da"),
    "gtk": ("0.19.0", "a86cafafc177054a1d555a0b302044d2b5f82e1c1e23d152a7ba252dc6bfced0"),
    "tao": ("0.38.0", "018765afffb658648fbdfa825af8f117ceee0499296811802d8359663932e7b7"),
    "tauri": ("2.13.1", "f32140a0823ba467697848cbe41f0b5dd1f90daf82bcef4ac35f37c59ad220cf"),
    "webkit2gtk": ("3.1.0", "96c626604de3cf25b809e97bdb771509428fbfa6f0b9ed45ef2e8eacedeee3c8"),
    "wry": ("0.58.2", "a9fadb3ce0a4ec6f7acddf364af8bbf14f5a1e532e5d5eed3b8141cdd3b3a774"),
}
RETIRED = {"proc-macro-error", "proc-macro-error-attr", "chrono"}
ITERATOR = re.compile(rb"\b(?:VariantStrIter|array_iter_str)\b")


def require(ok, reason):
    if not ok:
        raise SystemExit(f"Desktop dependency review required. {reason}")


def check_packages(packages, check_hash):
    require(not any(p["name"] in RETIRED for p in packages), "Retired dependency returned.")
    for name, (version, checksum) in PINS.items():
        selected = [p for p in packages if p["name"] == name]
        require(len(selected) == 1, f"{name} missing or duplicated.")
        p = selected[0]
        require(p["version"] == version and p.get("source") == REGISTRY,
                f"{name} identity changed.")
        if check_hash:
            require(p.get("checksum") == checksum, f"{name} checksum changed.")


def check_config(root):
    app = root / "src-tauri"
    config = app / "tauri.conf.json"
    configs = [p for p in app.iterdir() if p.name.lower().startswith("tauri")
               and p.suffix.lower() in {".json", ".json5", ".toml"}]
    require(configs == [config], "Tauri configuration files changed.")
    settings = json.loads(config.read_bytes())
    require(settings["app"]["security"] == {'csp': "default-src 'self'; style-src 'self' 'unsafe-inline'"},
            "Security policy or inline capabilities changed.")


def check_capability(root):
    folder = root / "src-tauri/capabilities"
    require(sorted(folder.iterdir()) == [folder / "default.json"], "Capability files changed.")
    require(hashlib.sha256((folder / "default.json").read_bytes()).hexdigest()
            == "0578f80ff674a8770b51c247dc4a37077d64cfe0ae2166ed03435bca7c2a536c", "Main window permissions changed.")


def check_policy(lock, policy):
    require(hashlib.sha256(lock).hexdigest() == LOCK_SHA256, "Lockfile changed.")
    require(policy == {"advisories": {"ignore": []}}, "Audit settings changed.")
    check_packages(tomllib.loads(lock.decode())["package"], True)


def check_graph(graph):
    packages = graph["packages"]
    require({n["id"] for n in graph["resolve"]["nodes"]} == {p["id"] for p in packages},
            "Incomplete resolution.")
    check_packages(packages, False)


def check_sources(packages):
    count = 0
    for package in packages:
        if package["name"] == "glib":
            continue  # the reviewed crate itself defines the iterator
        root = Path(package["manifest_path"]).parent
        require(root.is_dir(), f"Missing source for {package['name']}.")
        targets = set()
        for target in package["targets"]:
            path = Path(target["src_path"])
            # The locked web-time archive declares two unpublished dev files.
            # Still read them if present. Require every library and build input.
            if (package["name"] == "web-time" and package["version"] == "1.1.0"
                    and package["source"] == REGISTRY and not path.exists()
                    and (tuple(target["kind"]), path) in {
                        (("example",), root / "benches/benchmark.rs"),
                        (("test",), root / "tests/serde.rs"),
                    }):
                continue
            targets.add(path)
        require(targets, f"No declared sources for {package['name']}.")
        for folder, dirs, files in os.walk(root, onerror=raise_io_error):
            dirs[:] = [d for d in dirs if d not in {".git", "target"}]
            for name in files:
                if name.endswith(".rs"):
                    path = Path(folder, name)
                    require(not ITERATOR.search(path.read_bytes()),
                            f"Iterator reference in {package['name']}/{path.relative_to(root)}.")
                    targets.discard(path)
                    count += 1
        require(not targets, f"Unscanned target source for {package['name']}.")
    require(count > 0, "No Rust sources read.")
    return count


def raise_io_error(error):
    raise error


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    check_config(root)
    check_capability(root)
    with (root / ".cargo/audit.toml").open("rb") as config:
        check_policy((root / "Cargo.lock").read_bytes(), tomllib.load(config))
    meta = subprocess.check_output(
        ["cargo", "metadata", "--locked", "--format-version", "1", "--all-features"], cwd=root
    )
    graph = json.loads(meta)
    check_graph(graph)
    count = check_sources(graph["packages"])
    print(f"Verified reviewed dependencies and zero exceptions across {count} Rust files.")
