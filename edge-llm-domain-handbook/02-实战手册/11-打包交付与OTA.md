# 11 · 打包交付与 OTA

> 目标：把“能跑的模型”变成“可交付、可验证、可回滚、可长期运维”的产品。
> 产出：制品清单、安装包/镜像、签名与哈希清单、SBOM、许可证包、A/B OTA 方案、灰度与回滚 Runbook。
> 模板：`../04-模板与清单/05-端侧部署上线检查清单.md`、`09-事故响应与回滚Runbook.md`、`03-模型卡模板.md`。

---

## 1. 交付物清单（缺一不可）

| 类别 | 文件 | 说明 |
| --- | --- | --- |
| 模型权重 | `.gguf` + `mmproj-*.gguf`（llama.cpp）；或 HF safetensors 目录（vLLM/MLX）；或 `.rkllm` + `.rknn`（RK）；或 `.litertlm`/`.pte`/ONNX | 固定 revision；记录量化类型/工具版本 |
| 分词器/模板 | `tokenizer.json`、`tokenizer_config.json`、`chat_template`、special tokens | 与训练时一致；单独做回归 |
| 推理运行时 | llama.cpp 二进制/动态库、Ollama 版本、vLLM 镜像、RKLLM runtime、TensorRT 引擎 | 锁定版本；记录构建号/commit |
| 应用与配置 | 服务/CLI/UI、systemd/启动脚本、配置文件 | 配置外置；默认安全 |
| 许可与声明 | LICENSE、NOTICE、模型卡、第三方组件许可、SBOM | Apache-2.0/MIT 等要求保留；模型许可随包分发 |
| 验证材料 | 领域/通用/安全评测报告、真机性能/功耗报告、已知限制 | 与制品版本一一对应 |
| 完整性 | `SHA256SUMS`、签名文件、模型卡、版本清单 | 安装/启动时校验 |
| 回滚包 | 上一版模型 + 运行时 + 配置 | 可离线回滚 |

**版本号建议**：`模型名-领域-版本-量化`，例如 `qwen3.5-4b-compressor-sft-v1.0-q4_k_m`；同时记录 `data_version`、`runtime_version`、`eval_version`。

---

## 2. 打包方式

### 2.1 PC（Windows / macOS / Linux）

- **推荐架构**：应用（UI/业务）+ 本地推理 sidecar（llama-server/Ollama/OpenVINO 等）+ 模型包（可独立下载/更新）。
- **Windows**：安装器（Inno Setup/WiX/MSIX）或绿色 zip；模型放 `%LOCALAPPDATA%`/`ProgramData`，安装时校验 SHA256；服务用 Windows Service 或托盘应用；防火墙只监听 `127.0.0.1`。
- **macOS**：`.dmg`/`.pkg`，公证（notarization）；Apple Silicon 用 MLX/llama.cpp Metal；模型放 `~/Library/Application Support/`。
- **Linux**：`.deb`/`.rpm`/AppImage 或 Docker 镜像；systemd 服务；模型目录权限只读。
- **不要把 vLLM/TensorRT-LLM 当 Windows 桌面组件**；桌面分发优先 llama.cpp sidecar/ONNX Runtime/OpenVINO。
- 离线部署包：运行时 + 依赖 + 模型 + 配置 + 校验清单打成一个压缩包；提供离线安装脚本与校验脚本。
- 依赖打包：PyInstaller/Nuitka（Python）、Tauri/Electron（前端）、Docker（服务端）；注意动态库（CUDA/cuDNN/OpenMP）与许可。

### 2.2 嵌入式（RK/Jetson/树莓派等）

- **RK3588/RK3576**：`model.rkllm` + 视觉 `model.rknn` + `librkllmrt.so`/`librknnrt.so` + 应用 + 启动脚本；确认 RKLLM Toolkit 与 Runtime 版本匹配（v2.0.0 不能加载 v1.x 转换的 `.rkllm`，需重转）；模型放只读分区或加密分区。
- **Jetson**：JetPack/L4T 版本锁定；容器或 rootfs 镜像；TensorRT 引擎与 GPU 架构/驱动绑定（换 JetPack 需重建引擎）；systemd 服务。
- **树莓派**：系统镜像 + 模型 + llama.cpp；建议 NVMe + 良好散热；只读 rootfs + overlay 防 SD 卡损坏。
- **启动**：systemd（`Restart=on-failure`、`WatchdogSec`、资源限制 `MemoryMax`/`CPUQuota`）；硬件看门狗；掉电保护。
- **A/B 分区**：rootfs A/B + 模型/配置独立数据分区；启动失败自动回滚上一槽；模型包可单独 OTA。

---

## 3. 完整性与安全

1. **哈希清单**：安装/启动时对模型、运行时、配置计算 SHA256，与签名清单比对；不一致拒绝加载。
2. **签名**：对清单做 Ed25519 签名（`minisign`/`cosign`/自建公钥）；设备内置公钥；防止模型替换/投毒。
3. **来源**：只从官方/可信仓库下载；固定 revision；审计 `trust_remote_code`；记录下载时间与哈希。
4. **加密**：模型/数据分区加密（LUKS/dm-crypt/厂商安全存储）；密钥放 TEE/安全芯片/受保护文件；不要把密钥硬编码在镜像中。
5. **最小权限**：推理服务用非 root 用户；只监听本地/内网；mTLS/Token；关闭调试端口；日志脱敏。
6. **SBOM**：列出模型、运行时、库、数据集、许可证；每次发布更新。

