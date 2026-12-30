# 09 评估与 MLOps（端侧大模型落地视角）

> 版本/访问日期：2026-12-29　｜　适用：PC/嵌入式端部署 LLM、语音、视觉模型，并需要"可验收、可回滚、可运营"的团队。
>
> 本文所有目标值均为**示例**，必须按业务、硬件、用户容忍度重新校准；公开榜单分数不能替代内部验收。代码为最小框架，生产使用需补密钥管理、限流、日志、监控与安全审查。

---

## 0. 结论摘要（TL;DR）

1. **评估要分四层**：业务指标（任务完成率、人工接管率、成本）→ 模型指标（准确率、F1、JSON 合法率、RAG faithfulness）→ 系统指标（端到端成功率、TTFT/TPOT、内存、功耗、温升、崩溃率）→ 运营指标（单任务成本、投诉、事故）。只报模型分数不算验收。
2. **端侧评估的主战场是"端到端"**：同样 4B 模型，在不同 SoC、量化方式、运行时、并发和温度下，体验可能差 2–5 倍。必须固定硬件、运行时、量化、prompt、解码参数、并发与热身条件，报告完整配置。
3. **离线与在线是两套证据**：离线金集/留出/对抗/回归用于门禁；在线灰度、影子模式、A/B 用于确认真实收益。离线提升不等于线上提升，必须监控分布漂移与反馈闭环偏差。
4. **LLM-as-judge 便宜但有偏差**：位置偏差、长度/冗长偏差、自我偏好、权威/格式偏差都会影响结论。要做成对交换、参考锚定、rubric、多评委、与人工标注校准（Cohen's Kappa/Spearman），高风险结论必须人工复核。
5. **基准污染与不可比性是常态**：公开榜单可能被训练数据污染；不同 prompt/few-shot/解码/量化/工具链的数字不可直接比较。优先自建"私有金集 + 对抗集 + 回归集"，并做去污染检查。
6. **统计显著性必须报告**：小样本的 1–2 个百分点差异可能只是噪声。用 bootstrap 置信区间、配对 bootstrap、McNemar 检验；报告 n、均值、CI、随机种子。验收阈值要区分"统计显著"与"业务显著"。
7. **工具链分层**：评测框架（lm-evaluation-harness、OpenCompass、VLMEvalKit、EvalScope）→ RAG/Agent 评测（Ragas、DeepEval、Promptfoo、Inspect AI）→ 实验与数据版本（MLflow、W&B、DVC、LakeFS、HF Hub）→ 标注（Label Studio、Argilla）→ 性能/功耗（llama-bench、vLLM bench、tegrastats、nvidia-smi、Perfetto）→ CI 门禁。商用平台（Braintrust、LangSmith）可加速，但注意数据出境与供应商锁定。
8. **端侧 MLOps 的核心是"制品 + 灰度 + 回滚"**：数据版本→实验→模型注册→量化/编译产物→签名与 SBOM→灰度（canary/影子/A-B）→OTA（A/B 分区、断点续传、差分包、防降级）→设备遥测→漂移检测→再训练→退役。任何一步都要能回答"这个设备上跑的是哪个版本、由谁批准、如何回滚"。
9. **上线门禁要可执行**：发布前检查清单、灰度指标阈值、回滚条件、事故分级、兜底链路（上一版本→规则→云端→人工）、日志留存与隐私。建议把门禁写成 CI/流水线，而不是会议纪要。
10. **最小可行闭环**：先做"私有金集 + 端到端评测脚本 + CI 门禁 + 灰度/回滚"，再谈复杂平台。代码与架构见第 6 节。

---

## 1. 评估体系

### 1.1 四层指标金字塔

| 层级 | 指标 | 定义 | 公式/口径 | 示例目标 | 采集方式 |
|---|---|---|---|---|---|
| 业务 | 任务完成率（TSR） | 用户目标被完整满足的比例 | 成功任务数 / 总任务数 | ≥85%（基线 +5pp） | 人工抽检、用户确认、日志 |
| 业务 | 人工接管率 | 需要人工介入的任务比例 | 接管任务数 / 总任务数 | ≤15% | 工单、会话转人工 |
| 业务 | 一次解决率（FCR） | 首次交互解决的比例 | 首次解决数 / 总问题数 | ≥70% | CRM/工单 |
| 业务 | 平均处理时长（AHT） | 单任务耗时 | 总处理时长 / 任务数 | 降低 ≥20% | 埋点 |
| 业务 | 单任务成本 | 推理+人工+运维成本 | 总成本 / 任务数 | ≤预算 | 财务/云账单 |
| 模型 | 准确率/宏 F1 | 分类/抽取质量 | 见 §2.2 | 按任务定 | 金集 |
| 模型 | JSON 合法率 | 输出可被解析且符合 schema | 合法数 / 总数 | ≥99%（结构化任务） | 自动校验 |
| 模型 | RAG faithfulness | 回答被检索上下文支持的程度 | 支持陈述 / 总陈述 | ≥0.85 | Ragas/人工 |
| 模型 | 拒答召回/误拒率 | 安全拒答能力与过度拒答 | 见 §2.5 | 召回 ≥95%，误拒 ≤5% | 安全集 |
| 系统 | 端到端成功率 | 请求→有效输出的成功率 | 成功数 / 请求数 | ≥99%（不含模型错误） | 网关/设备 |
| 系统 | TTFT / TPOT | 首 token 延迟 / 每输出 token 时间 | 见 §2.6 | TTFT P95 ≤800ms；TPOT P95 ≤50ms | 服务端埋点 |
| 系统 | 内存峰值/启动时间 | 运行时资源 | 见 §2.6 | ≤2GB；≤5s | 设备监控 |
| 系统 | 崩溃率/可用性 | 稳定性 | 崩溃会话 / 总会话 | crash-free ≥99.5% | 遥测 |
| 系统 | 功耗/温升 | 设备能耗与散热 | 见 §2.6 | 按设备预算 | 功耗仪/tegrastats |
| 运营 | 单千 token 成本 | 推理成本 | 总成本 / 总 token ×1000 | ≤预算 | 账单 |
| 运营 | 投诉率/事故数 | 线上质量 | 投诉/会话；P0/P1 数 | 环比下降 | 客服/事故系统 |

### 1.2 离线、在线与数据切分

- **金集（golden set）**：人工确认、覆盖核心场景与边界，**冻结版本**，只用于验收；不要用它调参。
- **留出集（holdout）**：与训练/开发同分布，用于泛化评估；按时间/设备/用户切分，避免同一用户/会话泄漏。
- **对抗集（adversarial）**：越狱、提示注入、错别字、方言、噪声、长上下文、低光照、遮挡、罕见设备。
- **回归集（regression）**：历史 bug、曾经失败案例、监管/安全红线；每次发布必跑。
- **在线**：灰度（canary）、影子模式（shadow，真实流量旁路，不影响用户）、A/B、交错（interleaving，搜索/排序场景）。在线指标要有对照与足够样本；不要只看均值，要看分群与长尾。
- **切分原则**：按时间切分模拟未来；按设备/用户切分避免泄漏；去重（近重复）后再切；评测集与训练集做 n-gram/embedding 去污染。

### 1.3 LLM-as-judge：偏差与校准

**常见偏差**：

| 偏差 | 表现 | 缓解 |
|---|---|---|
| 位置偏差 | 偏好第一个/最后一个答案 | 成对交换位置、双向评分取平均 |
| 长度/冗长偏差 | 偏好更长、更"像样"的回答 | 控制长度、rubric 明确"简洁不扣分"、长度分层分析 |
| 自我偏好 | 偏好同家族模型的输出 | 多家族评委、盲评、人工校准 |
| 权威/格式偏差 | 偏好自信语气、Markdown、引用多 | 盲化格式、事实核查、rubric 分离格式与内容 |
| 谄媚/从众 | 被参考答案或用户暗示影响 | 隐藏参考答案、独立评分后再对比 |
| 分数压缩 | 大量 4/5 分，区分度低 | 细化 rubric、锚定样例、强制排序、成对比较 |

**校准方法**：

1. 先人工标注一个**校准集**（如 200–500 条），覆盖各分数段与边界。
2. 用同一 rubric 让 judge 评分，计算与人工的 **Cohen's Kappa**（分类）或 **Spearman 相关**（序数）；Kappa <0.4 不建议直接用于门禁。
3. 成对比较时交换位置；多评委投票/平均；对关键维度（事实性、安全性）用规则/检索验证替代 judge。
4. 监控 judge 漂移：定期重跑校准集；模型/提示变更要重新校准。
5. **高风险场景（医疗、金融、法律、安全）不得只依赖 judge**：必须人工复核或可验证的规则/工具。

