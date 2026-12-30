#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""示例工程自动化测试：单元测试 + 基于本地 Mock OpenAI 服务的集成测试。

运行（在 03-示例工程 目录）：
  python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "data"))
sys.path.insert(0, os.path.join(ROOT, "eval"))
sys.path.insert(0, os.path.join(ROOT, "distill"))
sys.path.insert(0, os.path.join(ROOT, "deploy"))

import memory_calc  # noqa: E402
import prepare_dataset  # noqa: E402
import eval_openai  # noqa: E402
import generate_distill_data  # noqa: E402
import build_distill_dataset  # noqa: E402
import chat_client  # noqa: E402


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class MemoryCalcTests(unittest.TestCase):
    def test_qwen35_4b_weights_and_kv(self):
        p = memory_calc.PRESETS["qwen3.5-4b"]
        est = memory_calc.estimate(p, "Q4_K_M", 32768, 1, 16.0)
        self.assertAlmostEqual(est["weights_bytes"] / memory_calc.GIB, 4.6599 * 1e9 * 4.85 / 8 / memory_calc.GIB, places=2)
        # 8 个全局注意力层 × 2 × 4 kv heads × 256 head_dim × 32768 × 2 bytes = 1 GiB
        self.assertAlmostEqual(est["kv_bytes"] / memory_calc.GIB, 1.0, places=2)
        self.assertGreater(est["state_bytes"], 0)
        self.assertGreater(est["total_bytes"], est["weights_bytes"] + est["kv_bytes"])

    def test_qwen35_kv_growth_only_full_attention(self):
        p = memory_calc.PRESETS["qwen3.5-4b"]
        k8 = memory_calc.kv_cache_bytes(p, 8192, 1, 16.0)
        k32 = memory_calc.kv_cache_bytes(p, 32768, 1, 16.0)
        self.assertAlmostEqual(k32 / k8, 4.0, places=3)

    def test_gemma4_sliding_window(self):
        p = memory_calc.PRESETS["gemma-4-e2b"]
        self.assertEqual(p.sliding_layers + p.full_attn_layers, p.layers_total)
        k1 = memory_calc.kv_cache_bytes(p, 512, 1, 16.0)
        k2 = memory_calc.kv_cache_bytes(p, 131072, 1, 16.0)
        self.assertGreater(k2, k1)
        # 滑动层在超过窗口后不再增长：KV 增长只来自 6 个全局层
        self.assertLess(k2, k1 * 100)

    def test_moe_active_params_and_cli(self):
        p = memory_calc.PRESETS["qwen3.5-35b-a3b"]
        self.assertLess(p.active_params_b, p.params_b)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "memory_calc.py"),
                            "--model", "qwen3.5-4b", "--quant", "Q4_K_M", "--ctx", "8192"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("合计GiB", r.stdout)
        self.assertIn("Qwen3.5-4B", r.stdout)


