#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Advisor 推荐引擎（纯 Python + PyYAML，可离线运行）。

输入：需求 dict（见 examples/requirement_compressor.json）
输出：Top-3 推荐、训练计划、依赖计划、硬件建议、评测计划。

设计原则：
  - 推荐由确定性规则 + 版本化知识库完成，LLM 只做自然语言解析/解释；
  - 许可证/模态/目标内存是硬过滤；训练资源是评分 + 警告，不硬过滤；
  - 所有估算都标明“估算”，需真机复测。
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import copy

import yaml

KB_DIR = Path(__file__).resolve().parent / "kb"

FEATURE_LABELS = {
    "vision": "原生图像输入",
    "video": "视频输入",
    "audio": "音频输入",
    "speech_output": "语音输出",
    "tool_calling": "工具调用",
    "thinking": "思考模式",
    "long_context": "长上下文",
    "chinese": "中文",
    "json": "JSON/结构化输出",
    "reasoning": "推理",
    "math": "数学",
    "coding": "代码",
    "ocr": "OCR",
    "streaming_vllm": "流式 ASR（vLLM）",
    "voice_clone": "语音克隆",
    "multilingual": "多语言",
    "reasoning_effort": "reasoning_effort",
}

PACK_SIZES_GB = {
    "core": 0.1, "advisor": 0.1, "train-cuda": 12.0, "train-kaggle": 2.0, "train-client": 0.2,
    "infer-cuda": 0.5, "infer-cpu": 0.1, "eval": 0.5, "export-gguf": 0.5,
    "edge-rknn": 3.0, "edge-jetson": 3.0, "edge-litert": 2.0,
}


