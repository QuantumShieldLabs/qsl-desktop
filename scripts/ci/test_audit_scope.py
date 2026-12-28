"""Offline controls for the reviewed Desktop dependencies."""
import copy
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
scope = runpy.run_path(str(Path(__file__).with_name("check_audit_scope.py")))


class AuditScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock = (ROOT / "Cargo.lock").read_bytes()
        with (ROOT / ".cargo/audit.toml").open("rb") as f:
            cls.policy = tomllib.load(f)
        cls.graph = json.loads(subprocess.check_output(
            ["cargo", "metadata", "--locked", "--format-version", "1", "--all-features"],
            cwd=ROOT
        ))

    def test_policy(self):
        scope["check_policy"](self.lock, self.policy)
        with self.assertRaisesRegex(SystemExit, "Lockfile changed"):
            scope["check_policy"](self.lock + b"\n", self.policy)
        for bad in ({"target": {}}, {"advisories": {"ignore": ["unexpected"]}},
                    {"advisories": {"ignore": [], "severity": "high"}},
                    {"advisories": {"ignore": ""}}):
            with self.assertRaisesRegex(SystemExit, "settings changed"):
                scope["check_policy"](self.lock, {**self.policy, **bad})

    def test_security_config(self):
        scope["check_config"](ROOT)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            config = root / "src-tauri/tauri.conf.json"
            config.parent.mkdir()
            data = json.loads((ROOT / "src-tauri/tauri.conf.json").read_bytes())
            data["app"]["security"]["capabilities"] = ["extra"]
            config.write_text(json.dumps(data))
            with self.assertRaisesRegex(SystemExit, "inline capabilities"):
                scope["check_config"](root)
            (config.parent / "tauri.linux.conf.json").write_text("{}")
            with self.assertRaisesRegex(SystemExit, "configuration files"):
                scope["check_config"](root)

    def test_window_capability(self):
        scope["check_capability"](ROOT)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cap = root / "src-tauri/capabilities/default.json"
            cap.parent.mkdir(parents=True)
            cap.write_text('{"permissions":["core:default"]}')
            with self.assertRaisesRegex(SystemExit, "permissions changed"):
                scope["check_capability"](root)
            (cap.parent / "additional.json").write_text("{}")
            with self.assertRaisesRegex(SystemExit, "files changed"):
                scope["check_capability"](root)

    def test_dependencies(self):
        scope["check_graph"](self.graph)
        packages = tomllib.loads(self.lock.decode())["package"]
        for name in scope["RETIRED"]:
            with self.assertRaisesRegex(SystemExit, "Retired dependency"):
                scope["check_packages"](packages + [{"name": name}], True)
        for field, value in (("version", "0.18.5"), ("source", None), ("checksum", "bad")):
            changed = copy.deepcopy(packages)
            next(p for p in changed if p["name"] == "glib")[field] = value
            with self.assertRaisesRegex(SystemExit, "changed"):
                scope["check_packages"](changed, True)
        with self.assertRaisesRegex(SystemExit, "duplicated"):
            scope["check_packages"](packages + [{"name": "glib"}], True)
        with self.assertRaisesRegex(SystemExit, "Incomplete"):
            scope["check_graph"]({**self.graph, "resolve": {"nodes": []}})

    def test_chrono(self):
        check = runpy.run_path(str(Path(__file__).with_name("check_chrono_exception.py")))["check_exception"]
        for packages, tree in (([{"name": "chrono"}], "qsl-desktop-app"),
                               ([], "qsl-desktop-app\nchrono"), ([], "")):
            with self.assertRaises(SystemExit):
                check(packages, tree)

    def test_packaged_targets(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            lib = root / "lib.rs"
            lib.write_text("pub fn ordinary() {}")
            missing = {"kind": ["test"], "src_path": str(root / "tests/serde.rs")}
            package = {"name": "web-time", "version": "1.1.0", "source": scope["REGISTRY"],
                       "manifest_path": str(root / "Cargo.toml"),
                       "targets": [{"kind": ["lib"], "src_path": str(lib)}, missing]}
            self.assertEqual(scope["check_sources"]([package]), 1)
            missing["kind"] = ["lib"]
            with self.assertRaisesRegex(SystemExit, "Unscanned target"):
                scope["check_sources"]([package])
            missing["kind"] = ["test"]
            (root / "tests").mkdir()
            Path(missing["src_path"]).write_text("// VariantStrIter")
            with self.assertRaisesRegex(SystemExit, "Iterator reference"):
                scope["check_sources"]([package])

    def test_source_references(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            package = {"manifest_path": str(root / "Cargo.toml"), "name": "sample"}
            code = root / "lib.rs"
            package["targets"] = [{"src_path": str(code)}]
            code.write_text("pub fn ordinary() {}")
            self.assertEqual(scope["check_sources"]([package]), 1)
            empty = root / "empty"
            empty.mkdir()
            absent = {"manifest_path": str(empty / "Cargo.toml"), "name": "empty",
                      "targets": [{"src_path": str(empty / "lib.rs")}]}
            with self.assertRaisesRegex(SystemExit, "Unscanned target"):
                scope["check_sources"]([package, absent])
            for token in ("VariantStrIter", "array_iter_str"):
                code.write_text(f"// {token}")
                with self.assertRaisesRegex(SystemExit, "Iterator reference"):
                    scope["check_sources"]([package])


if __name__ == "__main__":
    unittest.main()
