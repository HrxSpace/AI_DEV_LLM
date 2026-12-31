#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""packctl 单元测试（不安装任何包、不创建 venv）。

运行：python -m unittest discover -s packs/tests -v
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

PACKS_DIR = Path(__file__).resolve().parents[1]
if str(PACKS_DIR) not in sys.path:
    sys.path.insert(0, str(PACKS_DIR))

import packctl  # noqa: E402


class ManifestTest(unittest.TestCase):
    def test_train_kaggle_r4_is_pinned(self):
        manifests = packctl.load_manifests()
        m = manifests["train-kaggle"]
        self.assertEqual(m.get("version"), "2026-12-r4")
        pkgs = [p for g in m.get("pip_groups") or [] for p in g.get("packages") or []]
        self.assertTrue(any("twinkle.git@b7262bbeb50b940e719ab8d0b4585ca602dc66e1" in p for p in pkgs))
        self.assertTrue(any("ms-swift.git@e3d7b81048bd0119a1531057062f83051aa98432" in p for p in pkgs))
        self.assertIn("torchao==0.18.0", pkgs)
        self.assertIn("qwen_vl_utils==0.0.14", pkgs)
        self.assertIn("deepspeed==0.20.4", pkgs)
        self.assertFalse(m.get("manual_steps_blocking", True))

    def test_plan_marks_manual_notes_non_blocking(self):
        manifests = packctl.load_manifests()
        plan = packctl.make_plan(packctl.parse_packs("train-kaggle"), manifests)
        p = next(x for x in plan["packs"] if x["id"] == "train-kaggle")
        self.assertFalse(p["manual_steps_blocking"])
        self.assertGreaterEqual(len(p["manual_steps"]), 8)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            packctl.print_plan(plan)
        self.assertIn("不阻塞安装", buf.getvalue())


class MarkerTest(unittest.TestCase):
    def test_manual_pending_for(self):
        self.assertTrue(packctl.manual_pending_for({"manual_steps": ["a"]}))
        self.assertFalse(packctl.manual_pending_for({"manual_steps": ["a"], "manual_steps_blocking": False}))
        self.assertTrue(packctl.manual_pending_for({"external": [{"name": "x"}]}))
        self.assertFalse(packctl.manual_pending_for({"manual_steps": [], "external": []}))


class VenvHelpersTest(unittest.TestCase):
    def test_venv_has_python(self):
        with tempfile.TemporaryDirectory() as d:
            vp = Path(d)
            self.assertFalse(packctl.venv_has_python(vp))
            (vp / "bin").mkdir()
            (vp / "bin" / "python").write_text("", encoding="utf-8")
            self.assertTrue(packctl.venv_has_python(vp))

    def test_ensurepip_and_virtualenv_helpers(self):
        self.assertIsInstance(packctl._ensurepip_available(), bool)
        with tempfile.TemporaryDirectory() as d:
            cmd = packctl._find_virtualenv_cmd(Path(d), [])
            self.assertTrue(cmd is None or isinstance(cmd, list))
            if cmd:
                self.assertIn(str(Path(d)), cmd)


if __name__ == "__main__":
    unittest.main()