class DatasetTests(unittest.TestCase):
    def test_normalize_formats(self):
        recs = [
            {"messages": [{"role": "user", "content": " 你好 "}, {"role": "assistant", "content": " 你好！ "}]},
            {"prompt": "问题", "response": "回答"},
            {"instruction": "指令", "input": "输入", "output": "输出"},
            {"question": "问", "answer": "答"},
            {"conversations": [{"from": "human", "value": "嗨"}, {"from": "gpt", "value": "嗨！"}]},
            {"user": "", "assistant": ""},
        ]
        out = [prepare_dataset.normalize_record(r, i) for i, r in enumerate(recs)]
        self.assertTrue(all(out[:5]))
        self.assertIsNone(out[5])
        self.assertEqual(out[0]["messages"][0]["content"], "你好")
        self.assertEqual(out[2]["messages"][0]["content"], "指令\n\n输入")

    def test_pii_redaction(self):
        stats = prepare_dataset.Counter()
        text = prepare_dataset.apply_pii("手机 13812345678 邮箱 a@b.com 身份证 110101199001011234", "redact", stats)
        self.assertNotIn("13812345678", text)
        self.assertNotIn("a@b.com", text)
        self.assertNotIn("110101199001011234", text)
        self.assertGreaterEqual(stats["cn_mobile"], 1)
        self.assertGreaterEqual(stats["email"], 1)

    def test_prepare_sample(self):
        tmp = tempfile.mkdtemp(prefix="prep_test_")
        try:
            r = subprocess.run([sys.executable, os.path.join(ROOT, "data", "prepare_dataset.py"),
                                "--input", os.path.join(ROOT, "samples", "raw_domain.jsonl"),
                                "--out-dir", tmp, "--pii", "redact", "--near-dedup", "--emit", "both"],
                               capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr)
            stats = json.load(open(os.path.join(tmp, "stats.json"), encoding="utf-8"))
            self.assertEqual(stats["counts"]["raw"], 12)
            self.assertEqual(stats["counts"]["kept"], 9)
            self.assertEqual(stats["counts"]["exact_duplicates_removed"], 1)
            self.assertEqual(stats["counts"]["near_duplicates_removed"], 1)
            self.assertEqual(stats["counts"]["splits"]["train"] + stats["counts"]["splits"]["val"] + stats["counts"]["splits"]["test"], 9)
            # 中文标点保留
            first = json.loads(open(os.path.join(tmp, "train.jsonl"), encoding="utf-8").readline())
            joined = "".join(m["content"] for m in first["messages"])
            self.assertTrue("，" in joined or "。" in joined or "；" in joined)
            # ShareGPT 输出
            sg = json.load(open(os.path.join(tmp, "train_sharegpt.json"), encoding="utf-8"))
            self.assertIn("conversations", sg[0])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_simhash_near_duplicate(self):
        a = "空压机排气温度过高通常由冷却不足或润滑油劣化引起。"
        b = "空压机排气温度过高通常由冷却不足或润滑油劣化导致。"
        self.assertLessEqual(prepare_dataset.hamming(prepare_dataset.simhash64(a), prepare_dataset.simhash64(b)), 12)