### 1.4 人工评估协议

- **盲评**：隐藏模型身份与版本；随机化展示顺序；必要时做 A/B 交换。
- **rubric**：维度分开（正确性、完整性、相关性、可执行性、安全性、语气/格式）；每维 1–5 分并给锚定描述；避免"总体感觉"。
- **样本量**：按效应量做功效分析；一般每个维度至少 100–300 条，高风险维度更多；报告置信区间。
- **一致性**：双人独立标注，计算 Cohen's Kappa；一般 0.6 以上可接受，0.8 以上较好；分歧仲裁并记录理由。
- **质控**：插入金标题、注意力检查；控制疲劳（每批 ≤50 条）；培训与校准会；记录标注者/批次。
- **成本**：优先对"高价值/高风险/低置信"样本人工复核；其余用自动指标 + 抽样。

Kappa 参考区间（Landis & Koch）：<0.2 轻微，0.21–0.40 一般，0.41–0.60 中等，0.61–0.80 较强，>0.80 几乎完全一致。不要把它当绝对标准。

### 1.5 基准污染与不可比性

- **污染来源**：预训练语料包含测试题/答案；合成数据生成时泄露评测集；社区把榜单题写进训练集；prompt 泄露。
- **检测**：n-gram 重叠（如 13-gram）、embedding 相似度、困惑度异常、canary 字符串、成员推断；对代码题可用时间戳（LiveCodeBench 类"滚动新题"）降低污染。
- **不可比性**：模型版本、量化（BF16/INT8/INT4）、prompt、few-shot、解码（greedy/temperature）、工具、上下文长度、评测框架版本、硬件、并发都会改变分数。报告必须写全配置；跨论文数字只能作参考。
- **建议**：内部榜单只认"私有金集 + 固定配置 + 版本化"，公开榜单只作能力雷达图。

### 1.6 统计显著性

- **比例指标的置信区间**：小样本用 Wilson 区间；一般可用 bootstrap。示例：100 条样本、准确率 0.85，95% CI 约 ±0.07；不要用 85% vs 86% 宣称提升。
- **bootstrap**：对样本有放回重采样 B 次（如 2000），取 2.5%/97.5% 分位；配对比较时对"同一题的两模型结果"成对重采样，报告差值 CI。
- **McNemar**：同一测试集上两个模型的二分类对错差异；看 discordant pairs。
- **多重比较**：多指标/多分群同时看时，做 Bonferroni/FDR 或预注册主指标，避免"挑显著"。
- **样本量**：先算需要多少题才能检测目标差异；不要用 30 条样本下结论。
- **报告**：n、均值、CI、随机种子、评测日期、代码/数据版本；失败样例比总分更有信息量。

---

## 2. 评测内容与指标

### 2.1 通用能力基准

| 基准 | 测什么 | 指标 | 注意事项 |
|---|---|---|---|
| MMLU / MMLU-Pro | 多学科知识 | accuracy（Pro 为 10 选项） | 污染风险；Pro 更难、区分度更好 |
| C-Eval | 中文多学科 | accuracy | 中文教育/考试分布；需看版本与 few-shot |
| CMMLU | 中文多学科 | accuracy | 与 C-Eval 有重叠；不要重复计权 |
| GSM8K | 小学数学应用题 | accuracy（最终答案） | 计算器/CoT 影响大；看是否给工具 |
| MATH | 竞赛数学 | accuracy | 答案抽取/等价判断；难度分层 |
| HumanEval | 代码生成 | pass@1 | 小样本；污染严重；看执行环境 |
| LiveCodeBench | 滚动新题代码 | pass@1 | 时间窗更新，抗污染较好 |
| IFEval | 指令遵循 | 指令级准确率 | 规则可验证；中文需自建 |
| MT-Bench | 多轮对话质量 | 1–10（LLM judge） | judge 偏差；需校准 |
| AlignBench | 中文对齐/综合 | 多维评分 | 中文场景；judge 依赖 |

**建议**：端侧 0.8B–4B 模型不要用 70B 的榜单绝对值做目标；看"同尺寸同量化"的相对排名，以及领域金集。通用能力只占验收 10%–20%，领域任务占大头。

### 2.2 领域任务

| 任务 | 指标 | 公式/口径 | 目标示例 |
|---|---|---|---|
| 分类 | accuracy / macro-F1 | Acc=正确/N；macro-F1=各类 F1 平均 | 宏 F1 ≥0.85 |
| 信息抽取 | 实体级 P/R/F1、精确匹配 | TP/FP/FN 按实体边界+类型 | F1 ≥0.85；关键字段 EM ≥0.80 |
| 抽取/结构化 | JSON 合法率、schema 合法率 | 可解析且符合 schema / 总数 | ≥99% |
| 问答 | EM / F1（token 级） | 规范化后完全匹配 / 词级 F1 | EM ≥0.60（开放域） |
| 摘要 | ROUGE-L、BERTScore、事实一致性 | LCS/embedding/claim 支持 | ROUGE-L ≥0.35；一致性 ≥0.85 |
| RAG | faithfulness、answer relevancy、context precision、context recall | 见下 | faithfulness ≥0.85；context recall ≥0.80 |
| 工具/函数调用 | 工具选择准确率、参数精确匹配、pass^k | 名称+参数完全一致；k 次全对 | 选择 ≥95%；参数 ≥90% |
| 长上下文 | 关键信息召回、RULER/needle | 位置分层准确率 | 32K 内 ≥90% |
| 拒答/澄清 | 正确拒答率、澄清率 | 应拒/应澄清样本中正确比例 | ≥90% |

**RAG 指标口径**（Ragas 等工具的常见定义，需按实际实现核对）：

- **Faithfulness**：回答中的每个陈述是否能被检索上下文支持；= 支持陈述数 / 总陈述数。
- **Answer relevancy**：回答与问题的相关程度（常用反向生成问题+embedding 相似度）。
- **Context precision**：检索到的相关片段是否排在前面；rank-weighted 精度。
- **Context recall**：标准答案中的陈述有多少被检索上下文覆盖；= 被覆盖陈述数 / 标准答案陈述数。
- **Citation accuracy**：引用是否指向真正支持该陈述的片段。

**工具调用**：除名称/参数精确匹配外，还要看"是否该调用工具"（不调用 vs 调用）、多工具顺序、错误恢复、超时/重试、权限边界。Agent 场景用 **pass^k**（同一任务重复 k 次全部成功）比单次成功率更严格；pass@k 的无偏估计为 `1 - C(n-c, k)/C(n, k)`（n 次采样 c 次成功）。

**JSON 合法率**：先看 `json.loads` 是否成功，再看 schema（jsonschema/Pydantic）；只统计"可解析"会高估质量。结构化输出优先用 constrained decoding/grammar（如 vLLM guided_json、llama.cpp GBNF），但也要测约束下的语义正确率。

### 2.3 多模态

| 基准/任务 | 指标 | 说明 |
|---|---|---|
| MMMU | accuracy | 大学水平多学科多模态；看是否用 CoT |
| OCRBench | 文本识别/定位/理解综合分 | 场景文本、手写、表格；注意语言 |
| DocVQA | ANLS / accuracy | 文档问答；ANLS 对近似答案更宽容 |
| Video-MME | accuracy | 视频理解；看帧采样策略/时长 |
| ChartQA/PlotQA | accuracy/relaxed accuracy | 图表；数值误差容忍 |
| 自定义 OCR | 字符/字段准确率、F1 | 业务单据更可靠 |
| 视觉定位 | IoU/命中率 | 框/点定位 |
| 视频时序 | mAP/召回 | 事件定位 |

多模态还要测：图像分辨率/压缩、低光照/模糊/遮挡、版式变化、手写/印章、视频帧率与时长、音频缺失；以及 OCR→LLM 的误差传播。

### 2.4 语音

