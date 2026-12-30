#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Advisor 单元测试：python -m unittest discover -s advisor/tests -v"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from advisor.recommender import load_kb, recommend, validate_requirement, choose_quant_context, estimate_memory  # noqa: E402

EXAMPLES = ROOT / "examples"


def base_req():
    return {
        "domain": "工业空压机售后",
        "tasks": ["qa", "sop", "json_extraction", "image_qa"],
        "modalities": {"input": ["text", "image"], "output": ["text"]},
        "training_machine": {"os": "ubuntu", "gpu": "RTX 4060 Ti 16GB", "vram_gb": 16, "ram_gb": 32},
        "target_device": {"type": "mini_pc", "ram_gb": 8, "vram_gb": 0, "offline": True},
        "constraints": {"commercial": True, "license_allow": ["apache-2.0", "mit"], "strict_license": False},
        "preferences": {"allow_cloud_gpu": True, "allow_teacher_api": False},
    }


class KBTest(unittest.TestCase):
    def test_kb_loads(self):
        kb = load_kb()
        self.assertGreaterEqual(len(kb["models"]), 15)
        self.assertGreaterEqual(len(kb["tasks"]), 15)
        self.assertIn("apache-2.0", kb["licenses"])
        for m in kb["models"]:
            self.assertIn(m["license_id"], kb["licenses"], m["id"])
            self.assertTrue(m.get("quant_sizes_gb", {}).get("Q4_K_M"), m["id"])
            self.assertIn("Q4_K_M", m["quant_sizes_gb"])
            self.assertIn("Q8_0", m["quant_sizes_gb"])
            self.assertGreaterEqual(m.get("context_tokens", 0), 0, m["id"])

    def test_models_have_required_fields(self):
        kb = load_kb()
        for m in kb["models"]:
            for key in ("id", "name", "input_modalities", "output_modalities", "tasks",
                        "quality_tier", "target_min_ram_gb", "training"):
                self.assertIn(key, m, f"{m.get('id')} missing {key}")

    def test_t4_hardware_profiles(self):
        kb = load_kb()
        ids = {x["id"] for x in kb["training_gpus"]}
        self.assertIn("t4_16g", ids)
        self.assertIn("t4x2_32g", ids)


class ValidationTest(unittest.TestCase):
    def test_valid_example(self):
        req = json.loads((EXAMPLES / "requirement_compressor.json").read_text(encoding="utf-8"))
        v = validate_requirement(req)
        self.assertTrue(v["valid"], v)

    def test_missing_required(self):
        v = validate_requirement({"domain": "x"})
        self.assertFalse(v["valid"])
        self.assertTrue(any("tasks" in e for e in v["errors"]))

    def test_invalid_recommend_returns_not_ok(self):
        out = recommend({"domain": "x"})
        self.assertFalse(out["ok"])
        self.assertIn("validation", out)