class EvalScoringTests(unittest.TestCase):
    def test_json_extract(self):
        self.assertEqual(eval_openai.extract_json('```json\n{"a":1}\n```'), {"a": 1})
        self.assertEqual(eval_openai.extract_json('答案如下：{"a": 2} 以上'), {"a": 2})
        self.assertIsNone(eval_openai.extract_json("不是 JSON"))

    def test_score_sample(self):
        s = {"must_include": ["冷却", "润滑油"], "keywords": ["散热", "传感器"], "json_required": False, "reference": None}
        sc = eval_openai.score_sample(s, "原因有冷却不足、润滑油劣化，也可能是传感器误报。")
        self.assertTrue(sc["passed"])
        self.assertEqual(sc["keyword_recall"], 0.5)
        sc2 = eval_openai.score_sample(s, "原因有冷却不足。")
        self.assertFalse(sc2["passed"])
        self.assertEqual(sc2["missing"], ["润滑油"])
        sj = {"must_include": ["device_id"], "keywords": [], "json_required": True, "reference": None}
        self.assertTrue(eval_openai.score_sample(sj, '{"device_id":"A-100"}')["passed"])
        self.assertFalse(eval_openai.score_sample(sj, "device_id 是 A-100")["passed"])

    def test_bootstrap_ci(self):
        ci = eval_openai.bootstrap_ci([True] * 8 + [False] * 2)
        self.assertEqual(len(ci), 2)
        self.assertLess(ci[0], 0.95)
        self.assertGreater(ci[1], 0.7)


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = free_port()
        cls.server = subprocess.Popen([sys.executable, os.path.join(ROOT, "tests", "mock_openai_server.py"),
                                       "--port", str(cls.port)],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=ROOT)
        cls.base = f"http://127.0.0.1:{cls.port}/v1"
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(cls.base + "/models", timeout=1) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(0.1)
        else:
            raise RuntimeError("mock server did not start")
        cls.tmp = tempfile.mkdtemp(prefix="integration_")

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        try:
            cls.server.wait(timeout=5)
        except Exception:
            cls.server.kill()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_chat_client(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "deploy", "chat_client.py"),
                            "--base-url", self.base, "--model", "mock-model", "--max-tokens", "64",
                            "空压机排气温度过高怎么办？"], capture_output=True, text=True, cwd=ROOT, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("冷却", r.stdout)

    def test_eval_end_to_end(self):
        out = os.path.join(self.tmp, "eval")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "eval", "eval_openai.py"),
                            "--gold", os.path.join(ROOT, "samples", "gold_domain.jsonl"),
                            "--base-url", self.base, "--model", "mock-model", "--output-dir", out,
                            "--concurrency", "2", "--judge", "--judge-base-url", self.base,
                            "--judge-model", "mock-judge"],
                           capture_output=True, text=True, cwd=ROOT, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.load(open(os.path.join(out, "report.json"), encoding="utf-8"))
        self.assertEqual(rep["summary"]["n"], 5)
        self.assertEqual(rep["summary"]["pass_rate"], 1.0)
        self.assertEqual(rep["summary"]["json_valid_rate"], 1.0)
        self.assertEqual(rep["summary"]["judge"]["mean_score"], 4.0)

    def test_benchmark_end_to_end(self):
        out = os.path.join(self.tmp, "bench.json")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "eval", "benchmark_endpoint.py"),
                            "--base-url", self.base, "--model", "mock-model", "--runs", "2",
                            "--max-tokens", "64", "--output", out],
                           capture_output=True, text=True, cwd=ROOT, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.load(open(out, encoding="utf-8"))
        self.assertEqual(rep["summary"]["ok"], 6)
        self.assertIsNotNone(rep["summary"]["ttft_ms"]["mean"])

    def test_vision_pipeline(self):
        out = os.path.join(self.tmp, "vision.json")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "deploy", "vision_pipeline.py"),
                            "--base-url", self.base, "--model", "mock-vlm",
                            "--image", os.path.join(ROOT, "samples", "demo.png"),
                            "--prompt", "请描述图片。", "--output", out],
                           capture_output=True, text=True, cwd=ROOT, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.load(open(out, encoding="utf-8"))
        self.assertIn("mock 回复", rep["answer"])

    def test_voice_pipeline(self):
        out_wav = os.path.join(self.tmp, "reply.wav")
        log = os.path.join(self.tmp, "voice.json")
        py = sys.executable
        r = subprocess.run([py, os.path.join(ROOT, "deploy", "voice_pipeline.py"),
                            "--wav", os.path.join(ROOT, "samples", "demo.wav"),
                            "--llm-base-url", self.base, "--llm-model", "mock-model",
                            "--asr-backend", "command", "--asr-command", f'"{py}" "{os.path.join(ROOT, "tests", "mock_asr.py")}" {{audio}}',
                            "--tts-backend", "command", "--tts-command", f'"{py}" "{os.path.join(ROOT, "tests", "mock_tts.py")}" {{out}}',
                            "--output-wav", out_wav, "--log", log],
                           capture_output=True, text=True, cwd=ROOT, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(out_wav) and os.path.getsize(out_wav) > 100)
        rep = json.load(open(log, encoding="utf-8"))
        self.assertIn("空压机", rep["transcript"])
        self.assertIn("冷却", rep["answer"])

    def test_distill_dry_run(self):
        out = os.path.join(self.tmp, "distill.jsonl")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "distill", "generate_distill_data.py"),
                            "--input", os.path.join(ROOT, "samples", "raw_domain.jsonl"),
                            "--output", out, "--dry-run", "--concurrency", "2", "--limit", "2"],
                           capture_output=True, text=True, cwd=ROOT, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = [json.loads(l) for l in open(out, encoding="utf-8") if l.strip()]
        self.assertEqual(len(lines), 2)
        self.assertIn("messages", lines[0])
        self.assertEqual(lines[0]["messages"][-1]["role"], "assistant")
        sft = os.path.join(self.tmp, "sft.jsonl")
        r2 = subprocess.run([sys.executable, os.path.join(ROOT, "distill", "build_distill_dataset.py"),
                             "--input", out, "--output", sft, "--min-chars", "5"],
                            capture_output=True, text=True, cwd=ROOT, timeout=30)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(len([l for l in open(sft, encoding="utf-8") if l.strip()]), 2)


class SyntaxTests(unittest.TestCase):
    def test_python_files_compile(self):
        import py_compile
        for rel in ["tools/memory_calc.py", "data/prepare_dataset.py", "distill/generate_distill_data.py",
                    "distill/build_distill_dataset.py", "eval/eval_openai.py", "eval/benchmark_endpoint.py",
                    "deploy/chat_client.py", "deploy/vision_pipeline.py", "deploy/voice_pipeline.py",
                    "train/sft_unsloth_qwen35.py", "train/gkd_trl_qwen35.py", "quant/gguf_quantize.py",
                    "tests/mock_openai_server.py", "tests/mock_asr.py", "tests/mock_tts.py"]:
            py_compile.compile(os.path.join(ROOT, rel), doraise=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