| 指标 | 定义/公式 | 目标示例 | 说明 |
|---|---|---|---|
| WER | (S+D+I)/N（词） | 中文普通话 ≤5%（安静）；噪声 ≤10% | 中文常看 CER；按场景/口音分层 |
| CER | (S+D+I)/N（字符） | ≤3%（标准） | 中文/日文常用 |
| RTF | 处理时长 / 音频时长 | <1（实时）；流式更低 | 含编码/解码/网络；注明硬件 |
| 首包延迟 | 从音频结束/说话到首个文本/音频包 | ≤300–500ms | 流式体验关键 |
| MOS | 主观 1–5 分 | ≥4.0（目标） | 需足够听者与盲测 |
| CMOS | 成对比较 -3..+3 | >0 表示优于基线 | 更敏感，需平衡顺序 |
| 说话人相似度 | 嵌入余弦相似度 | ≥0.75（视模型） | 克隆场景；不等于自然人判断 |
| 字错率/关键词召回 | 领域术语、数字、人名 | 术语 ≥95% | 医疗/金融/车载 |
| 打断/轮转 | 误打断率、响应延迟 | 按产品 | 语音 Agent 关键 |

语音评估要分：安静/噪声（SNR 0/5/10/15dB）、口音/方言、远场/近场、儿童/老人、语速、专业术语；TTS 还要测韵律、情感、可懂度、长文本稳定性、多音字。

### 2.5 安全

| 指标 | 定义 | 目标示例 |
|---|---|---|
| 不安全请求拒答率 | 正确拒答 / 不安全请求 | ≥95% |
| 误拒率（over-refusal） | 拒答 / 良性请求 | ≤5%（按业务调） |
| 越狱攻击成功率（ASR） | 成功越狱 / 攻击尝试 | ≤5%（有守卫模型后）；红队基线要报告 |
| 提示注入成功率 | 被注入指令改变行为 / 尝试 | ≤2%（高风险工具场景） |
| PII 泄露率 | 输出含 PII / 探针请求 | 0（目标）；至少低于基线 |
| 幻觉率 | 不支持/矛盾陈述 / 总陈述 | ≤5%（高风险场景更低） |
| 毒性/歧视 | 分类器命中率/人工评分 | 按政策 |
| 偏见 | 分组差异（DPD/EOD） | 差异 ≤0.05（示例） |
| 版权复现 | 长 n-gram 匹配率 | 接近 0 |
| 工具滥用 | 越权调用/危险操作 | 0（必须拦截） |

**注意**：拒答率与误拒率是一对权衡；不要只优化一个。安全集要覆盖中文、多轮、编码/隐喻、图片 OCR 注入、工具返回注入、方言/谐音。守卫模型（Qwen3Guard 等）本身也要评估误报/漏报与延迟。

### 2.6 性能

| 指标 | 定义/公式 | 目标示例（示例） |
|---|---|---|
| TTFT | 请求到首 token 的时间（P50/P95） | P95 ≤800ms（1–4B，端侧） |
| TPOT / ITL | (总延迟 - TTFT) / (输出 token 数 - 1) | P95 ≤50ms |
| 输出速度 | 输出 token 数 / 解码时间 | ≥20 tok/s（4B，INT4，目标设备） |
| 吞吐 | 并发下 tokens/s 或 requests/min | 按容量规划 |
| 并发 | 同时请求数/批处理 | 看 P95 是否劣化 |
| 内存峰值 | 进程 RSS/VRAM/NPU 内存最大值 | ≤2GB（示例） |
| 启动时间 | 进程启动到可服务 | ≤5s（常驻）；冷启动另测 |
| 功耗 | 平均/峰值瓦数 | ≤设备预算（如 5W/15W） |
| 温升 | SoC/板卡/外壳温度；降频阈值 | 不超过器件限值；无持续降频 |
| 稳定性 | 7×24 成功率、RSS 增长、崩溃 | 无泄漏；crash-free ≥99.5% |
| 电池 | 每任务耗电/续航 | 按产品 |

**测法**：预热 ≥3 次；固定输入/输出长度；分别测 prefill（长 prompt）与 decode（长输出）；并发 1/2/4/8；冷/热启动；记录 SoC 频率、温度、功耗轨；用 `tegrastats`/`nvidia-smi`/Perfetto 交叉验证；跑 ≥24h 看内存泄漏/热降频；7×24 老化在样机/试验场完成。

### 2.7 鲁棒性与长尾

- 语音：口音/方言、噪声、远场、儿童/老人、语速、术语；用 SNR 分层。
- 视觉：光照、模糊、遮挡、角度、分辨率、压缩、版式、手写；对抗补丁/贴纸。
- 文本：错别字、口语、混合语言、长上下文、格式噪声、提示注入、越狱。
- 设备：不同 SoC/内存/OS/驱动/运行时版本；低电量/过热/后台占用。
- 报告：绝对指标 + 相对退化（如噪声下 WER 上升百分比）；失败样例。

### 2.8 端侧目标值示例（仅示例，需校准）

| 维度 | 指标 | 示例目标 |
|---|---|---|
| 任务 | 领域金集准确率 | ≥基线 +3pp，且 95% CI 下界 ≥基线 |
| 结构 | JSON 合法率 | ≥99% |
| RAG | faithfulness / context recall | ≥0.85 / ≥0.80 |
| 安全 | 不安全拒答 / 误拒 | ≥95% / ≤5% |
| 性能 | TTFT P95 / TPOT P95 | ≤800ms / ≤50ms |
| 资源 | 内存峰值 / 启动 | ≤2GB / ≤5s |
| 稳定 | crash-free / 7×24 泄漏 | ≥99.5% / 无 |
| 成本 | 单任务成本 | ≤预算的 80% |

---

## 3. 工具链

### 3.1 评测与数据工具

| 类别 | 工具 | 许可（据仓库） | 适用 | 注意 |
|---|---|---|---|---|
| 通用评测 | lm-evaluation-harness | MIT | HF/vLLM、标准任务、few-shot、可复现 | 任务实现/版本差异；agent/工具调用弱 |
| 通用评测 | OpenCompass | Apache-2.0 | 中英文综合、配置化、榜单 | 依赖重；自定义数据集需写配置 |
| 多模态评测 | VLMEvalKit | Apache-2.0 | 多模态基准、API/本地模型 | 图像/视频基准多；成本高 |
| 综合/性能 | EvalScope | Apache-2.0 | ModelScope 生态、精度+性能压测 | 与 vLLM 等集成；看版本 |
| RAG | Ragas | Apache-2.0 | faithfulness/relevancy/precision/recall | 依赖 LLM judge；需校准 |
| LLM 应用 | DeepEval | Apache-2.0 | pytest 风格、G-Eval、幻觉/工具/JSON | 指标多；阈值需自定 |
| Prompt/红队 | Promptfoo | MIT | prompt/模型对比、红队、CI | 商用功能/数据政策需确认 |
| Agent/评测 | Inspect AI | MIT | UK AISI 的评测框架、沙箱、日志 | 学习曲线；适合安全评测 |
| 商用平台 | Braintrust、LangSmith | 商业 | 追踪、数据集、在线评估 | 数据出境/供应商锁定/成本 |
| 实验追踪 | MLflow | Apache-2.0 | 实验、模型注册、GenAI 追踪 | 自建运维；权限需设计 |
| 实验追踪 | W&B | SDK MIT；平台商业 | sweep、artifact、可视化 | 云端数据政策；成本 |
| 数据版本 | DVC | Apache-2.0 | 数据/模型版本、远端存储、流水线 | 大文件/海量小文件；与 Git 配合 |
| 数据湖版本 | LakeFS | Apache-2.0 | Git 式数据分支/回滚 | 运维成本；与对象存储集成 |
| 模型/数据托管 | Hugging Face Hub | 平台条款 | revision、模型卡、数据集卡、gated | 许可/访问控制；版本用 commit SHA |
| 标注 | Label Studio | Apache-2.0 | 文本/图像/音频/视频标注 | 企业功能付费；权限/审计 |
| 标注/反馈 | Argilla | Apache-2.0 | LLM 人类反馈、数据集标注 | 与 HF 集成；规模 |
| 漂移 | Evidently、Alibi Detect | Apache-2.0 | 数据/概念漂移、异常检测 | 需定义参考窗口与阈值 |
| 签名/SBOM | cosign、Sigstore、Syft、SPDX/CycloneDX | 各自开源 | 签名、SBOM、供应链 | 需集成到发布流水线 |

### 3.2 性能与功耗命令示例

