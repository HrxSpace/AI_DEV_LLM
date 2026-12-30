# sources-ops — 数据治理、合规、评测与 MLOps 来源存档

> 对应报告：`01-调研资料/08-数据治理与合规.md`、`01-调研资料/09-评估与MLOps.md`
> 访问日期：**2026-12-29**（所有 URL 均在该日访问；法规/许可证以官方原文为准）
> 类型说明：**一级**=官方法规/标准/许可原文/官方文档/论文/工具仓库；**二级**=媒体、律所解读、聚合站（仅作背景与交叉核对）；**本地**=项目内文件。

---

## A. 中国法规与标准

| ID | 来源 | 类型 | 支撑内容 |
|---|---|---|---|
| C01 | [全国人大常委会关于修改《中华人民共和国网络安全法》的决定（2025-10-28）](https://www.cac.gov.cn/2025-10/29/c_1763461514768457.htm) | 一级 | 2026-01-01 施行；新增 AI 条款（第 20 条）；个人信息处理须遵守 PIPL；罚则提高；日志 6 个月（原法第 21 条） |
| C02 | [《生成式人工智能服务管理暂行办法》（2023-07-13 公布，2023-08-15 施行）](https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm) | 一级 | 适用范围（向境内公众提供）；第 7 条训练数据；第 8 条标注；第 11 条输入/记录保护；第 12 条标识；第 17 条安全评估/备案；第 19 条监管可要求说明训练数据 |
| C03 | [《人工智能生成合成内容标识办法》（2025-03-07 公布，2025-09-01 施行）](https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm) | 一级 | 显式/隐式标识；文本/音频/图片/视频/虚拟场景；传播平台核验；App 分发平台核验；用户申请无显式标识日志不少于 6 个月；不得恶意删除/篡改 |
| C04 | [《网络数据安全管理条例》（国令第 790 号，2025-01-01 施行）](https://www.gov.cn/zhengce/content/202409/content_6977766.htm) | 一级 | 分类分级；加密/备份/访问控制；事件报告；第 19 条生成式 AI 训练数据安全；第 28 条 1000 万人以上个人信息；第 30/33 条重要数据；第 40 条智能终端预装应用责任；第 12 条记录 3 年 |
| C05 | [GB 45438-2025《网络安全技术 人工智能生成合成内容标识方法》（2025-02-28 发布，2025-09-01 实施）](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=F32EA2A561F1886CD8D606513512D547) | 一级 | 强制性国家标准；标识方法 |
| C06 | [一图读懂强制性国家标准《网络安全技术 人工智能生成合成内容标识方法》](https://www.cac.gov.cn/2025-03/15/c_1743755846973028.htm) | 一级 | GB 45438-2025 官方解读 |
| C07 | [《互联网信息服务深度合成管理规定》（2023-01-10 施行）](https://www.cac.gov.cn/2022-12/11/c_1672221949354811.htm) | 一级 | 第 14 条人脸/人声编辑单独同意；第 15 条安全评估；第 16/17 条标识；第 19/20 条备案与安全评估 |
| C08 | [《促进和规范数据跨境流动规定》（2024-03-22 施行）](https://www.cac.gov.cn/2024-03/22/c_1712776611775634.htm) | 一级 | 第 5–8 条出境分档：<10 万人免；10–100 万人标准合同/认证；≥100 万人或 ≥1 万人敏感→安全评估；CIIO/重要数据→评估；自贸区负面清单；评估有效期 3 年 |
| C09 | [《个人信息保护合规审计管理办法》（2025-05-01 施行）](https://www.cac.gov.cn/2025-02/14/c_1741233507681519.htm) | 一级 | 合规审计义务与频次 |
| C10 | [《人脸识别技术应用安全管理办法》（2025-06-01 施行）](https://www.gov.cn/zhengce/zhengceku/202503/content_7016075.htm) | 一级 | 人脸识别必要性、单独同意、影响评估、备案 |
| C11 | [GB/T 45652-2025《网络安全技术 生成式人工智能预训练和优化训练数据安全规范》](https://openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=82710B59110419C285BDC48AB4D7D1F3) | 一级 | 推荐性国标；训练数据安全 |
| C12 | [寿光市人民政府：《网络安全技术 生成式人工智能服务安全基本要求》等国家标准实施](https://www.shouguang.gov.cn/zwgk/SCJDGLJ/202606/t20260624_735269.htm) | 二级 | 三项生成式 AI 安全国标（GB/T 45652/45654/45674）2025-11-01 实施；建议以全国标准信息平台原文复核 |
| C13 | [China Daily / ECNS：Draft law sets out AI growth provisions（2026-12-29）](http://ecns.cn/business/industries/2026-12-29/detail-ihfpneat0560038.shtml) | 二级（官方媒体） | 中国《人工智能法（草案）》2026-12-28 首次审议；6 章 81 条；分级分类治理；尚未生效 |
| C14 | [GB/T 45654-2025 国家数字标准馆条目](https://ndls.org.cn/standard/detail/19d53d40666b1c2635e6fb1c3998c1c2) | 二级 | GB/T 45654 条目信息（辅助核对） |
| C15 | [TC260-003《生成式人工智能服务安全基本要求》解读（BAAI Hub）](https://hub.baai.ac.cn/view/35614) | 二级 | TC260-003 发布日期/内容概要；建议以 TC260 官网原文复核 |

---

## B. 欧盟

| ID | 来源 | 类型 | 支撑内容 |
|---|---|---|---|
| E01 | [Regulation (EU) 2024/1689（AI Act）](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) | 一级 | AI Act 全文；风险分级；GPAI；第 50 条；罚则 |
| E02 | [Regulation (EU) 2026/1744（Digital Omnibus on AI，2026-07-24 OJ）](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng) | 一级 | 2026-07-27 生效；高风险延期至 2027-12-02（附件 III）/2028-08-02（附件 I）；定义/义务调整；第 50(2) 过渡期 |
| E03 | [European Commission：AI Act 实施时间线](https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act) | 一级 | 2025-08-02 GPAI；2026-08-02 第 50 条/执法；时间线 |
| E04 | [European Commission：GPAI Code of Practice 最终版（2025-07-10）](https://ec.europa.eu/commission/presscorner/api/files/document/print/en/ip_25_1787/IP_25_1787_EN.pdf) | 一级 | GPAI 行为准则最终版 |
| E05 | [Council of the EU：Digital rulebook 简化规则立场（2026-10-21）](https://consilium.europa.eu/en/press/press-releases/2026/10/21/digital-rulebook-council-agrees-position-to-simplify-data-protection-privacy-and-cyber-reporting-rules) | 一级 | GDPR/隐私/网络报告 Digital Omnibus 仍是提案；理事会授权 |
| E06 | [Regulation (EU) 2016/679（GDPR）](https://eur-lex.europa.eu/eli/reg/2016/679/oj) | 一级 | GDPR 全文；跨境；DPIA；罚则 |
| E07 | [Commission Guidelines on Article 50 transparency obligations](https://publications.europa.eu/resource/cellar/caabe0cd-de39-11f1-ba80-01aa75ed71a1.0006.01/DOC_1) | 一级 | 第 50 条实施指南（2026） |
| E08 | [Nemko：EU AI Act Article 50(2) Marking Deadline Hits Legacy AI Systems（2026-12-04）](https://digital.nemko.com/news/eu-ai-act-article-502-marking-deadline-hits-legacy-ai-systems) | 二级 | 2026-12-02 存量生成式系统标识过渡期结束；与 E02 第 38 条 recital 交叉核对 |
| E09 | [Pitch Law：AI Act from 2 December 2026（2026-12-02）](https://pitch.law/academy/news/2026-12-ai-act-2-december-2026-marking-and-new-prohibitions) | 二级 | 2026-12-02 新增 NCII/CSAM 禁令适用；辅助核对 |

---

## C. 美国

| ID | 来源 | 类型 | 支撑内容 |
|---|---|---|---|
| U01 | [Executive Order 14365：Ensuring a National Policy Framework for Artificial Intelligence（2025-12-11，Federal Register 2025-12-16）](https://federalregister.gov/documents/full_text/html/2025/12/16/2025-23092.html) | 一级 | 联邦优先政策；AI 诉讼工作组；州法冲突 |
| U02 | [White House Fact Sheet：EO 14365（2025-12-12）](https://whitehouse.gov/fact-sheets/2025/12/fact-sheet-president-donald-j-trump-ensures-a-national-policy-framework-for-artificial-intelligence) | 一级 | EO 背景与要点 |
| U03 | [Colorado General Assembly：SB26-189 Automated Decision-Making Technology](https://leg.colorado.gov/bills/sb26-189) | 一级 | 2026-05-14 签署；取代 SB 24-205；ADMT；2027-01-01 适用；开发者文档；消费者告知/人工复核；记录 3 年；AG 执法；无私人诉权 |
| U04 | [Colorado SB26-189 Session Law（Chapter 131）](https://leg.colorado.gov/laws/session-laws/SB26-189/131/download) | 一级 | 法条原文 |
| U05 | [Texas Attorney General：Consumer AI Rights / TRAIGA](https://texasattorneygeneral.gov/consumer-protection/file-consumer-complaint/consumer-ai-rights) | 一级 | TRAIGA 2026-01-01 生效；部署者义务与禁止用途 |
| U06 | [California AB 2013：Generative AI Training Data Transparency](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202320240AB2013) | 一级 | 2026-01-01 起训练数据披露；开发者 |
| U07 | [California AB 853（CAITA 修订）](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260AB853) | 一级 | 将 CAITA 生效日延至 2026-08-02 并扩展义务 |
| U08 | [Morgan Lewis：New California AI Disclosure Rules Become Operative（2026-08-03）](https://morganlewis.com/pubs/2026/08/new-california-ai-disclosure-rules-become-operative) | 二级 | CAITA 适用于月访问/用户 >100 万的生成式 AI 提供者；检测工具/来源披露 |
| U09 | [Colorado SB 24-205（被取代的原 AI Act）](https://leg.colorado.gov/bills/SB24-205) | 一级 | 历史对照 |

---

## D. 许可证与模型卡

| ID | 来源 | 类型 | 支撑内容 |
|---|---|---|---|
| L01 | [Llama 4 Community License（2025-04-05 生效）](https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama4/LICENSE) | 一级 | 7 亿 MAU；"Built with Llama"；模型名以 Llama 开头；输出训练；AUP；商标 |
| L02 | [Gemma Terms of Use（最后修改 2026-04-01）](https://gemma.ai/resources/terms/) | 一级 | 旧版 Gemma 使用限制；Model Derivatives 含蒸馏/合成训练；输出不主张权利；再分发条件 |
| L03 | [Gemma 4 license（Apache-2.0）](https://gemma.ai/resources/apache-2/) | 一级 | Gemma 4 适用 Apache-2.0 |
| L04 | [DeepSeek Terms of Use（2026-03-27 更新）](https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html) | 一级 | 第 4.2 条允许用输入/输出训练其他模型（含蒸馏）；第 3.1 条 AI 生成标识；第 4.3 条改进服务与退出；出口管制 |
| L05 | [LFM Open License v1.0（LFM3-1.7B LICENSE）](https://huggingface.co/LiquidAI/LFM3-1.7B/raw/main/LICENSE) | 一级 | 第 5 条商业使用门槛：实体年收入 <1000 万美元；非营利研究例外；专利授权；自动终止 |
| L06 | [Ultralytics LICENSE（AGPL-3.0）](https://github.com/ultralytics/ultralytics/blob/main/LICENSE) | 一级 | AGPL-3.0；网络交互源码义务；企业许可另谈 |
| L07 | [Qwen3Guard-Gen-8B 模型卡（Apache-2.0）](https://huggingface.co/Qwen/Qwen3Guard-Gen-8B) | 一级 | 0.6B/4B/8B；Gen/Stream；119 语言；三级风险；9 类安全类别；1.19M 标注数据 |
| L08 | [Hugging Face 元数据快照（本地）](./hf_metadata_2026-12-29.json) | 本地 | Qwen/DeepSeek/Gemma/LFM 等 25 个组织的模型 ID、创建时间、tags（含 license）；可结合 `06-来源存档/snapshots/*/README.md` 的 `license_name` 复核 |
| L09 | [DeepSeek 模型卡（示例：DeepSeek-V4.1-Flash-1214）](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) | 一级 | 开源权重许可（MIT）；模型信息 |
| L10 | [Qwen3Guard 技术报告（arXiv:2510.14276）](https://arxiv.org/abs/2510.14276) | 一级 | 安全模型方法与评测 |

---

## E. 评测、数据与 MLOps 工具/论文

| ID | 来源 | 类型 | 支撑内容 |
|---|---|---|---|
| T01 | [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) | 一级 | 通用 LLM 评测框架；HF/vLLM；few-shot |
| T02 | [open-compass/opencompass](https://github.com/open-compass/opencompass) | 一级 | 中英文综合评测 |
| T03 | [open-compass/VLMEvalKit](https://github.com/open-compass/VLMEvalKit) | 一级 | 多模态评测 |
| T04 | [modelscope/evalscope](https://github.com/modelscope/evalscope) | 一级 | 精度 + 性能压测 |
| T05 | [explodinggradients/ragas](https://github.com/explodinggradients/ragas) | 一级 | RAG 指标 |
| T06 | [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | 一级 | LLM 应用评测；pytest 风格 |
| T07 | [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | 一级 | prompt/模型对比、红队 |
| T08 | [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) | 一级 | Agent/安全评测框架 |
| T09 | [mlflow/mlflow](https://github.com/mlflow/mlflow) | 一级 | 实验追踪、模型注册 |
| T10 | [wandb/wandb](https://github.com/wandb/wandb) | 一级 | 实验追踪 SDK |
| T11 | [iterative/dvc](https://github.com/iterative/dvc) | 一级 | 数据/模型版本 |
| T12 | [treeverse/lakeFS](https://github.com/treeverse/lakeFS) | 一级 | 数据湖版本 |
| T13 | [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) | 一级 | 多模态标注 |
| T14 | [argilla-io/argilla](https://github.com/argilla-io/argilla) | 一级 | 人类反馈/标注 |
| T15 | [ggml-org/llama.cpp（llama-bench / llama-perplexity）](https://github.com/ggml-org/llama.cpp) | 一级 | 本地推理性能与困惑度 |
| T16 | [vLLM Benchmarking](https://docs.vllm.ai/en/latest/benchmarking/) | 一级 | vLLM serve/latency/throughput |
| T17 | [NVIDIA Jetson Linux Developer Guide：Tegrastats](https://docs.nvidia.com/jetson/archives/r36.4/DeveloperGuide/AT/JetsonLinuxDevelopmentTools/Tegrastats.html) | 一级 | Jetson 功耗/温度/频率 |
| T18 | [Perfetto](https://perfetto.dev/) | 一级 | 系统 trace |
| T19 | [Sigstore](https://www.sigstore.dev/) | 一级 | 制品签名 |
| T20 | [OpenSSF Model Signing](https://github.com/ossf/model-signing) | 一级 | 模型签名 |
| T21 | [SLSA](https://slsa.dev/) | 一级 | 构建完整性 |
| T22 | [SPDX](https://spdx.dev/) | 一级 | SBOM 标准 |
| T23 | [CycloneDX](https://cyclonedx.org/) | 一级 | SBOM 标准 |
| T24 | [The Update Framework (TUF)](https://theupdateframework.io/) | 一级 | 更新元数据安全 |
| T25 | [Uptane](https://uptane.org/) | 一级 | 汽车 OTA 安全 |
| T26 | [Mender](https://mender.io/) | 一级 | OTA 管理 |
| T27 | [RAUC](https://rauc.io/) | 一级 | 嵌入式 A/B 更新 |
| T28 | [SWUpdate](https://sbabic.github.io/swupdate/) | 一级 | 嵌入式更新 |
| T29 | [evidentlyai/evidently](https://github.com/evidentlyai/evidently) | 一级 | 数据/模型漂移 |
| T30 | [SeldonIO/alibi-detect](https://github.com/SeldonIO/alibi-detect) | 一级 | 漂移/异常检测 |
| T31 | [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | 一级 | AI 风险管理 |
| T32 | [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) | 一级 | 提示注入、输出处理、过度代理等 |
| T33 | [ISO/IEC 42001](https://www.iso.org/standard/42001) | 一级 | AI 管理体系 |
| T34 | [Model Cards for Model Reporting（Mitchell et al., 2019）](https://arxiv.org/abs/1810.03993) | 一级 | 模型卡 |
| T35 | [Datasheets for Datasets（Gebru et al., 2018）](https://arxiv.org/abs/1803.09010) | 一级 | 数据卡 |
| T36 | [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena（Zheng et al., 2023）](https://arxiv.org/abs/2306.05685) | 一级 | judge 偏差（位置/冗长/自我偏好） |
| T37 | [Benchmarking Benchmark Leakage in Large Language Models（2024）](https://arxiv.org/abs/2404.18824) | 一级 | 基准污染 |
| T38 | [LiveCodeBench](https://livecodebench.github.io/) | 一级 | 滚动新题代码评测 |
| T39 | [MMLU-Pro](https://arxiv.org/abs/2406.01574) | 一级 | 多学科知识 |
| T40 | [C-Eval](https://arxiv.org/abs/2305.08322) | 一级 | 中文多学科 |
| T41 | [CMMLU](https://arxiv.org/abs/2306.09212) | 一级 | 中文多学科 |
| T42 | [GSM8K](https://arxiv.org/abs/2110.14168) | 一级 | 数学应用题 |
| T43 | [MATH](https://arxiv.org/abs/2103.03874) | 一级 | 竞赛数学 |
| T44 | [HumanEval](https://arxiv.org/abs/2107.03374) | 一级 | 代码生成 |
| T45 | [IFEval](https://arxiv.org/abs/2311.07911) | 一级 | 指令遵循 |
| T46 | [AlignBench](https://arxiv.org/abs/2311.18743) | 一级 | 中文对齐 |
| T47 | [MMMU](https://arxiv.org/abs/2311.16502) | 一级 | 多模态理解 |
| T48 | [OCRBench](https://arxiv.org/abs/2305.07895) | 一级 | OCR 综合 |
| T49 | [DocVQA](https://arxiv.org/abs/2007.00398) | 一级 | 文档问答 |
| T50 | [Video-MME](https://arxiv.org/abs/2405.21075) | 一级 | 视频理解 |
| T51 | [openai/evals](https://github.com/openai/evals) | 一级 | 评测实践参考 |
| T52 | [Google SRE Workbook](https://sre.google/workbook/table-of-contents/) | 一级 | SLO/错误预算 |
| T53 | [Extracting Training Data from Large Language Models（Carlini et al., 2021）](https://arxiv.org/abs/2012.07805) | 一级 | 数据记忆/提取 |
| T54 | [Extracting Training Data from Diffusion Models（Carlini et al., 2023）](https://arxiv.org/abs/2301.13188) | 一级 | 扩散模型记忆（补充） |

---

## F. 安全/伦理补充

| ID | 来源 | 类型 | 支撑内容 |
|---|---|---|---|
| S01 | [NIST AI RMF Generative AI Profile（NIST AI 600-1）](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | 一级 | 生成式 AI 风险管理 |
| S02 | [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/) | 一级 | 提示注入、RAG 弱点、过度代理 |
| S03 | [Qwen3Guard 模型卡](https://huggingface.co/Qwen/Qwen3Guard-Gen-8B) | 一级 | 安全分类模型 |
| S04 | [Llama Guard 4 模型卡](https://huggingface.co/meta-llama/Llama-Guard-4-12B) | 一级 | 安全分类模型（Meta） |
| S05 | [ShieldGemma 2 模型卡](https://huggingface.co/google/shieldgemma-2-4b-it) | 一级 | 安全分类模型（Google） |
| S06 | [NIST SP 800-188：De-Identifying Government Datasets](https://csrc.nist.gov/pubs/sp/800/188/final) | 一级 | 去标识化 |
| S07 | [ISO/IEC 20889：Privacy enhancing data de-identification terminology and classification](https://www.iso.org/standard/69373.html) | 一级 | 去标识化术语 |
| S08 | [C2PA 内容凭证规范](https://c2pa.org/specifications/specifications/2.1/index.html) | 一级 | 内容来源/合成标识 |

---

## G. 本地项目文件

| ID | 路径 | 说明 |
|---|---|---|
| F01 | `01-调研资料/08-数据治理与合规.md` | 本专题报告一 |
| F02 | `01-调研资料/09-评估与MLOps.md` | 本专题报告二 |
| F03 | `05-验证与记录/facts-ops.md` | 事实核验表与待核实清单 |
| F04 | `06-来源存档/hf_metadata_2026-12-29.json` | HF 元数据快照（25 个组织；用于许可证 tag 核对） |
| F05 | `00-导航与索引/调研规范与共享背景.md` | 项目调研规范与共享背景 |

---

## H. 未核实/待补充来源（不要在正文中当作已核实事实引用）

1. **Qwen 商业 API（阿里云百炼/DashScope）服务条款**：未能抓取到可引用的条款页面；"API 输出能否用于训练/蒸馏"待法务核对。
2. **OpenAI / Anthropic / Google Gemini 服务条款**：文中只作"通常限制竞争性训练"的概括，未逐条引用；需按最新版本核对。
3. **Qwen `license:other` 模型的具体条款**：Qwen3.8-Flash-Next、Qwen3.8-2.4T-A95B、Qwen-Image 等未逐一读取 LICENSE。
4. **Llama 4 Acceptable Use Policy 全文**：未逐条摘录。
5. **TC260《人工智能安全治理框架》2.0**：未取得可引用的官方原文/日期，正文未作为硬事实使用。
6. **韩国/日本/英国/新加坡/印度等法域**：未展开。
7. **中国《人工智能法（草案）》条文**：仅有一审的官方媒体报道；条文细节未取得，不能当作现行法。
8. **GB/T 45654-2025 / 45674-2025 原文**：仅通过标准条目/实施新闻核对，具体条款未逐条读取。
9. **欧盟 AI Act 第 50 条指南与协调标准**：指南已发布（E07），但具体适用细则仍需以最新官方文本为准。
10. **美国联邦优先（preemption）进展**：EO 14365 与诉讼动态可能变化；州法清单需持续更新。

---

> 维护建议：每次法规/许可证变化时，在 `facts-ops.md` 更新核验状态；本文件只追加来源，不删除历史链接；对无法访问的链接保留标题与访问日期，并标注"链接失效/待复核"。
