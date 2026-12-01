# ComfyUI-OrbitX2V

> **[中文防劝退安装说明 / Chinese Guide](README_zh.md)**

Native ComfyUI custom nodes for **[OrbitX2V](https://github.com/OrientLuna/OrbitX2V)** — run **LingBot-Video-MoE-30B-A3B** directly inside ComfyUI on **16 GB consumer GPUs + 32 GB System RAM**, or plan **MAGI-2-114B NVFP4** single/dual-48 GB GPU deployments right on your canvas.

## China Mainland Creators Quick Tips (国内防劝退要点)

1. **Zero-proxy HuggingFace download**: Switch `hf_mirror` right inside **`OrbitX2VLingBotLoader`** to **`https://hf-mirror.com (China Mirror)`** (or paste a pre-downloaded local folder path into `model_root` for 100% offline loading).
2. **Windows Portable ComfyUI (秋葉 / 绘世)**: Install dependencies with `.\python_embeded\python.exe -m pip install -r ComfyUI\custom_nodes\ComfyUI-OrbitX2V\requirements.txt`.

## Hardware Requirements (Honest Production Tiers)

| GPU + System RAM | Recommended Model & Resolution | Notes |
| :--- | :--- | :--- |
| **12–16 GB VRAM + 32 GB RAM** *(RTX 4060 Ti 16G / 5060 Ti 16G)* | **LingBot-Video-MoE 30B** (`832×480`, `25f`–`73f`, 3-shot storytelling) | `20.24 GiB` cgroup RAM peak, zero swap |
| **24 GB VRAM + 32 GB RAM** *(RTX 3090 / 4090 24G)* | **LingBot-Video-MoE 30B** *(higher Tier-1 GPU residency = faster generation)* | Recommended over forcing MAGI-2 low-res previews |
| **1× or 2× 48 GB VRAM + 32–64 GB RAM** | **MAGI-2-preview 114B NVFP4** (`540p` 10s audio+video) | Practical production floor for 114B audio-video |

## Installation

### Option 1: ComfyUI-Manager / Comfy CLI (Recommended)
```bash
comfy node install comfyui-orbitx2v
```
Or install via **ComfyUI-Manager** once listed on [Comfy Registry](https://registry.comfy.org).

### Option 2: Git Clone
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/OrientLuna/ComfyUI-OrbitX2V.git
cd ComfyUI-OrbitX2V
pip install -r requirements.txt
# Also install SDNQ runtime if not present:
pip install git+https://github.com/Disty0/sdnq.git
```
Drag in [`example_workflows/lingbot_30b_16g_t2v.json`](example_workflows/lingbot_30b_16g_t2v.json) and click **Queue Prompt**.

## Included Nodes (`OrbitX2V`)

| Node | Purpose |
| :--- | :--- |
| **`OrbitX2VLingBotLoader`** | Loads `StageIsolatedPipeline` + `LingBotMoEAdapter` with built-in `hf_mirror` selector & single-slot eviction cache |
| **`OrbitX2VLingBotSampler`** | Runs isolated Text Encode → MoE Denoise → VAE Decode; outputs `[T, H, W, 3]` `float32` `IMAGE` batch + optional MP4 + JSON telemetry |
| **`OrbitX2VMagi2Planner`** | Pure-CPU capacity planner for MAGI-2 114B (`single` / `dual_pp`) |
| **`OrbitX2VHardwareProbe`** | Inspects local GPU VRAM, host RAM, cgroup v2 cap, and active `HF_ENDPOINT` |

## License

Apache-2.0 — see [LICENSE](LICENSE).
