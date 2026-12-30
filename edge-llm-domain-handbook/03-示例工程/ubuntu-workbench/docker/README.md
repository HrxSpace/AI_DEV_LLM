# Docker 说明（可选）

本启动工程**默认推荐原生 venv + systemd**（单用户、GPU 直通更简单）。Docker 是可选路径。

## 1. 只容器化 Advisor

```bash
cd ubuntu-workbench
docker compose -f docker/docker-compose.yml up -d --build
curl http://127.0.0.1:8765/health
```

- 只监听 `127.0.0.1:8765`，不对外网开放。
- 知识库 `advisor/kb/` 只读挂载；更新 YAML 后重启容器即可。
- 不包含 GPU/TrainBench；TrainBench 的训练任务仍在宿主机/容器中运行。

## 2. TrainBench + GPU 的两种做法

### A. 官方 Dockerfile + CUDA torch

TrainBench 官方 `Dockerfile` 默认安装 **CPU 版 torch**；本机 GPU 训练必须改构建参数/基础镜像。可参考：

```bash
git clone https://github.com/modelscope/trainbench.git
cd trainbench
# 先阅读 Dockerfile 的 TORCH_INDEX_URL / SWIFT_REPO / INSTALL_SWIFT 参数
docker build -t trainbench:cu124 \
  --build-arg TORCH_INDEX_URL=https://download.pytorch.org/whl/cu124 .
docker run --gpus all -p 127.0.0.1:3000:3000 \
  -e TRAINBENCH_HOME=/data/trainbench \
  -v "$HOME/.trainbench:/data/trainbench" \
  trainbench:cu124
```

> 以上命令是**设计示例**，未在本次 Windows 环境验证；实际参数以你拉取的 TrainBench Dockerfile 为准。若 CUDA 版本/ms-swift 版本不匹配，优先改用下面的 B。

### B. ms-swift CUDA 镜像 + 安装 Node/TrainBench（更稳）

1. 使用 ms-swift 官方 CUDA 镜像（见 [Docker Images](https://modelscope.github.io/ms-swift-space/en/docs/latest/get-started/docker/)），确认 `nvidia-smi`、`swift` 可用。
2. 在容器内安装 Node 22 与 `@modelscope/trainbench`。
3. 以 `TRAINBENCH_HOME` 挂载持久化目录；只绑定 `127.0.0.1`，远程访问走 SSH 隧道。

### C. 只容器化前端/控制面，训练在宿主机

如果 GPU 直通麻烦，可让 TrainBench 容器只做 UI，通过 `remote` 模式连接宿主机的 `twinkle-server`；此时容器不需要 GPU，宿主机需要 `train-cuda` 与 `twinkle-server`。这是单用户场景下最稳的折中，但需要额外配置训练服务地址与 Redis（见 ms-swift Server/Client 文档）。

## 3. 安全提醒

- TrainBench 官方文档明确：有任务执行权限的工作台不应直接暴露给不可信网络。
- 单用户建议只监听 `127.0.0.1`；远程使用 SSH 隧道：
  `ssh -L 3000:127.0.0.1:3000 -L 8765:127.0.0.1:8765 user@ubuntu-host`
- 不要把 Hugging Face token、API key、数据路径写进镜像层；用环境变量/挂载 secret。