class RecommenderTest(unittest.TestCase):
    def test_industrial_8gb_top1_qwen35_4b(self):
        out = recommend(base_req())
        self.assertTrue(out["ok"])
        top = out["recommended"][0]
        self.assertEqual(top["name"], "Qwen3.5-4B")
        self.assertEqual(top["suggested"]["quant"], "Q4_K_M")
        self.assertFalse(top["suggested"]["tight"])
        self.assertIn("train-cuda", out["dependency_plan"]["required"])
        self.assertTrue(out["training_plan"]["local_fit"])

    def test_16gb_top_qwen35_9b(self):
        req = base_req()
        req["target_device"] = {"type": "mini_pc", "ram_gb": 16, "vram_gb": 0}
        req["training_machine"] = {"gpu": "RTX 4090 24GB", "vram_gb": 24, "ram_gb": 64}
        out = recommend(req)
        names = [x["name"] for x in out["recommended"]]
        self.assertEqual(names[0], "Qwen3.5-9B", names)

    def test_4gb_top_qwen35_08b(self):
        req = base_req()
        req["target_device"] = {"type": "mini_pc", "ram_gb": 4, "vram_gb": 0}
        req["training_machine"] = {"gpu": "RTX 3060 12GB", "vram_gb": 12, "ram_gb": 32}
        out = recommend(req)
        self.assertEqual(out["recommended"][0]["name"], "Qwen3.5-0.8B")

    def test_24gb_top_27b_class(self):
        req = base_req()
        req["target_device"] = {"type": "pc", "ram_gb": 32, "vram_gb": 24}
        req["training_machine"] = {"gpu": "RTX A100 80GB", "vram_gb": 80, "ram_gb": 128}
        out = recommend(req)
        names = [x["name"] for x in out["recommended"]]
        self.assertTrue(names[0].endswith("27B"), names)
        self.assertTrue(any("27B" in n or "35B" in n for n in names), names)

    def test_ocr_top_deepseek_ocr(self):
        req = base_req()
        req["tasks"] = ["ocr", "json_extraction"]
        req["modalities"] = {"input": ["image"], "output": ["text"]}
        req["target_device"] = {"type": "mini_pc", "ram_gb": 8, "vram_gb": 0}
        req["training_machine"] = {"gpu": "RTX 4090 24GB", "vram_gb": 24, "ram_gb": 64}
        out = recommend(req)
        self.assertEqual(out["recommended"][0]["name"], "DeepSeek-OCR-2")

    def test_strict_license_excludes_lfm(self):
        req = base_req()
        req["tasks"] = ["asr", "audio_qa", "qa"]
        req["modalities"] = {"input": ["audio", "text"], "output": ["text"]}
        req["constraints"] = {"commercial": True, "strict_license": True, "license_allow": []}
        req["training_machine"] = {"gpu": "RTX 4090 24GB", "vram_gb": 24, "ram_gb": 64}
        out = recommend(req)
        names = [x["name"] for x in out["recommended"]]
        self.assertNotIn("LFM3-Omni-2B", names)
        self.assertTrue(out["ok"], out.get("error"))

    def test_conditional_license_warning_when_not_strict(self):
        req = base_req()
        req["tasks"] = ["asr", "audio_qa", "qa"]
        req["modalities"] = {"input": ["audio", "text"], "output": ["text"]}
        req["constraints"] = {"commercial": True, "strict_license": False, "license_allow": []}
        req["training_machine"] = {"gpu": "RTX 4090 24GB", "vram_gb": 24, "ram_gb": 64}
        out = recommend(req)
        names = [x["name"] for x in out["recommended"]]
        # LFM 允许进入候选，但必须带条件许可警告；是否进 Top3 取决于分数
        all_names = names
        if "LFM3-Omni-2B" in all_names:
            lfm = next(x for x in out["recommended"] if x["name"] == "LFM3-Omni-2B")
            self.assertTrue(any("条件许可" in r or "收入" in r or "许可" in r for r in lfm["risks"] + lfm["reasons"]))

    def test_no_gpu_no_cloud_warns_not_empty(self):
        req = base_req()
        req["training_machine"] = {"gpu": "none", "vram_gb": 0, "ram_gb": 16}
        req["preferences"] = {"allow_cloud_gpu": False, "allow_teacher_api": False}
        out = recommend(req)
        self.assertTrue(out["ok"])
        self.assertTrue(out["recommended"])
        self.assertFalse(out["training_plan"]["local_fit"])
        self.assertTrue(any("显存" in w for w in out["feasibility_warnings"]), out["feasibility_warnings"])
        self.assertIn("train-client", out["dependency_plan"]["required"])

    def test_cloud_gpu_plan(self):
        req = base_req()
        req["training_machine"] = {"gpu": "none", "vram_gb": 0, "ram_gb": 16}
        req["preferences"] = {"allow_cloud_gpu": True, "allow_teacher_api": False}
        out = recommend(req)
        self.assertTrue(any("云 GPU" in w for w in out["feasibility_warnings"]))
        self.assertIn("train-client", out["dependency_plan"]["required"])

    def test_audio_addon(self):
        req = json.loads((EXAMPLES / "requirement_audio.json").read_text(encoding="utf-8"))
        out = recommend(req)
        self.assertTrue(out["ok"], out.get("error"))
        self.assertTrue(any(a["role"] == "ASR" for a in out["speech_addons"]))

    def test_quant_context_monotonic(self):
        kb = load_kb()
        m = next(x for x in kb["models"] if x["name"] == "Qwen3.5-4B")
        small = choose_quant_context(m, 8)
        large = choose_quant_context(m, 16)
        self.assertLessEqual(small["context_tokens"], large["context_tokens"])
        self.assertEqual(small["quant"], "Q4_K_M")
        self.assertEqual(large["quant"], "Q8_0")

    def test_estimate_memory_components(self):
        kb = load_kb()
        m = next(x for x in kb["models"] if x["name"] == "Qwen3.5-4B")
        e = estimate_memory(m, "Q4_K_M", 8192)
        self.assertGreater(e["total_gb"], e["weights_gb"])
        self.assertGreater(e["kv_gb"], 0)
        self.assertGreater(e["overhead_gb"], 0)

    def test_t4_kaggle_uses_fp16_sdpa_and_train_kaggle(self):
        req = base_req()
        req["training_machine"] = {
            "os": "ubuntu", "environment": "kaggle",
            "gpu": "2x NVIDIA Tesla T4 16GB", "vram_gb": 32, "ram_gb": 30, "gpu_count": 2,
        }
        out = recommend(req)
        self.assertTrue(out["ok"], out.get("error"))
        tp = out["training_plan"]
        self.assertEqual(tp["precision"], "float16")
        self.assertEqual(tp["attn_impl"], "sdpa")
        self.assertEqual(tp["method"], "lora_fp16")
        self.assertIn("train-kaggle", out["dependency_plan"]["required"])
        self.assertNotIn("train-cuda", out["dependency_plan"]["required"])
        self.assertTrue(any("T4" in w or "BF16" in w for w in out["feasibility_warnings"]))
        self.assertTrue(any("Kaggle" in w for w in out["feasibility_warnings"]))

    def test_non_t4_still_uses_bf16_flash(self):
        out = recommend(base_req())
        tp = out["training_plan"]
        self.assertEqual(tp["precision"], "bfloat16")
        self.assertEqual(tp["attn_impl"], "flash_attention_2")
        self.assertEqual(tp["method"], "lora_bf16")
        self.assertIn("train-cuda", out["dependency_plan"]["required"])

    def test_t4_validation_warns_multi_gpu(self):
        req = base_req()
        req["training_machine"] = {"gpu": "Tesla T4", "vram_gb": 32}
        v = validate_requirement(req)
        self.assertTrue(v["valid"])
        self.assertTrue(any("T4" in w for w in v["warnings"]))
        self.assertTrue(any("gpu_count" in w for w in v["warnings"]))


class APITest(unittest.TestCase):
    def test_endpoints(self):
        try:
            from fastapi.testclient import TestClient
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"fastapi.testclient unavailable: {exc}")
        from advisor.app import app
        client = TestClient(app)
        h = client.get("/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json()["status"], "ok")
        s = client.get("/api/kb/summary")
        self.assertEqual(s.status_code, 200)
        self.assertGreaterEqual(s.json()["counts"]["models"], 15)
        req = json.loads((EXAMPLES / "requirement_compressor.json").read_text(encoding="utf-8"))
        r = client.post("/api/recommend", json=req)
        self.assertEqual(r.status_code, 200, r.text[:300])
        self.assertEqual(r.json()["recommended"][0]["name"], "Qwen3.5-4B")
        bad = client.post("/api/recommend", json={"domain": "x"})
        self.assertEqual(bad.status_code, 400)
        v = client.post("/api/validate", json=req)
        self.assertTrue(v.json()["valid"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