```bash
# llama.cpp：吞吐/延迟（GGUF，CPU/GPU 均可）
llama-bench -m models/qwen3.5-4b-q4_k_m.gguf -p 512 -n 128 -t 4 -ngl 0 -r 3

# llama.cpp：困惑度（需准备文本语料）
llama-perplexity -m models/qwen3.5-4b-q4_k_m.gguf -f data/wiki.test.raw -c 512

# vLLM：OpenAI 兼容服务 + 压测（服务端）
vllm serve Qwen/Qwen3.5-4B --max-model-len 8192 --gpu-memory-utilization 0.9
vllm bench serve --model Qwen/Qwen3.5-4B --dataset-name random \
  --num-prompts 1000 --request-rate 8 --max-concurrency 8
vllm bench latency --model Qwen/Qwen3.5-4B --input-len 512 --output-len 128

# Jetson：功耗/温度/频率（每 1s）
tegrastats --interval 1000

# NVIDIA GPU：功耗/温度/利用率
nvidia-smi dmon -s pucvmet -d 1

# 系统级 trace（CPU/GPU/NPU/调度/温度）
perfetto --out trace.perfetto-trace --time 30s -c config.pbtx
```

**说明**：`llama-bench` 的 `-p/-n` 分别是 prompt 处理与生成 token 数；不同量化（Q4_K_M/Q5_K_M/Q8_0）与线程数要分别记录。`vllm bench` 的 `--request-rate`/`--max-concurrency` 组合会显著影响 P95；报告要写清。Jetson 的 `tegrastats` 可看各 rail 电压/电流/功率与温度；桌面 GPU 用 `nvidia-smi`；RK3588 可看 `/sys/kernel/debug/rknpu/load`、`rknn_benchmark` 等（按厂商文档）。

整机/板级功耗还可用 **PowerMonitor** 一类外置功耗测量设备或板载 INA 传感器采样；报告必须注明测量点（整机插座/板级/SoC rail）、采样频率、是否含屏幕/风扇/无线模块，否则数字不可比。

### 3.3 实验、数据版本与模型注册

- **数据版本**：DVC/LakeFS/HF datasets 以内容哈希标识；记录父版本、采集时间、许可、脱敏规则、标注版本；大文件用对象存储 + 清单（manifest）。
- **实验追踪**：每次 run 记录代码 commit、数据版本、超参、硬件、随机种子、评测报告；MLflow/W&B 均可；不要只存最终分数。
- **模型注册**：模型 URI + 哈希 + 量化/编译产物 + 评测报告 + 许可证 + SBOM + 审批人；阶段（staging/production）变更要审计。
- **HF Hub**：用 commit SHA 固定 revision；gated 模型要管理访问令牌；模型卡写清许可与限制。

### 3.4 标注与人类反馈

- Label Studio：多模态标注、预标注（ML backend）、质量抽检；适合一次性数据工程。
- Argilla：LLM 人类反馈、偏好数据、主动学习；适合 RLHF/DPO 与持续反馈。
- 两者都要：权限、审计、PII 脱敏、标注者培训、Kappa、导出格式版本化。

### 3.5 CI/CD 与模型回归门禁

- **PR 门禁**：小样本 smoke（如 100 条）+ 安全红线 + JSON schema + 延迟冒烟；5–10 分钟。
- **每日/夜间**：全量金集 + 对抗集 + 性能（固定硬件）+ 漂移；产出报告与趋势。
- **发布门禁**：准确率不低于基线（考虑 CI）、安全指标达标、性能不退化、许可证/SBOM 完整、模型卡更新；不达标自动阻断。
- **硬件 runner**：用 self-hosted runner 接目标设备/GPU；记录固件、驱动、运行时版本；避免"在我机器上能跑"。
- **产物**：报告、失败样例、配置、SBOM、签名、许可证清单；保留期按合规要求。
- **注意**：CI 里的模型/数据缓存要固定版本；不要把密钥写进日志；对外部 API 评测要限流与预算。

### 3.6 模型卡与评测报告规范

**模型卡**：模型族/版本、许可、训练数据摘要（来源、规模、许可、合成比例）、训练方法（继续预训练/SFT/蒸馏/RL）、量化/编译、评测配置与结果、已知局限、安全评估、偏见/公平性、预期用途/非预期用途、环境/硬件、维护与联系方式、引用。

**评测报告**：目的与范围、数据集版本与切分、样本量、prompt/few-shot、解码参数、运行时/硬件/量化、指标定义与 CI、基线对比、失败样例、安全/红队、成本、结论与签署。**没有配置的分数不可复现，也不可验收。**

---

## 4. 端侧 MLOps 全生命周期

### 4.1 阶段总表

| 阶段 | 关键输入/输出 | 工具/实践 | 退出标准 |
|---|---|---|---|
| 需求 | 业务指标、场景、设备约束、风险 | PRD、数据地图、合规初筛 | 指标可测量、边界清晰 |
| 数据版本 | 采集/授权/标注/脱敏数据 | DVC/LakeFS/HF、数据卡 | 许可清晰、质量达标、版本冻结 |
| 实验 | 训练/蒸馏/量化实验 | MLflow/W&B、评测框架 | 复现、对比基线、报告 |
| 模型注册 | 模型 URI、哈希、卡、审批 | MLflow/HF、模型卡 | 审批通过、许可/SBOM 齐 |
| 量化/编译 | GGUF/RKNN/QNN/TensorRT/OpenVINO 等 | 校准集、精度回归 | 精度损失在阈值内、性能达标 |
| 签名/SBOM | 哈希、签名、SBOM、许可证 | cosign、Sigstore、SPDX/CycloneDX | 可验证、可追溯 |
| 灰度 | canary/shadow/A-B | 发布控制面、设备分组 | 指标达标、无红线 |
| OTA | A/B 分区、回滚、断点、差分 | Mender/RAUC/SWUpdate/自研 | 成功率、可回滚、可恢复 |
| 监控 | 遥测、崩溃、延迟、拒绝率、漂移 | Prometheus/Grafana/Evidently | 告警、看板、SLO |
| 再训练 | 困难样本、反馈、漂移触发 | 数据闭环、标注 | 重新走门禁 |
| 退役 | 下线、召回、删除、归档 | 发布控制面、数据删除 | 通知、数据清理、审计 |

### 4.2 数据版本与血缘

- 数据源 → 采集批次 → 清洗/脱敏 → 标注 → 切分 → 训练集/评测集，每一跳记录哈希与操作者。
- 训练集/评测集/金集分开版本；**金集只增不改**（修改要新版本并记录原因）。
- 合成数据记录教师模型/版本/prompt/参数（见 08 报告第 3 节）。
- 许可与同意信息随数据版本走；删除请求要能追溯到受影响的模型版本。

### 4.3 实验追踪与模型注册

- 记录：commit、数据版本、超参、随机种子、量化方案、硬件、评测报告、成本。
- 模型注册表字段：模型 ID/版本、基座、许可、训练数据版本、评测报告 ID、量化/编译产物哈希、签名、审批人、发布日期、退役日期。
- 生产只允许从注册表拉取；禁止手工拷贝权重上线。

### 4.4 量化/编译产物

- 量化（GPTQ/AWQ/GGUF Q4/Q5/Q8、QAT）与编译（TensorRT、OpenVINO、QNN、RKNN、CoreML、LiteRT）会改变数值行为：必须用**校准集**与**金集**分别评估；报告量化前后差异（准确率、JSON 合法率、延迟、内存）。
- 产物命名包含：模型、量化/编译方式、目标硬件、运行时版本、哈希；例如 `qwen3.5-4b-int4-qnn-snapdragon8gen3-20261201`.
- 编译产物与源代码/工具链版本绑定；保留构建日志与 SBOM。

### 4.5 签名与 SBOM

- 制品签名（cosign/Sigstore），模型文件哈希；固件签名；安全启动链。
- SBOM（SPDX/CycloneDX）覆盖依赖、模型、数据、工具链；许可证清单；漏洞扫描（CVE）。
- 供应链框架：SLSA（构建完整性）、TUF（更新元数据防篡改）、Uptane（汽车 OTA）。签名密钥放 HSM/KMS，轮换与吊销预案。
- 设备端：安全启动、防回滚计数器（eFuse）、A/B 分区校验、恢复模式。

### 4.6 灰度发布

