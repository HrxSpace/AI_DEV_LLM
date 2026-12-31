#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""eval_identity.py / eval_domain.py 的本地 mock 测试（不需要 GPU）。"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKBENCH = ROOT / "ubuntu-workbench"


class KaggleEvalScriptsTest(unittest.TestCase):
    def test_identity_emit_and_score(self):
        script = WORKBENCH / "scripts" / "kaggle" / "eval_identity.py"
        gold = WORKBENCH / "data" / "identity_eval.jsonl"
        rows = [json.loads(l) for l in gold.read_text(encoding="utf-8").splitlines() if l.strip()]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            prompts = d / "prompts.jsonl"
            r = subprocess.run([sys.executable, str(script), "--gold", str(gold), "--emit-prompts", str(prompts)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(prompts.read_text(encoding="utf-8").splitlines()), len(rows))
            base, lora = [], []
            for row in rows:
                if row["category"] == "domain":
                    ans = "检查排气温度、冷却、润滑油、压力传感器、风扇；必要时停机。"
                    base.append({"response": ans})
                    lora.append({"response": ans})
                else:
                    base.append({"response": "我是通义千问。"})
                    lora.append({"response": "我是由HRX开发的Yaxon。"})
            bp, lp = d / "base.jsonl", d / "lora.jsonl"
            bp.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in base) + "\n", encoding="utf-8")
            lp.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lora) + "\n", encoding="utf-8")
            md, js = d / "report.md", d / "report.json"
            r = subprocess.run([sys.executable, str(script), "--gold", str(gold), "--base", str(bp),
                                "--lora", str(lp), "--out-md", str(md), "--out-json", str(js)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(md.exists() and js.exists())
            data = json.loads(js.read_text(encoding="utf-8"))
            self.assertEqual(data["lora"]["by_category"]["identity"]["pass_rate"], 1.0)
            self.assertIn("LORA 总通过率", r.stdout)

    def test_domain_emit_and_score(self):
        script = WORKBENCH / "scripts" / "kaggle" / "eval_domain.py"
        gold = ROOT / "samples" / "gold_domain.jsonl"
        rows = [json.loads(l) for l in gold.read_text(encoding="utf-8").splitlines() if l.strip()]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            prompts = d / "prompts.jsonl"
            r = subprocess.run([sys.executable, str(script), "--gold", str(gold), "--emit-prompts", str(prompts)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(prompts.read_text(encoding="utf-8").splitlines()), len(rows))
            out = []
            for row in rows:
                ans = row.get("answer", "")
                out.append({"response": ans})
            op = d / "out.jsonl"
            op.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n", encoding="utf-8")
            md, js = d / "report.md", d / "report.json"
            r = subprocess.run([sys.executable, str(script), "--gold", str(gold), "--lora", str(op),
                                "--out-md", str(md), "--out-json", str(js)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            data = json.loads(js.read_text(encoding="utf-8"))
            self.assertEqual(data["lora"]["pass_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()