def load_kb(kb_dir: Optional[Path] = None) -> Dict[str, Any]:
    d = Path(kb_dir) if kb_dir else KB_DIR
    def _load(name: str) -> Dict[str, Any]:
        with open(d / name, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    models_doc = _load("models.yaml")
    licenses_doc = _load("licenses.yaml")
    hardware_doc = _load("hardware.yaml")
    recipes_doc = _load("recipes.yaml")
    return {
        "version": models_doc.get("version", "unknown"),
        "models": models_doc.get("models", []),
        "licenses": licenses_doc.get("licenses", {}),
        "training_gpus": hardware_doc.get("training_gpus", []),
        "target_devices": hardware_doc.get("target_devices", []),
        "tasks": recipes_doc.get("tasks", {}),
    }


def validate_requirement(req: Dict[str, Any]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(req, dict):
        return {"valid": False, "errors": ["requirement 必须是 JSON 对象"], "warnings": []}
    if not req.get("domain"):
        errors.append("缺少 domain（领域）")
    tasks = req.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        errors.append("tasks 必须是非空数组（如 ['qa','json_extraction']）")
    mods = req.get("modalities") or {}
    if not isinstance(mods.get("input"), list) or not mods.get("input"):
        errors.append("modalities.input 必须是非空数组（如 ['text','image']）")
    if not isinstance(mods.get("output"), list) or not mods.get("output"):
        errors.append("modalities.output 必须是非空数组（如 ['text']）")
    td = req.get("target_device") or {}
    if not isinstance(td.get("ram_gb"), (int, float)) and not isinstance(td.get("vram_gb"), (int, float)):
        errors.append("target_device 至少需要 ram_gb 或 vram_gb（数字）")
    if "training_machine" not in req:
        warnings.append("未提供 training_machine，将按无 GPU 处理；训练可能需要云 GPU/教师蒸馏")
    constraints = req.get("constraints") or {}
    if "commercial" not in constraints:
        warnings.append("未说明是否商用（constraints.commercial），将按非商用处理；商用请显式设为 true")
    if "allow_cloud_gpu" not in (req.get("preferences") or {}):
        warnings.append("未说明 preferences.allow_cloud_gpu，默认不允许云 GPU；本机显存不足时只能提示不可行")
    if "allow_teacher_api" not in (req.get("preferences") or {}):
        warnings.append("未说明 preferences.allow_teacher_api，默认不允许教师 API")
    if is_t4(req):
        warnings.append("检测到 T4/Turing：不支持原生 BF16 与 FlashAttention-2；训练请用 float16 + sdpa/eager。")
        tm = req.get("training_machine") or {}
        if _num(tm.get("vram_gb")) > 16 and not tm.get("gpu_count"):
            warnings.append("T4 单卡 16GB；如为 2×T4，请填 gpu_count=2 并确认 vram_gb 为总可用显存；多卡需 DeepSpeed/FSDP。")
    return {"valid": not errors, "errors": errors, "warnings": warnings}


def _num(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def target_memory_gb(req: Dict[str, Any]) -> Tuple[float, str]:
    td = req.get("target_device") or {}
    vram = _num(td.get("vram_gb"))
    ram = _num(td.get("ram_gb"))
    if vram > 0:
        return vram, "vram"
    return ram, "ram"


def training_vram_gb(req: Dict[str, Any]) -> Tuple[float, float]:
    tm = req.get("training_machine") or {}
    return _num(tm.get("vram_gb")), _num(tm.get("ram_gb"))


def is_t4(req: Dict[str, Any]) -> bool:
    """T4/Turing 检测：gpu 文本或 hardware_id/compute_capability。"""
    tm = req.get("training_machine") or {}
    text = " ".join(str(tm.get(k, "")) for k in ("gpu", "gpu_name", "hardware_id", "gpu_arch")).lower()
    if "t4" in text or "turing" in text:
        return True
    cap = str(tm.get("compute_capability", "")).strip()
    return cap in ("7.5", "75")


def is_kaggle(req: Dict[str, Any]) -> bool:
    """Kaggle 环境检测：environment/platform 字段或 gpu 文本。"""
    tm = req.get("training_machine") or {}
    env = str(tm.get("environment") or tm.get("platform") or "").lower()
    return env == "kaggle" or "kaggle" in str(tm.get("gpu", "")).lower()


def license_allowed(model: Dict[str, Any], req: Dict[str, Any], licenses: Dict[str, Any]) -> Tuple[bool, float, List[str]]:
    lic_id = str(model.get("license_id", "")).lower()
    lic = licenses.get(lic_id, {"commercial": False, "score": 0.0, "name": lic_id, "notes": "未知许可证"})
    constraints = req.get("constraints") or {}
    commercial = bool(constraints.get("commercial", False))
    strict = bool(constraints.get("strict_license", False))
    allow = [str(x).lower() for x in (constraints.get("license_allow") or [])]
    warnings: List[str] = []
    if allow and lic_id not in allow:
        return False, 0.0, [f"许可证 {lic.get('name', lic_id)} 不在 license_allow 中"]
    if commercial:
        c = lic.get("commercial", False)
        if c is False:
            return False, 0.0, [f"{lic.get('name', lic_id)} 不允许商用：{lic.get('notes', '')}"]
        if c == "conditional":
            if strict:
                return False, 0.0, [f"严格许可证模式排除条件许可 {lic.get('name', lic_id)}：{lic.get('notes', '')}"]
            warnings.append(f"条件许可 {lic.get('name', lic_id)}：{lic.get('notes', '')}")
    return True, float(lic.get("score", 0.5)), warnings


def _select_context(model: Dict[str, Any], target_mem: float) -> int:
    if target_mem >= 24:
        ctx = 32768
    elif target_mem >= 16:
        ctx = 16384
    elif target_mem >= 8:
        ctx = 8192
    elif target_mem >= 4:
        ctx = 4096
    else:
        ctx = 2048
    max_ctx = int(model.get("context_tokens") or 0)
    if max_ctx > 0:
        ctx = min(ctx, max_ctx)
    return ctx


def estimate_memory(model: Dict[str, Any], quant: str, ctx: int) -> Dict[str, float]:
    sizes = model.get("quant_sizes_gb") or {}
    weights = float(sizes.get(quant, sizes.get("Q4_K_M", 0.0)))
    mmproj = float(model.get("mmproj_gb") or 0.0)
    kv = float(model.get("kv_kib_per_token") or 0.0) * ctx / 1048576.0
    overhead = 0.3 + 0.10 * (weights + mmproj)
    total = weights + mmproj + kv + overhead
    return {"weights_gb": round(weights, 2), "mmproj_gb": round(mmproj, 2), "kv_gb": round(kv, 2),
            "overhead_gb": round(overhead, 2), "total_gb": round(total, 2)}


def choose_quant_context(model: Dict[str, Any], target_mem: float) -> Dict[str, Any]:
    """在目标内存内选择量化与上下文；偏保守，给 OS/运行时留 2.5GB。"""
    ctx = _select_context(model, target_mem)
    usable = max(1.0, target_mem - 2.5)
    sizes = model.get("quant_sizes_gb") or {}
    q8 = estimate_memory(model, "Q8_0", ctx)
    q4 = estimate_memory(model, "Q4_K_M", ctx)
    quant = "Q4_K_M"
    est = q4
    tight = False
    if "Q8_0" in sizes and q8["total_gb"] <= usable:
        quant, est = "Q8_0", q8
    else:
        # 尝试缩小上下文，直到 Q4 放下；仍放不下则标记 tight（保留候选但警告）
        while ctx > 2048 and q4["total_gb"] > usable:
            ctx = max(2048, ctx // 2)
            q4 = estimate_memory(model, "Q4_K_M", ctx)
        est = q4
        if est["total_gb"] > usable:
            tight = True
    return {"quant": quant, "context_tokens": ctx, "estimate": est, "usable_gb": round(usable, 2), "tight": tight}


def _score_model(model: Dict[str, Any], req: Dict[str, Any], kb: Dict[str, Any], target_mem: float) -> Optional[Dict[str, Any]]:
    tasks = [str(t) for t in (req.get("tasks") or [])]
    model_tasks = set(model.get("tasks") or [])
    coverage = len(set(tasks) & model_tasks) / len(tasks) if tasks else 1.0
    if coverage <= 0:
        return None
    mods = req.get("modalities") or {}
    req_in = set(mods.get("input") or [])
    req_out = set(mods.get("output") or [])
    if not req_in.issubset(set(model.get("input_modalities") or [])):
        return None
    if not req_out.issubset(set(model.get("output_modalities") or [])):
        return None
    allowed, lic_score, lic_warnings = license_allowed(model, req, kb["licenses"])
    if not allowed:
        return None
    min_ram = float(model.get("target_min_ram_gb") or 0.0)
    if target_mem > 0 and min_ram > target_mem:
        return None
    # target score
    if target_mem <= 0:
        target_score = 0.5
    else:
        ratio = min_ram / target_mem if target_mem else 0
        if ratio <= 0.75:
            target_score = 1.0
        else:
            target_score = 0.9
    # quality
    quality_score = float(model.get("quality_tier") or 0.0) / 5.0
    # training feasibility
    training = model.get("training") or {}
    need = float(training.get("lora_bf16_vram_gb") or 0.0)
    gpu_vram, ram = training_vram_gb(req)
    prefs = req.get("preferences") or {}
    allow_cloud = bool(prefs.get("allow_cloud_gpu", False))
    allow_teacher = bool(prefs.get("allow_teacher_api", False))
    local_fit = need <= 0 or gpu_vram >= need
    t4 = is_t4(req)
    if need <= 0:
        training_score, train_note = 1.0, "组件/免训练"
    elif local_fit:
        training_score, train_note = 1.0, ("本机显存可做 fp16 LoRA（T4 不支持 BF16/FA2）" if t4 else "本机显存可做 bf16 LoRA")
    elif allow_cloud:
        training_score, train_note = 0.85, "本机显存不足，需云 GPU"
    elif allow_teacher:
        training_score, train_note = 0.5, "本机显存不足，可教师 API 蒸馏"
    elif gpu_vram <= 0 and float(model.get("params_b") or 0) <= 2.0 and ram >= 16:
        training_score, train_note = 0.45, "无 GPU：仅可 CPU 小模型慢速调试"
    else:
        training_score, train_note = 0.25, "本机不可训且未允许云 GPU/教师 API"
    # feature score
    constraints = req.get("constraints") or {}
    required_features: List[str] = []
    if constraints.get("need_thinking"):
        required_features.append("thinking")
    if constraints.get("need_tool_calling"):
        required_features.append("tool_calling")
    if constraints.get("need_vision") or "image" in req_in or "video" in req_in:
        required_features.append("vision")
    if constraints.get("need_audio") or "audio" in req_in:
        required_features.append("audio")
    if "video" in req_in:
        required_features.append("video")
    if "speech" in req_out:
        required_features.append("speech_output")
    if constraints.get("need_long_context"):
        required_features.append("long_context")
    if required_features:
        mf = set(model.get("features") or [])
        feature_score = sum(1 for f in required_features if f in mf) / len(required_features)
        if feature_score <= 0:
            return None
    else:
        feature_score = 1.0
    score = 0.30 * coverage + 0.10 * target_score + 0.25 * quality_score + 0.10 * lic_score + 0.10 * training_score + 0.15 * feature_score
    return {
        "model": model, "score": round(score, 4), "task_coverage": round(coverage, 4),
        "target_score": round(target_score, 4), "quality_score": round(quality_score, 4),
        "license_score": round(lic_score, 4), "training_score": round(training_score, 4),
        "feature_score": round(feature_score, 4), "local_fit": local_fit,
        "train_note": train_note, "lic_warnings": lic_warnings,
        "required_features": required_features, "coverage": coverage,
    }


def _reasons(scored: Dict[str, Any], qc: Dict[str, Any], req: Dict[str, Any]) -> List[str]:
    m = scored["model"]
    reasons: List[str] = []
    reasons.append(f"覆盖 {int(round(scored['coverage'] * 100))}% 的任务：{', '.join(sorted(set(req.get('tasks') or []) & set(m.get('tasks') or [])))}")
    matched = [FEATURE_LABELS.get(f, f) for f in scored["required_features"] if f in set(m.get("features") or [])]
    if matched:
        reasons.append("满足关键特性：" + "、".join(matched))
    lic = m.get("license_id", "")
    if lic in ("apache-2.0", "mit"):
        reasons.append(f"许可证 {lic}：可商用，适合自主定制")
    elif lic:
        reasons.append(f"许可证 {lic}：条件许可，商用前需核对")
    target_mem, _ = target_memory_gb(req)
    if target_mem > 0:
        reasons.append(f"目标设备 {target_mem:g}GB 可运行 {qc['quant']}，{qc['context_tokens']} 上下文，估算总占用 {qc['estimate']['total_gb']}GB")
    if scored["local_fit"]:
        reasons.append(f"本机可做 {'fp16' if is_t4(req) else 'bf16'} LoRA（{m['training'].get('lora_bf16_vram_gb')}GB 显存）")
    else:
        reasons.append(scored["train_note"])
    reasons.append(f"能力档位 {m.get('quality_tier')}/5；{m.get('notes', '')}")
    return reasons


def _risks(scored: Dict[str, Any], qc: Dict[str, Any], req: Dict[str, Any]) -> List[str]:
    m = scored["model"]
    risks: List[str] = []
    risks.extend(scored["lic_warnings"])
    if not scored["local_fit"] and float(m.get("training", {}).get("lora_bf16_vram_gb") or 0) > 0:
        gpu_vram, _ = training_vram_gb(req)
        need = float(m.get("training", {}).get("lora_bf16_vram_gb") or 0)
        if scored["train_note"] not in ("本机显存不足，需云 GPU", "本机显存不足，可教师 API 蒸馏"):
            risks.append(f"本机显存 {gpu_vram:g}GB < 所需 {need:g}GB；需云 GPU（当前未允许）或教师蒸馏")
        else:
            risks.append(f"本机显存 {gpu_vram:g}GB < 所需 {need:g}GB；{scored['train_note']}")
    if qc["tight"]:
        risks.append(f"目标内存偏紧：估算总占用 {qc['estimate']['total_gb']}GB > 可用 {qc['usable_gb']}GB；建议降上下文/换更小模型/升内存")
    if m.get("training", {}).get("qlora_recommended") is False and m.get("family") == "Qwen3.5":
        risks.append("Qwen3.5 不建议 QLoRA；显存不足优先降序列长度或换更小模型")
    max_ctx = int(m.get("context_tokens") or 0)
    if max_ctx and qc["context_tokens"] < max_ctx:
        risks.append(f"建议上下文 {qc['context_tokens']} 小于模型上限 {max_ctx}；长上下文需实测内存")
    if m.get("mmproj_gb"):
        risks.append("视觉/音频输入需加载 mmproj，已计入估算；实际运行时可能再高 10–30%")
    if m.get("notes"):
        risks.append(m["notes"])
    return risks


def recommend(req: Dict[str, Any], kb: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    kb = kb or load_kb()
    validation = validate_requirement(req)
    if not validation["valid"]:
        return {"ok": False, "validation": validation}
    target_mem, target_mem_type = target_memory_gb(req)
    scored: List[Dict[str, Any]] = []
    for m in kb["models"]:
        s = _score_model(m, req, kb, target_mem)
        if s:
            scored.append(s)
    scored.sort(key=lambda x: (x["score"], -float(x["model"].get("params_b") or 0)), reverse=True)
    # 先为所有候选算量化/上下文，再按 tight 降权排序，避免 tight 候选挤掉非 tight 候选
    for s in scored:
        s["quant_context"] = choose_quant_context(s["model"], target_mem)
    scored.sort(key=lambda x: (x["score"] * (0.85 if x["quant_context"]["tight"] else 1.0),
                               -float(x["model"].get("params_b") or 0)), reverse=True)
    top = scored[:3]
    # 若 top 为空，尝试给出原因
    if not top:
        return {"ok": False, "validation": validation,
                "error": "没有模型满足当前硬约束（许可证/模态/任务/目标内存）。请放宽许可证、目标内存或调整任务/模态。"}
    recommended = []
    for rank, s in enumerate(top, 1):
        m = s["model"]
        qc = s["quant_context"]
        training = m.get("training") or {}
        need = float(training.get("lora_bf16_vram_gb") or 0)
        local_fit = bool(s["local_fit"])
        if need <= 0:
            method = "prompt_only / component"
            suggested_gpu = "不需要训练（作为外挂组件）"
        elif local_fit:
            method = "lora_fp16" if is_t4(req) else "lora_bf16"
            tm = req.get("training_machine") or {}
            suggested_gpu = f"本机 {tm.get('gpu') or tm.get('gpu_name') or 'GPU'}（{training_vram_gb(req)[0]:g}GB 显存）"
        else:
            method = ("lora_fp16" if is_t4(req) else "lora_bf16") + "（云 GPU）/ 教师蒸馏"
            suggested_gpu = "云 GPU（如 RTX 4090 24GB / A100 80GB）或教师 API"
        rec = {
            "rank": rank, "model_id": m["id"], "name": m["name"], "family": m.get("family"),
            "score": round(s["score"] * (0.85 if qc["tight"] else 1.0), 4),
            "license_id": m.get("license_id"), "license": kb["licenses"].get(m.get("license_id"), {}).get("name", m.get("license_id")),
            "params_b": m.get("params_b"), "active_params_b": m.get("active_params_b"),
            "modalities": {"input": m.get("input_modalities"), "output": m.get("output_modalities")},
            "context_tokens_max": m.get("context_tokens"),
            "suggested": {"quant": qc["quant"], "context_tokens": qc["context_tokens"], "memory_estimate_gb": qc["estimate"], "usable_gb": qc["usable_gb"], "tight": qc["tight"]},
            "training_hw": {"local_fit": local_fit, "min_vram_gb": need, "training_machine_vram_gb": training_vram_gb(req)[0], "note": s["train_note"]},
            "reasons": _reasons(s, qc, req), "risks": _risks(s, qc, req),
            "runtimes": m.get("runtimes"), "sources": m.get("sources"),
        }
        recommended.append(rec)
    best = recommended[0]
    m = next(x for x in kb["models"] if x["id"] == best["model_id"])
    training = m.get("training") or {}
    need = float(training.get("lora_bf16_vram_gb") or 0)
    gpu_vram, ram = training_vram_gb(req)
    prefs = req.get("preferences") or {}
    allow_cloud = bool(prefs.get("allow_cloud_gpu", False))
    allow_teacher = bool(prefs.get("allow_teacher_api", False))
    local_fit = need <= 0 or gpu_vram >= need
    t4 = is_t4(req)
    kaggle = is_kaggle(req)
    precision = "float16" if t4 else "bfloat16"
    attn_impl = "sdpa" if t4 else "flash_attention_2"
    method = "lora_fp16" if t4 else "lora_bf16"
    # training plan
    if need <= 0:
        training_plan = {"backend": "ms-swift", "method": "prompt_only", "precision": "n/a", "local_fit": True,
                         "t4": t4, "kaggle": kaggle, "attn_impl": "n/a",
                         "suggested_gpu": "不需要训练", "estimated_gpu_hours_2k": [0, 0], "dataset_format": "n/a",
                         "notes": training.get("note", "组件/免训练")}
    else:
        if local_fit:
            if t4 and kaggle:
                suggested_gpu = "Kaggle 2×T4（FP16 + SDPA；4B 可单卡，9B 需双卡/DeepSpeed）"
            elif t4:
                suggested_gpu = "本机 T4（FP16 + SDPA）"
            else:
                suggested_gpu = f"本机 {gpu_vram:g}GB 显存"
        else:
            suggested_gpu = ("云 GPU（如 RTX 4090 24GB / A100 80GB）" if allow_cloud else ("教师 API 蒸馏 + 学生 SFT" if allow_teacher else "本机显存不足；需允许云 GPU 或教师 API，或换更小模型"))
        training_plan = {
            "backend": "ms-swift", "method": method, "precision": precision,
            "t4": t4, "kaggle": kaggle, "attn_impl": attn_impl,
            "local_fit": local_fit,
            "suggested_gpu": suggested_gpu,
            "estimated_gpu_hours_2k": training.get("train_gpu_hours_2k", None),
            "dataset_format": "sharegpt / messages JSONL",
            "qlora_recommended": training.get("qlora_recommended"),
            "notes": ("T4 为 Turing 架构：不支持原生 BF16/FlashAttention-2，使用 FP16 + SDPA/eager；"
                      "2×T4 无 NVLink，9B 需双卡 DeepSpeed/FSDP；需实测。" if t4 else
                      ("2k 条、3 epoch 的粗估，需实测；Qwen3.5 不建议 QLoRA。" if m.get("family") == "Qwen3.5" else "2k 条、3 epoch 的粗估，需实测。")),
        }
    # dependency plan
    required = ["core", "advisor", "eval", "export-gguf"]
    optional = []
    if need > 0:
        if local_fit:
            required.append("train-kaggle" if kaggle else "train-cuda")
        else:
            required.append("train-client")
            optional.append("train-kaggle" if kaggle else "train-cuda")
    if gpu_vram > 0:
        optional.append("infer-cpu" if kaggle else "infer-cuda")
    else:
        optional.append("infer-cpu")
    target_type = str((req.get("target_device") or {}).get("type") or "").lower()
    if "rk3588" in target_type or "rk3576" in target_type:
        optional.append("edge-rknn")
    elif "jetson" in target_type:
        optional.append("edge-jetson")
    elif "raspberry" in target_type or "pi5" in target_type:
        optional.append("edge-litert")
    # dedupe
    required = list(dict.fromkeys(required))
    optional = [p for p in dict.fromkeys(optional) if p not in required]
    est_download = round(sum(PACK_SIZES_GB.get(p, 0.0) for p in required), 1)
    dependency_plan = {"required": required, "optional": optional, "estimated_download_gb": est_download,
                       "notes": "能力包为受测版本组合；安装前先运行 packs/packctl.py plan 预检；离线环境可导出 wheelhouse/镜像。"}
    # evaluation plan
    eval_plan = []
    for t in req.get("tasks") or []:
        r = kb["tasks"].get(t, {})
        eval_plan.append({"task": t, "label": r.get("label", t), "metrics": r.get("metrics", ["pass_rate"]),
                          "suggested_samples": r.get("suggested_samples", [500, 3000]), "notes": r.get("notes", "")})
    eval_plan.append({"task": "overall", "metrics": ["pass_rate", "latency_p95_ms", "memory_peak_gb", "safety_coverage"], "notes": "导出前必须通过领域/安全/性能门禁。"})
    # data plan
    data_plan = {"format": "JSONL messages / ShareGPT", "splits": "train/val/test 按 group/时间切分",
                 "gold_set": "100–300 条起步，覆盖核心/长尾/安全", "pii": "脱敏；数据不出内网时用本地教师",
                 "suggested_samples": [min([x["suggested_samples"][0] for x in eval_plan if x.get("suggested_samples")], default=500),
                                       max([x["suggested_samples"][1] for x in eval_plan if x.get("suggested_samples")], default=3000)]}
    # hardware advice
    tm = req.get("training_machine") or {}
    if need <= 0:
        hw_train = "组件/免训练；无需训练 GPU。"
    elif local_fit:
        hw_train = f"当前训练机 {gpu_vram:g}GB 显存可做 {precision} LoRA（约 {need:g}GB）；如要更大模型需升级显存/云 GPU。"
    elif allow_cloud:
        hw_train = f"当前训练机 {gpu_vram:g}GB 显存不足（需约 {need:g}GB）；建议租云 GPU 或升级。"
    else:
        hw_train = f"当前训练机 {gpu_vram:g}GB 显存不足（需约 {need:g}GB），且未允许云 GPU/教师 API；请调整偏好或换更小模型。"
    target_desc = f"{target_mem:g}GB {'显存' if target_mem_type == 'vram' else '内存'}目标设备：{best['name']} {best['suggested']['quant']}，{best['suggested']['context_tokens']} 上下文，估算总占用 {best['suggested']['memory_estimate_gb']['total_gb']}GB。"
    hardware_advice = {
        "training_machine": {"gpu": tm.get("gpu") or tm.get("gpu_name") or "未提供", "vram_gb": gpu_vram, "ram_gb": ram, "advice": hw_train},
        "target_device": {"memory_gb": target_mem, "memory_type": target_mem_type, "advice": target_desc},
        "upgrade_options": [
            f"训练显存：当前 {gpu_vram:g}GB；候选模型 {precision} LoRA 需约 {need:g}GB" if need > 0 else "无需训练显存",
            "云 GPU：RTX 4090 24GB 约 $0.6–0.9/h、A100 80GB 约 $2–3/h（按平台当日价，仅量级参考）",
            "目标端：如需更大模型/上下文，优先提升目标设备内存/带宽，而非只加 CPU 核数",
        ],
    }
    # speech add-ons
    speech_addons = []
    if "audio" in set((req.get("modalities") or {}).get("input") or []):
        speech_addons.append({"role": "ASR", "model": "Qwen/Qwen3-ASR-1.7B", "notes": "官方流式仅 vLLM；CPU 可换 SenseVoice/Fun-ASR-Nano GGUF"})
    if "speech" in set((req.get("modalities") or {}).get("output") or []):
        speech_addons.append({"role": "TTS", "model": "Qwen/Qwen3-TTS-12Hz-0.6B-Base", "notes": "GPU 推荐；CPU/ARM 可换 Kokoro/Piper"})
    feasibility_warnings: List[str] = []
    if need > 0 and not local_fit:
        if allow_cloud:
            feasibility_warnings.append(f"本机显存 {gpu_vram:g}GB 不足（{best['name']} {precision} LoRA 约需 {need:g}GB）；需使用云 GPU 训练。")
        elif allow_teacher:
            feasibility_warnings.append(f"本机显存 {gpu_vram:g}GB 不足；建议用教师 API 蒸馏 + 学生 SFT，或允许云 GPU。")
        else:
            feasibility_warnings.append(f"本机显存 {gpu_vram:g}GB 不足（约需 {need:g}GB），且未允许云 GPU/教师 API；推荐仅代表目标设备可运行，训练需先解决算力。")
    if any(x["suggested"]["tight"] for x in recommended):
        feasibility_warnings.append("部分候选在目标设备上内存偏紧，已标注 tight；真机上线前需实测并降低上下文或换更小模型。")
    if t4:
        feasibility_warnings.append("检测到 T4/Turing：不支持原生 BF16 与 FlashAttention-2；请使用 FP16 + SDPA/eager；2×T4 无 NVLink，9B 需双卡 DeepSpeed/FSDP，需实测。")
    if kaggle:
        feasibility_warnings.append("Kaggle 为临时 Notebook：会话/配额结束即停止；请把代码放 GitHub、数据放 Kaggle Dataset/HF Hub，并把结果及时保存。")
    return {
        "ok": True, "generated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "knowledge_base_version": kb.get("version"), "requirement": req, "validation": validation,
        "feasibility_warnings": feasibility_warnings,
        "recommended": recommended, "training_plan": training_plan, "dependency_plan": dependency_plan,
        "data_plan": data_plan, "evaluation_plan": eval_plan, "hardware_advice": hardware_advice,
        "speech_addons": speech_addons,
        "next_steps": ["确认推荐或手动覆盖", "运行依赖能力包预检（packs/packctl.py plan）", "准备数据并校验", "启动训练（TrainBench/ms-swift）", "评测通过后导出 GGUF/Ollama"],
    }