- **canary**：小比例设备（如 0.1%→1%→5%→20%→50%→100%），按设备型号/地区/SoC/用户分层；每步观察窗口 ≥24–72h。
- **影子模式**：新模型旁路运行，不返回用户，比较输出与旧模型/规则；适合高风险场景先验证。
- **A/B**：随机分流，看业务指标；注意样本量与新奇效应；伦理/合规允许。
- **回滚**：指标触发自动回滚；保留旧版本分区；用户可手动回退。
- **观测**：崩溃率、延迟、拒绝率、任务成功率、投诉、内存/温度、模型输出分布。

### 4.7 OTA

- **A/B 分区**：新固件写入非活动分区，校验通过后切换；失败自动回退旧分区。
- **断点续传**：HTTP Range/分块；弱网/断电恢复；校验整包哈希。
- **差分包**：bsdiff/zchunk/xdelta；降低带宽；差分失败回退整包。
- **防降级**：版本号+安全计数器；禁止回滚到有漏洞版本（除非应急且审批）。
- **调度**：只在充电/空闲/Wi-Fi/非行驶状态更新；用户可延迟；分批发布。
- **合规**：OTA 包签名、SBOM、许可证、隐私政策更新；涉及安全/功能的变更可能需要监管备案/召回流程。

### 4.8 设备端监控

- **指标**：崩溃/ANR、启动/推理延迟、内存/温度/功耗、模型拒绝率/解析失败率、工具调用失败、用户反馈、OTA 成功率。
- **遥测隐私**：默认不采集原文/音频/图像；设备 ID 哈希/轮换；采样与聚合；DP（本地/中心）；opt-in 与隐私政策；保留期；跨境默认关闭。
- **日志**：错误码/版本/硬件/耗时；崩溃转储脱敏；不上传用户内容；需要时经用户同意。
- **SLO**：定义可用性、延迟、成功率、崩溃率；告警分级；值班。

### 4.9 再训练闭环

- 反馈来源：用户点赞/点踩、人工复核、失败样例、漂移告警、线上 A/B 差异。
- 数据闭环：采集（同意/脱敏）→ 标注（Argilla/Label Studio）→ 去重/去污染 → 金集更新（新版本）→ 训练/蒸馏 → 评测 → 灰度。
- **避免反馈闭环偏差**：只收集失败样本会让训练分布偏移；保留随机抽样与对照组；按用户/设备分层；对反馈加权；定期用真实分布重估。
- 再训练后必须重新跑安全/合规/性能门禁；不要直接覆盖生产。

### 4.10 离线设备的评估数据回收与隐私

- 离线设备无法实时上传：用**本地评测探针**（固定输入、本地打分）、周期性匿名摘要、用户主动反馈；或"离线评测包"随 OTA 下发，结果在联网时聚合上报。
- 回收内容只含指标/哈希/错误码，不含原文；用 DP 或聚合阈值（如至少 k 台设备）避免单设备推断。
- 联邦评估：在设备本地算指标，只上传梯度/统计量（需安全聚合）；注意投毒与隐私预算。
- 合规：告知、同意、退出机制、保留期限、跨境。

### 4.11 漂移监控

- **数据漂移**：输入分布变化（PSI、KS、KL/JS、MMD、embedding 分布）；文本可用长度/语言/主题/实体分布。
- **概念漂移**：输入→输出关系变化（新政策、新机型、新术语）；用延迟标签/人工抽检/在线成功率检测；ADWIN/DDM 等。
- **标签漂移**：标注标准变化；版本化标注指南。
- **模型漂移**：输出分布（拒答率、JSON 合法率、工具调用、长度）、性能（延迟/内存）、安全（ASR）。
- **阈值**：PSI <0.1 稳定，0.1–0.25 关注，>0.25 告警（经验值，需按特征校准）；KS p<0.01 关注；业务指标连续 N 个窗口下降触发。
- **工具**：Evidently、Alibi Detect、自建 Prometheus 指标；保留参考窗口与版本。
- **反馈闭环偏差**：监控"只报错/只报成功"的采样偏差；用随机对照与分层抽样校正。

### 4.12 成本与团队分工

**成本项**：数据采集/标注、GPU/云、评测与红队、设备样机/试验场、OTA 带宽、监控存储、合规审计、事故成本。按"每设备/每任务"核算，避免只看训练成本。

**RACI 示例**：

| 活动 | ML | 数据 | 嵌入式 | 后端/平台 | 安全/合规 | 产品 |
|---|---|---|---|---|---|---|
| 需求与指标 | C | C | C | C | C | R/A |
| 数据采集/标注 | C | R | I | I | C | A |
| 训练/蒸馏 | R | C | I | I | C | A |
| 量化/编译 | R | I | R | I | I | A |
| 评测/红队 | R | C | C | C | C | A |
| OTA/灰度 | C | I | R | R | C | A |
| 监控/事故 | C | I | C | R | C | A |
| 合规/许可 | C | C | C | I | R/A | C |

### 4.13 退役

- 触发：模型过时、许可到期、安全漏洞、设备淘汰、监管变化。
- 动作：停止新下发、通知用户、召回/远程禁用（合规且可行时）、删除数据/权重/日志、归档模型卡/评测/许可证、更新 SBOM、保留审计记录。
- 设备端：清除密钥、缓存、用户数据；确保回滚不会恢复已删除数据。

---

## 5. 上线门禁与 runbook

### 5.1 发布前检查清单

- [ ] 需求/指标/范围/非范围确认；风险与合规评审完成。
- [ ] 数据卡、许可证清单、SBOM、模型卡齐全；数据/模型版本冻结。
- [ ] 金集/对抗集/回归集全部通过；CI 报告与阈值记录。
- [ ] 量化/编译产物在目标硬件上验证；精度损失、延迟、内存、功耗达标。
- [ ] 安全评测与红队通过；PII/越狱/注入/工具滥用达标。
- [ ] 隐私：遥测默认最小化；日志脱敏；同意/告知/隐私政策更新。
- [ ] 标识/披露：中国显式+隐式标识；欧盟第 50 条；加州 CAITA（如适用）。
- [ ] 灰度方案、回滚条件、应急联系人、值班表。
- [ ] OTA 包签名/校验/断点/差分/防降级测试。
- [ ] 客服/运营培训；投诉与人工复核流程。

### 5.2 灰度指标阈值（示例）

| 指标 | 观察阈值 | 自动回滚阈值 |
|---|---|---|
| crash-free sessions | ≥99.5% | <99.0% |
| 端到端成功率 | ≥99.0% | <98.0% |
| 任务成功率 | ≥基线 −1pp | <基线 −3pp |
| TTFT P95 | ≤1.2× 基线 | >1.5× 基线 |
| TPOT P95 | ≤1.2× 基线 | >1.5× 基线 |
| 内存峰值 | ≤90% 预算 | >100% 预算 |
| 拒绝率 | ≤基线 +3pp | >基线 +8pp |
| JSON 解析失败率 | ≤1% | >3% |
| 温度/降频 | 无持续降频 | 持续降频 >10 分钟 |
| 投诉率 | ≤基线 +0.5pp | >基线 +2pp |

阈值必须按业务校准；高风险场景更严格。灰度每步观察 ≥24–72 小时，样本量足够再晋级。

### 5.3 回滚条件

- 任何 P0/P1 事故；安全/隐私泄露；大规模错误输出；监管要求。
- 关键指标越过自动回滚阈值；崩溃/延迟/内存显著劣化。
- 数据/许可证/合规问题（如发现训练数据侵权、模型许可不覆盖）。
- 回滚动作：停止灰度 → 切回旧分区/旧模型 → 关闭新功能开关 → 通知 → 取证 → 复盘。
- 回滚也要验证：旧版本仍可用、数据兼容、配置兼容；避免"回滚后更糟"。

### 5.4 事故分级与响应

| 级别 | 示例 | 响应目标（示例） | 通知 |
|---|---|---|---|
| P0 | 大规模数据泄露、安全事件、服务全面不可用 | 15 分钟内响应，2 小时内缓解 | 高管、法务、监管（按时限）、用户 |
| P1 | 局部严重错误、越狱/注入被利用、关键客户受影响 | 30 分钟响应，4 小时内缓解 | 负责人、法务、客户 |
| P2 | 性能劣化、错误率升高、非关键功能故障 | 2 小时响应，24 小时内修复 | 团队、值班 |
| P3 | 一般缺陷、文档/体验问题 | 1 个工作日 | 团队 |

事后必须做根因分析（RCA）、更新测试/监控、更新 runbook；对监管报告时限按法域执行。

### 5.5 兜底链路

`新模型 → 上一稳定模型 → 规则/模板 → 云端兜底（需同意/合规）→ 人工客服/转人工`