---

## 4. OTA 设计

### 4.1 推荐流程

```
构建制品 → 生成 SHA256/签名/SBOM → 发布到制品库
   → 灰度批次（内部/1%）→ 健康检查（启动、烟雾测试、推理自检、指标）
   → 10% → 50% → 100%；任一阶段失败自动暂停/回滚
```

### 4.2 技术要点

- **A/B 槽**：新版本写入非活动槽；校验签名/哈希；切换启动；启动后运行自检（加载模型、跑 3 条金集 smoke、检查延迟/内存）；失败则切回旧槽。
- **差分/断点续传**：模型体积大，优先差分包或按块下载；支持断点续传、限速、闲时更新；离线设备用 U 盘/本地升级包。
- **回滚**：保留上一版模型 + 运行时 + 配置；回滚条件：启动失败、连续崩溃、延迟超阈值、准确率/拒绝率异常、安全事件。
- **兼容性**：模型、运行时、驱动、配置、应用版本矩阵；升级前检查设备型号/内存/固件版本；不满足条件不推送。
- **电源安全**：更新期间禁止断电（电池检测/电量阈值）；写入后 fsync；原子切换（符号链接/分区标志）。
- **灰度指标**：启动成功率、推理成功率、P50/P95 延迟、OOM/崩溃率、拒答率、关键业务指标；设自动暂停阈值。
- **设备端遥测**：默认只上报匿名计数/延迟/错误码；不上报原始文本/音频/图像；如需样本回流，必须显式授权、脱敏并加密。

### 4.3 常见工具

- 嵌入式 OTA：RAUC、SWUpdate、Mender、OSTree/ostree、Balena、厂商 OTA（RK/Jetson 生态）；
- 应用/模型分发：容器镜像仓库、Hugging Face Hub（私有仓库）、S3/MinIO + 签名清单；
- 签名：cosign、minisign、OpenSSL、TPM/TEE；
- 监控：Prometheus + Grafana、OpenTelemetry、Loki；设备端轻量 agent。

---

## 5. 运行时监控与运维

| 指标 | 说明 | 告警建议 |
| --- | --- | --- |
| 推理成功率 | HTTP 2xx/有效响应占比 | <99% 告警 |
| TTFT / 总延迟 P50/P95 | 按模型/接口/设备分组 | P95 超过目标 20% 告警 |
| tokens/s | 输入/输出长度归一 | 明显下降（>30%）告警 |
| 内存峰值/OOM | 进程 RSS/GPU/NPU 内存 | 超阈值/重启 |
| 温度/降频/功耗 | 设备传感器 | 持续高温/降频告警 |
| 输出质量代理指标 | JSON 合法率、拒答率、空回答率、长度分布 | 突变告警 |
| 安全指标 | 敏感词/越狱/注入命中、人工接管率 | 异常上升 |
| 模型/配置版本 | 灰度分布、回滚次数 | 版本不一致/回滚频繁 |

**日志原则**：默认不落盘用户原文；只保留必要元数据（匿名设备 ID、模型版本、延迟、错误码、哈希）；保留期限明确；访问审计。

**漂移与再训练闭环**：定期抽样（授权）或人工反馈收集坏案例 → 归类 → 进入下一版数据/评测 → 训练 → 灰度。不要用线上未验证的反馈直接自动训练。

---

## 6. 上线与回滚 Runbook（摘要）

**上线前：**
- [ ] 制品哈希/签名校验通过；SBOM/许可证齐全
- [ ] 目标设备真机评测通过（领域/通用/安全/性能/功耗）
- [ ] 离线/断网、重启、掉电、长时间运行测试通过
- [ ] 回滚包与回滚脚本已就位并演练
- [ ] 灰度批次/指标/告警/值班人明确

**回滚触发：**
- 启动失败/连续崩溃；推理成功率 < 阈值；P95 延迟超阈值；关键安全事件；业务指标异常。

**回滚步骤：**
1. 停止灰度推送；
2. 切换活动槽/回退到上一版模型+运行时+配置；
3. 重启服务并跑烟雾测试；
4. 通知相关方，保留日志/现场；
5. 复盘根因，修复后重新走灰度。

完整模板见 `../04-模板与清单/09-事故响应与回滚Runbook.md`。

---

## 7. 参考与延伸

- `../01-调研资料/04-PC端部署.md` 第 7–9 节（打包、优化、坑）
- `../01-调研资料/05-嵌入式与边缘部署.md`（设备工程化、OTA、看门狗）
- `../01-调研资料/09-评估与MLOps.md`（监控、灰度、指标）
- `../01-调研资料/08-数据治理与合规.md`（隐私、日志、合规）
- 工具：RAUC（https://rauc.io/ ）、SWUpdate（https://swupdate.org/ ）、Mender（https://mender.io/ ）、cosign（https://github.com/sigstore/cosign ）、OpenTelemetry（https://opentelemetry.io/ ）
