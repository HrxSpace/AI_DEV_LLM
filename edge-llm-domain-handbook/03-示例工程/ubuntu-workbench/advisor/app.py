#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Advisor HTTP API（FastAPI）。

启动：
  cd advisor && uvicorn app:app --host 127.0.0.1 --port 8765
或：
  python advisor/app.py

接口：
  GET  /health
  GET  /api/kb/summary
  GET  /api/models?task=qa&input=text&commercial=true
  POST /api/validate
  POST /api/recommend
  GET  /           最小 HTML 演示页（如 static/index.html 存在）
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse

try:
    from .recommender import KB_DIR, load_kb, recommend, validate_requirement
except ImportError:  # 直接以脚本/uvicorn app:app 运行时
    from recommender import KB_DIR, load_kb, recommend, validate_requirement

APP_VERSION = "0.1.0"
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Edge LLM Workbench Advisor", version=APP_VERSION,
              description="需求 → base 模型/硬件/依赖推荐（确定性规则 + 版本化知识库）")
app.add_middleware(CORSMiddleware, allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
                   allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

_kb_cache: Optional[Dict[str, Any]] = None


def get_kb() -> Dict[str, Any]:
    global _kb_cache
    if _kb_cache is None:
        _kb_cache = load_kb()
    return _kb_cache


@app.get("/health")
def health() -> Dict[str, Any]:
    kb = get_kb()
    return {"status": "ok", "service": "advisor", "version": APP_VERSION,
            "knowledge_base_version": kb.get("version"), "models": len(kb["models"])}


@app.get("/api/kb/summary")
def kb_summary() -> Dict[str, Any]:
    kb = get_kb()
    return {
        "version": kb.get("version"),
        "counts": {"models": len(kb["models"]), "tasks": len(kb["tasks"]),
                   "licenses": len(kb["licenses"]), "training_gpus": len(kb["training_gpus"]),
                   "target_devices": len(kb["target_devices"])},
        "tasks": [{"id": k, "label": v.get("label"), "methods": v.get("methods"), "metrics": v.get("metrics")} for k, v in kb["tasks"].items()],
        "licenses": [{"id": k, **{kk: vv for kk, vv in v.items() if kk in ("name", "commercial", "score", "notes")}} for k, v in kb["licenses"].items()],
        "disclaimer": "知识库为 2026-12-30 快照；许可证/硬件/模型规格以官方最新为准，不构成法律意见。",
    }


@app.get("/api/models")
def list_models(task: Optional[str] = Query(None), input_modality: Optional[str] = Query(None, alias="input"),
                commercial: Optional[bool] = Query(None)) -> Dict[str, Any]:
    kb = get_kb()
    out = []
    for m in kb["models"]:
        if task and task not in (m.get("tasks") or []):
            continue
        if input_modality and input_modality not in (m.get("input_modalities") or []):
            continue
        if commercial is True:
            lic = kb["licenses"].get(m.get("license_id"), {})
            if lic.get("commercial") is False:
                continue
        out.append({"id": m["id"], "name": m["name"], "family": m.get("family"),
                    "params_b": m.get("params_b"), "license_id": m.get("license_id"),
                    "input_modalities": m.get("input_modalities"), "output_modalities": m.get("output_modalities"),
                    "context_tokens": m.get("context_tokens"), "tasks": m.get("tasks"),
                    "quality_tier": m.get("quality_tier"), "target_min_ram_gb": m.get("target_min_ram_gb"),
                    "training": m.get("training")})
    return {"count": len(out), "models": out}


@app.post("/api/validate")
def validate_api(req: Dict[str, Any]) -> Dict[str, Any]:
    return validate_requirement(req)


@app.post("/api/recommend")
def recommend_api(req: Dict[str, Any]) -> Dict[str, Any]:
    try:
        out = recommend(req, get_kb())
    except Exception as exc:  # 输入字段类型异常等
        raise HTTPException(status_code=400, detail=f"推荐失败：{exc}") from exc
    if not out.get("ok"):
        raise HTTPException(status_code=400, detail=out.get("error") or out.get("validation"))
    return out


@app.get("/", response_class=HTMLResponse)
def index():
    page = STATIC_DIR / "index.html"
    if page.exists():
        return FileResponse(page)
    return HTMLResponse("<h1>Advisor API</h1><p>See <a href='/docs'>/docs</a> for OpenAPI.</p>")


if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("ADVISOR_HOST", "127.0.0.1")
    port = int(os.environ.get("ADVISOR_PORT", "8765"))
    uvicorn.run("app:app", host=host, port=port, reload=False)
