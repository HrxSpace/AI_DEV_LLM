#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_train_kaggle_runtime.sh 的 fake-venv 回归测试（Linux only）。

验证四个补丁：torchao 检查、GradScaler None、FP16 LoRA dtype、accelerate 内层 scaler；
并验证重复执行幂等。
"""
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "ubuntu-workbench" / "scripts" / "kaggle" / "patch_train_kaggle_runtime.sh"


@unittest.skipUnless(sys.platform.startswith("linux"), "需要 Linux bash/python3")
class RuntimePatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        venv = self.base / "state" / "venvs" / "train-kaggle"
        site = venv / "lib" / "python3.12" / "site-packages"
        (venv / "bin").mkdir(parents=True)
        (site / "torchao").mkdir(parents=True)
        (site / "torchao-0.18.0.dist-info").mkdir(parents=True)
        (site / "peft").mkdir(parents=True)
        (site / "twinkle" / "model" / "transformers").mkdir(parents=True)
        self.site = site
        self.twinkle = site / "twinkle" / "model" / "transformers" / "transformers.py"

        wrapper = venv / "bin" / "python"
        wrapper.write_text(
            "#!/bin/sh\n"
            f"export PYTHONPATH={shlex.quote(str(site))}${{PYTHONPATH:+:$PYTHONPATH}}\n"
            f"exec {shlex.quote(sys.executable)} \"$@\"\n",
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        (site / "torchao" / "__init__.py").write_text('__version__ = "0.18.0"\n', encoding="utf-8")
        (site / "torchao-0.18.0.dist-info" / "METADATA").write_text(
            "Metadata-Version: 2.1\nName: torchao\nVersion: 0.18.0\n", encoding="utf-8")
        (site / "peft" / "__init__.py").write_text("", encoding="utf-8")
        (site / "peft" / "import_utils.py").write_text(
            "def is_torchao_available():\n    return True\n", encoding="utf-8")
        self.twinkle.write_text(
            "class Dummy:\n"
            "    def set_grad_scaler(self):\n"
            "        grad_scaler_config = self.grad_scaler_config.copy()\n"
            "        return grad_scaler_config\n"
            "\n"
            "    def _patch_adapter(self):\n"
            "        self._ensure_lora_dtype(self.model)\n"
            "\n"
            "    def step(self):\n"
            "        with context():\n"
            "            if scaler is not None and not self.strategy.owns_update_step():\n"
            "                scaler.step(optimizer, **kwargs)\n"
            "                scaler.update()\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self):
        env = os.environ.copy()
        env["EDGE_HOME"] = str(self.base)
        return subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True, timeout=60)

    def test_four_patches_and_idempotent(self):
        r1 = self._run()
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertIn("patched twinkle GradScaler", r1.stdout)
        self.assertIn("patched twinkle FP16 LoRA dtype", r1.stdout)
        self.assertIn("patched twinkle accelerate inner scaler", r1.stdout)
        text = self.twinkle.read_text(encoding="utf-8")
        self.assertIn("grad_scaler_config = (self.grad_scaler_config or {}).copy()", text)
        self.assertIn("if not (self.mixed_precision == 'fp16' and not self.strategy.owns_update_step()):", text)
        self.assertIn("optimizer.scaler = None", text)
        self.assertNotIn("grad_scaler_config = self.grad_scaler_config.copy()", text)

        r2 = self._run()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertIn("twinkle GradScaler 补丁已存在", r2.stdout)
        self.assertIn("twinkle FP16 LoRA dtype 补丁已存在", r2.stdout)
        self.assertIn("twinkle accelerate 内层 scaler 补丁已存在", r2.stdout)
        self.assertEqual(text, self.twinkle.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