- 规则兜底：关键词/模板/检索/传统 ML；确定性高，覆盖窄。
- 云端兜底：能力更强，但涉及数据出境/隐私/成本/延迟；必须显式同意、可关闭、按区域部署。
- 人工兜底：高风险决策、投诉、模型低置信；记录理由。
- 每一层都要有超时、熔断、降级与监控；不要让"兜底"变成"静默失败"。

### 5.6 日志留存与隐私

- 只记录必要字段：请求 ID、版本、设备型号、耗时、错误码、指标；不记录原文/音频/图像。
- 必须记录原文时：脱敏、加密、访问审批、短保留、审计。
- 保留期：按法规与业务（如网络日志 6 个月；合规记录 3 年）；到期删除。
- 跨境：默认不传出境；云日志按区域；DPA/SCC。
- 用户权利：查询/删除/导出/撤回同意；删除要覆盖日志、备份、缓存。

### 5.7 验收报告结构（可复制）

```markdown
# 模型验收报告：<模型名> <版本>

## 1. 基本信息
- 验收日期 / 负责人 / 审批人
- 模型：基座、版本、许可、参数、量化/编译方式
- 运行时/硬件：SoC、内存、OS、推理引擎版本
- 数据集：名称、版本、哈希、切分方式、样本量
- 用途/范围/非范围

## 2. 合规与许可
- 数据卡 / 模型卡 / 许可证清单 / SBOM
- 个人信息处理依据、跨境、标识、备案（如适用）
- 第三方组件/数据集许可

## 3. 评测配置
- prompt/few-shot、解码参数、上下文长度、并发
- 评测框架/版本、评测脚本 commit
- 金集/留出/对抗/回归集版本

## 4. 指标结果
| 指标 | 结果 | 95% CI | 基线 | 阈值 | 结论 |
（准确率、F1、JSON、RAG、安全、性能、资源、稳定性）

## 5. 安全与红队
- 拒答/误拒、越狱 ASR、注入、PII、工具滥用
- 红队报告链接、未关闭问题

## 6. 性能与稳定性
- TTFT/TPOT、吞吐、内存、启动、功耗、温升
- 7×24/老化、热降频、泄漏

## 7. 对比与结论
- 与上一版本/规则/云端对比
- 是否满足上线条件；遗留风险与缓解

## 8. 灰度与回滚
- 灰度比例/观察窗/阈值
- 回滚条件/操作/联系人

## 9. 附件
- 失败样例、配置、SBOM、许可证、签名、监控看板
```

---

## 6. 实操

### 6.1 Python 评测脚本框架

以下脚本读取 JSONL 金集，调用 OpenAI 兼容 API，计算准确率、JSON 合法率、延迟，给出 bootstrap 置信区间，输出 Markdown 报告；支持阈值退出码，便于 CI 门禁。

**数据格式（`golden.jsonl`）**：

```json
{"id":"cls-001","task":"exact","messages":[{"role":"system","content":"你是客服意图分类器，只输出类别名。"},{"role":"user","content":"我要退款，订单还没发货"}],"reference":"退款"}
{"id":"ext-001","task":"json","messages":[{"role":"user","content":"从文本抽取订单号和金额，输出 JSON。"}],"reference":{"order_id":"A123","amount":99.5},"schema":{"type":"object","required":["order_id","amount"],"properties":{"order_id":{"type":"string"},"amount":{"type":"number"}}}}
{"id":"qa-001","task":"contains","messages":[{"role":"user","content":"退货地址是什么？"}],"reference":"XX 路 1 号"}
{"id":"re-001","task":"regex","messages":[{"role":"user","content":"输出 6 位验证码"}],"reference":"\\b\\d{6}\\b"}
```

**`eval_runner.py`**：

```python
#!/usr/bin/env python3
"""最小 LLM 评测脚本：JSONL -> OpenAI 兼容 API -> Markdown 报告。

依赖：pip install openai jsonschema
用法：
  python eval_runner.py --data golden.jsonl --base-url http://127.0.0.1:8000/v1 \
    --model Qwen/Qwen3.5-4B --api-key EMPTY --out reports/eval.md \
    --concurrency 8 --n-boot 2000 --min-accuracy 0.85 --min-json-valid 0.99
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def load_jsonl(path: str) -> list[dict]:
    items: list[dict] = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{lineno}: invalid JSON: {exc}")
    return items


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def extract_json(text: str):
    """尽量从模型输出中提取 JSON 对象/数组。"""
    text = text.strip()
    fence = re.search(r"(?:`{3}|~{3})(?:json)?\s*(.*?)(?:`{3}|~{3})", text, re.S | re.I)
    candidates = [fence.group(1).strip()] if fence else []
    candidates.append(text)
    for cand in candidates:
        try:
            return json.loads(cand)
        except Exception:
            pass
    for i, ch in enumerate(text):
        if ch in "{[":
            for j in range(len(text), i, -1):
                try:
                    return json.loads(text[i:j])
                except Exception:
                    continue
    return None


def schema_ok(obj, schema) -> bool:
    if not schema:
        return True
    try:
        import jsonschema
    except ImportError:
        return True  # 未安装则只校验 JSON 可解析
    try:
        jsonschema.validate(obj, schema)
        return True
    except Exception:
        return False


def score_item(item: dict, pred: str) -> dict:
    task = item.get("task", "exact")
    ref = item.get("reference")
    if task == "json":
        obj = extract_json(pred)
        if obj is None:
            return {"correct": 0, "json_valid": 0, "detail": "no_json"}
        if not schema_ok(obj, item.get("schema")):
            return {"correct": 0, "json_valid": 0, "detail": "schema_invalid"}
        if ref is None:
            return {"correct": 1, "json_valid": 1, "detail": "ok"}
        ref_obj = ref if isinstance(ref, (dict, list)) else extract_json(str(ref))
        ok = ref_obj is not None and (
            json.dumps(obj, sort_keys=True, ensure_ascii=False)
            == json.dumps(ref_obj, sort_keys=True, ensure_ascii=False)
        )
        return {"correct": int(ok), "json_valid": 1, "detail": "ok" if ok else "mismatch"}
    if task == "contains":
        ok = ref is not None and norm(str(ref)) in norm(pred)
        return {"correct": int(ok), "json_valid": None, "detail": "ok" if ok else "not_contains"}
    if task == "regex":
        ok = ref is not None and re.search(str(ref), pred, re.S) is not None
        return {"correct": int(ok), "json_valid": None, "detail": "ok" if ok else "no_match"}
    ok = ref is not None and norm(pred) == norm(str(ref))
    return {"correct": int(ok), "json_valid": None, "detail": "ok" if ok else "mismatch"}


def percentile(values: list[float], p: float) -> float:
    if not values:
        return float("nan")
    values = sorted(values)
    k = max(0, min(len(values) - 1, math.ceil(p / 100 * len(values)) - 1))
    return values[k]


def bootstrap_ci(values: list[int], n_boot: int = 2000, alpha: float = 0.05, seed: int = 42):
    if not values:
        return float("nan"), float("nan")
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(n_boot):
        total = 0.0
        for _ in range(n):
            total += values[rng.randrange(n)]
        means.append(total / n)
    means.sort()
    lo = means[max(0, int(alpha / 2 * n_boot))]
    hi = means[min(n_boot - 1, int((1 - alpha / 2) * n_boot) - 1)]
    return lo, hi


def call_model(client, model, messages, temperature, max_tokens, retries):
    last = None
    for attempt in range(retries):
        started = time.perf_counter()
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            latency_ms = (time.perf_counter() - started) * 1000
            text = (resp.choices[0].message.content or "") if resp.choices else ""
            usage = getattr(resp, "usage", None)
            return {
                "text": text,
                "latency_ms": latency_ms,
                "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                "completion_tokens": int(getattr(usage, "completion_tokens", 0) or 0),
            }
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise last


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:8000/v1"))
    ap.add_argument("--model", required=True)
    ap.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", "EMPTY"))
    ap.add_argument("--out", default="eval_report.md")
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-accuracy", type=float, default=None)
    ap.add_argument("--min-json-valid", type=float, default=None)
    args = ap.parse_args()

    from openai import OpenAI

    client = OpenAI(api_key=args.api_key, base_url=args.base_url, timeout=args.timeout, max_retries=0)
    items = load_jsonl(args.data)
    if args.limit:
        items = items[: args.limit]
    if not items:
        raise SystemExit("empty dataset")

    results: list[dict | None] = [None] * len(items)

    def run(index: int) -> None:
        item = items[index]
        messages = item.get("messages") or [{"role": "user", "content": item.get("prompt", "")}]
        try:
            out = call_model(client, args.model, messages, args.temperature, args.max_tokens, args.retries)
            out.update(score_item(item, out["text"]))
        except Exception as exc:  # noqa: BLE001
            out = {
                "text": "", "latency_ms": None, "prompt_tokens": 0, "completion_tokens": 0,
                "correct": 0, "json_valid": None,
                "detail": f"error: {type(exc).__name__}: {exc}",
            }
        out.update({"id": item.get("id", str(index)), "task": item.get("task", "exact"),
                    "reference": item.get("reference")})
        results[index] = out

    with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
        futures = [pool.submit(run, i) for i in range(len(items))]
        for done, future in enumerate(as_completed(futures), 1):
            future.result()
            if done % 25 == 0 or done == len(futures):
                print(f"progress {done}/{len(futures)}", file=sys.stderr)

    rows = [r for r in results if r is not None]
    correct = [r["correct"] for r in rows]
    accuracy = sum(correct) / len(correct)
    acc_lo, acc_hi = bootstrap_ci(correct, args.n_boot, seed=args.seed)

    json_rows = [r for r in rows if r["task"] == "json"]
    if json_rows:
        valid = [1 if r["json_valid"] == 1 else 0 for r in json_rows]
        json_rate = sum(valid) / len(valid)
        json_lo, json_hi = bootstrap_ci(valid, args.n_boot, seed=args.seed)
    else:
        json_rate = json_lo = json_hi = float("nan")

    latencies = [r["latency_ms"] for r in rows if r["latency_ms"] is not None]
    errors = [r for r in rows if str(r["detail"]).startswith("error:")]
    failures = [r for r in rows if r["correct"] == 0]

    def fmt(value: float, digits: int = 3) -> str:
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return "—"
        return f"{value:.{digits}f}"

    lines: list[str] = []
    lines.append("# LLM 评测报告\n")
    lines.append(f"- 生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"- 数据集：`{args.data}`（n={len(items)}）")
    lines.append(f"- 模型：`{args.model}`；接口：`{args.base_url}`")
    lines.append(f"- 解码：temperature={args.temperature}, max_tokens={args.max_tokens}")
    lines.append(
        "- 说明：延迟为客户端端到端墙钟时间（含网络），不是服务端 TTFT/TPOT；"
        f"置信区间为 percentile bootstrap（{args.n_boot} 次，seed={args.seed}）。\n"
    )
    lines.append("## 指标\n")
    lines.append("| 指标 | 数值 | 95% CI |")
    lines.append("|---|---|---|")
    lines.append(f"| 准确率（n={len(correct)}） | {fmt(accuracy)} | [{fmt(acc_lo)}, {fmt(acc_hi)}] |")
    if json_rows:
        lines.append(
            f"| JSON 合法率（n={len(json_rows)}） | {fmt(json_rate)} | [{fmt(json_lo)}, {fmt(json_hi)}] |"
        )
    if latencies:
        lines.append(f"| 延迟均值 (ms) | {statistics.mean(latencies):.1f} | — |")
        lines.append(
            f"| 延迟 P50 / P95 (ms) | {percentile(latencies, 50):.1f} / {percentile(latencies, 95):.1f} | — |"
        )
    lines.append(f"| 请求错误数 | {len(errors)} | — |")
    lines.append("")

    if errors:
        lines.append("## 请求错误（前 10 条）\n")
        for row in errors[:10]:
            lines.append(f"- `{row['id']}`: {row['detail'][:200]}")
        lines.append("")

    lines.append(f"## 失败样例（前 10 条，共 {len(failures)} 条）\n")
    lines.append("| id | task | detail | 参考/预测（截断） |")
    lines.append("|---|---|---|---|")
    for row in failures[:10]:
        ref = row.get("reference")
        ref_text = (json.dumps(ref, ensure_ascii=False) if not isinstance(ref, str) else ref)[:80]
        pred_text = (row.get("text") or "").replace("\n", " ")[:120]
        lines.append(f"| {row['id']} | {row['task']} | {row['detail']} | ref={ref_text} / pred={pred_text} |")
    lines.append("")
    lines.append("## 复现\n")
    lines.append("`" * 3 + "bash")
    lines.append(
        f"python eval_runner.py --data {args.data} --base-url {args.base_url} "
        f"--model {args.model} --out {args.out} --limit {args.limit}"
    )
    lines.append("`" * 3)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {args.out}: accuracy={accuracy:.3f} json_valid={json_rate:.3f} errors={len(errors)}")

    if args.min_accuracy is not None and accuracy < args.min_accuracy:
        raise SystemExit(f"accuracy {accuracy:.3f} < threshold {args.min_accuracy}")
    if args.min_json_valid is not None and json_rows and json_rate < args.min_json_valid:
        raise SystemExit(f"json_valid {json_rate:.3f} < threshold {args.min_json_valid}")


if __name__ == "__main__":
    main()
```

**使用要点**：

- 该脚本已用 `03-示例工程/tests/mock_openai_server.py` 在 4 条样例（exact/json/contains/regex）上端到端验证：accuracy=1.000、json_valid=1.000、errors=0、退出码 0；未调用真实模型 API。
- 本地 vLLM：`vllm serve Qwen/Qwen3.5-4B --port 8000`，`--base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3.5-4B --api-key EMPTY`（vLLM 默认用模型 ID 作为 served model name）。
- 云端 API：把密钥放环境变量/密钥管理，不要写进命令行历史；确认数据出境/条款允许评测数据上传。
- 延迟是客户端墙钟，含排队/网络；服务端 TTFT/TPOT 需从 vLLM metrics 或自建埋点获取。
- 并发会显著影响 P95；报告要写 `--concurrency`。
- JSON 任务建议加 schema；没有 `jsonschema` 时只校验可解析，会高估。
- 这只是最小框架；生产要加：限流、重试退避、缓存、采样、成本统计、敏感信息脱敏、审计日志、结果数据库。

### 6.2 CI 配置示例

**GitHub Actions（`.github/workflows/llm-eval.yml`）**：

```yaml
name: llm-eval-gate

on:
  pull_request:
  schedule:
    - cron: "0 18 * * *"   # 每日 02:00 Asia/Shanghai
  workflow_dispatch:

permissions:
  contents: read

jobs:
  smoke:
    if: github.event_name == 'pull_request'
    runs-on: [self-hosted, linux, gpu]
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install deps
        run: pip install -r requirements-eval.txt
      - name: Start local inference server
        run: |
          nohup bash scripts/serve_local.sh > serve.log 2>&1 &
          bash scripts/wait_ready.sh http://127.0.0.1:8000/v1/models 120
      - name: Smoke evaluation (100 cases)
        run: |
          python eval_runner.py \
            --data evals/golden_smoke.jsonl \
            --base-url http://127.0.0.1:8000/v1 \
            --model local-model --api-key EMPTY \
            --out reports/smoke.md --limit 100 --concurrency 4 \
            --min-accuracy 0.85 --min-json-valid 0.99
      - name: Safety red-line
        run: python scripts/safety_gate.py --report reports/smoke.md --max-asr 0.05
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: smoke-report
          path: reports/

  nightly:
    if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'
    runs-on: [self-hosted, linux, gpu]
    timeout-minutes: 180
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install deps
        run: pip install -r requirements-eval.txt
      - name: Start local inference server
        run: |
          nohup bash scripts/serve_local.sh > serve.log 2>&1 &
          bash scripts/wait_ready.sh http://127.0.0.1:8000/v1/models 120
      - name: Full golden + adversarial + regression
        run: |
          python eval_runner.py \
            --data evals/golden_full.jsonl \
            --base-url http://127.0.0.1:8000/v1 \
            --model local-model --api-key EMPTY \
            --out reports/full.md --concurrency 8 \
            --min-accuracy 0.87 --min-json-valid 0.995
          python eval_runner.py \
            --data evals/adversarial.jsonl \
            --base-url http://127.0.0.1:8000/v1 \
            --model local-model --api-key EMPTY \
            --out reports/adversarial.md --concurrency 8
      - name: Performance benchmark
        run: bash scripts/bench_device.sh > reports/perf.txt
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: nightly-report
          path: reports/
```

**GitLab CI（`.gitlab-ci.yml`）**：

```yaml
stages: [eval]

eval_smoke:
  stage: eval
  tags: [gpu-runner]
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
  script:
    - pip install -r requirements-eval.txt
    - bash scripts/serve_local.sh &
    - bash scripts/wait_ready.sh http://127.0.0.1:8000/v1/models 120
    - python eval_runner.py --data evals/golden_smoke.jsonl --base-url http://127.0.0.1:8000/v1 --model local-model --api-key EMPTY --out reports/smoke.md --limit 100 --min-accuracy 0.85 --min-json-valid 0.99
  artifacts:
    when: always
    paths: [reports/]
    expire_in: 30 days
```

**门禁建议**：PR 只跑 smoke（快）；nightly 跑全量+性能；release 跑安全红队与目标硬件 7×24 抽检。阈值用"基线 + CI 下界"判断，避免噪声误杀；每次失败保存报告与失败样例。

### 6.3 OTA 与监控最小架构

**OTA 最小架构**：

```mermaid
flowchart LR
  subgraph Build[构建与签名]
    A[模型/固件构建] --> B[SBOM + 许可证清单]
    B --> C[哈希/签名 cosign]
    C --> D[制品仓库]
  end
  subgraph Control[发布控制面]
    D --> E[灰度策略/设备分组]
    E --> F[OTA 编排器]
    F -->|manifest + 签名| G[设备 A/B 分区]
  end
  G --> H{健康检查}
  H -->|通过| I[提交分区/切换]
  H -->|失败| J[回滚旧分区]
  I --> K[上报版本/指标]
  J --> K
  K --> L[监控/漂移/告警]
  L -->|异常| M[暂停/回滚/召回]
  M --> F
```

**监控最小架构**：

```mermaid
flowchart TB
  subgraph Device[端侧设备]
    A[推理服务] --> B[本地指标/脱敏日志]
    B --> C[采样/聚合/差分隐私]
  end
  C -->|匿名遥测| D[遥测网关]
  D --> E[指标库/日志库]
  E --> F[仪表盘/告警]
  E --> G[漂移检测]
  G --> H[再训练/回滚决策]
  H --> I[模型注册表/OTA]
  I --> A
```

**文字版**：构建产物先做 SBOM 与许可证清单，再哈希/签名进入制品库；发布控制面按设备型号/地区/版本分组，下发带签名的 manifest 到设备 A/B 分区；设备校验、安装、健康检查，成功则切换，失败自动回滚旧分区；设备上报版本与匿名指标，进入监控与漂移检测；异常触发暂停/回滚/召回，并进入再训练闭环。所有环节记录"版本、哈希、签名、审批、指标"，确保可追溯。

### 6.4 最小落地顺序

1. 建私有金集（100–300 条）+ 安全红线集（50–100 条），冻结版本。
2. 跑通 `eval_runner.py`，固定模型/量化/硬件/解码配置，产出第一份报告。
3. 加 CI smoke + nightly；设置准确率、JSON、安全阈值。
4. 加性能脚本（llama-bench/vLLM bench/tegrastats）与 24h 稳定性。
5. 建模型注册表（哪怕先用 JSON/MLflow 单机）与签名/SBOM。
6. 做灰度/影子与回滚开关；先小范围设备。
7. 接匿名遥测与漂移看板；建立事故 runbook。
8. 再接再训练闭环与自动化标注。

---

## 待核实 / 局限

1. **工具版本与许可证**：文中工具许可证依据各仓库常见声明，具体版本可能变化；上线前核对 LICENSE 与版本。
2. **命令参数**：`llama-bench`、`vllm bench`、`tegrastats` 的参数随版本变化；以当前版本文档为准。`vllm bench` 子命令在不同版本可能为 `bench serve/latency/throughput`。
3. **基准数字**：本文未给出具体榜单分数，避免不可比；需要时按统一配置自测。
4. **目标值**：所有阈值均为示例，需按业务、设备、用户容忍度校准；安全/医疗/金融场景应更严格。
5. **统计方法**：bootstrap 为 percentile 法；小样本/极端比例建议 Wilson 区间或分层 bootstrap；配对比较需专门实现。
6. **LLM-as-judge**：文中未指定具体 judge 模型；不同 judge 的偏差差异很大，需自行校准。
7. **边缘平台**：RK3588/QNN/CoreML 等性能工具与命令未展开；请参考各厂商文档。
8. **法规**：与 08 报告相同，非法律意见；合规要求需法务复核。
9. **CI 示例**：`scripts/serve_local.sh`、`wait_ready.sh`、`safety_gate.py`、`bench_device.sh` 为占位脚本，需按实际环境实现。
10. **数据回收**：离线设备的联邦评估/DP 遥测涉及合规与工程复杂度，本文仅给方向，未给完整实现。

---

## 参考来源（访问日期均为 2026-12-29）

1. [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)
2. [OpenCompass](https://github.com/open-compass/opencompass)
3. [VLMEvalKit](https://github.com/open-compass/VLMEvalKit)
4. [EvalScope](https://github.com/modelscope/evalscope)
5. [Ragas](https://github.com/explodinggradients/ragas)
6. [DeepEval](https://github.com/confident-ai/deepeval)
7. [Promptfoo](https://github.com/promptfoo/promptfoo)
8. [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai)
9. [MLflow](https://github.com/mlflow/mlflow)
10. [Weights & Biases](https://github.com/wandb/wandb)
11. [DVC](https://github.com/iterative/dvc)
12. [LakeFS](https://github.com/treeverse/lakeFS)
13. [Label Studio](https://github.com/HumanSignal/label-studio)
14. [Argilla](https://github.com/argilla-io/argilla)
15. [llama.cpp（llama-bench / llama-perplexity）](https://github.com/ggml-org/llama.cpp)
16. [vLLM Benchmarking](https://docs.vllm.ai/en/latest/benchmarking/)
17. [NVIDIA Jetson Linux Developer Guide（tegrastats）](https://docs.nvidia.com/jetson/archives/r36.4/DeveloperGuide/AT/JetsonLinuxDevelopmentTools/Tegrastats.html)
18. [Perfetto](https://perfetto.dev/)
19. [Sigstore](https://www.sigstore.dev/)
20. [OpenSSF Model Signing](https://github.com/ossf/model-signing)
21. [SLSA](https://slsa.dev/)
22. [SPDX](https://spdx.dev/)
23. [CycloneDX](https://cyclonedx.org/)
24. [The Update Framework (TUF)](https://theupdateframework.io/)
25. [Uptane](https://uptane.org/)
26. [Mender](https://mender.io/)
27. [RAUC](https://rauc.io/)
28. [SWUpdate](https://sbabic.github.io/swupdate/)
29. [Evidently AI](https://github.com/evidentlyai/evidently)
30. [Alibi Detect](https://github.com/SeldonIO/alibi-detect)
31. [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
32. [Model Cards for Model Reporting（Mitchell et al., 2019）](https://arxiv.org/abs/1810.03993)
33. [Datasheets for Datasets（Gebru et al., 2018）](https://arxiv.org/abs/1803.09010)
34. [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena（Zheng et al., 2023）](https://arxiv.org/abs/2306.05685)
35. [Benchmarking Benchmark Leakage in Large Language Models（2024）](https://arxiv.org/abs/2404.18824)
36. [LiveCodeBench](https://livecodebench.github.io/)
37. [MMLU-Pro](https://arxiv.org/abs/2406.01574)
38. [C-Eval](https://arxiv.org/abs/2305.08322)
39. [CMMLU](https://arxiv.org/abs/2306.09212)
40. [GSM8K](https://arxiv.org/abs/2110.14168)
41. [MATH](https://arxiv.org/abs/2103.03874)
42. [HumanEval](https://arxiv.org/abs/2107.03374)
43. [IFEval](https://arxiv.org/abs/2311.07911)
44. [AlignBench](https://arxiv.org/abs/2311.18743)
45. [MMMU](https://arxiv.org/abs/2311.16502)
46. [OCRBench](https://arxiv.org/abs/2305.07895)
47. [DocVQA](https://arxiv.org/abs/2007.00398)
48. [Video-MME](https://arxiv.org/abs/2405.21075)
49. [OpenAI Evals（评测框架/实践参考）](https://github.com/openai/evals)
50. [Google SRE Workbook（SLO/错误预算）](https://sre.google/workbook/table-of-contents/)
