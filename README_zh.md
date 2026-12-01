# ComfyUI-OrbitX2V（中文安装与防劝退指南）

这是 **[OrbitX2V](https://github.com/OrientLuna/OrbitX2V)** 的官方 ComfyUI 原生节点仓库，支持直接在画布上用 **16 GB 消费级显卡 + 32 GB 主机内存** 跑通 **LingBot-Video-MoE-30B-A3B**，以及规划 **MAGI-2-114B** 显存槽位。

---

## 一、国内创作者“防劝退”三大设置（必看）

1. **内置国内镜像切换，不挂代理也能下模型**：
   - 在 `OrbitX2VLingBotLoader` 节点的 `hf_mirror` 下拉框直接选择 **`https://hf-mirror.com (China Mirror)`**（无需手动配终端环境变量）。
2. **支持离线本地路径（零联网直开）**：
   - 提前通过魔搭、HF 镜像站或下载工具把 `WaveCut/LingBot-Video-MoE-30B-A3B-SDNQ-uint4-static` 下载到硬盘任意目录（例如 `D:\models\LingBot-30B` 或 `/data/models/LingBot-30B`），直接把文件夹路径粘进 `model_root`，节点会自动跳过联网检查直接加载！
3. **Windows 整合包（秋葉 / 绘世）专用安装命令**：
   - **切勿直接用系统 Python 装包**！打开 ComfyUI 整合包根目录，在终端执行：
     ```powershell
     .\python_embeded\python.exe -m pip install -r .\ComfyUI\custom_nodes\ComfyUI-OrbitX2V\requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
     .\python_embeded\python.exe -m pip install git+https://github.com/Disty0/sdnq.git
     ```

---

## 二、硬件要求（真实可出片门槛）

| 你的显卡与内存 | 推荐跑哪款模型 | 说明 |
| :--- | :--- | :--- |
| **12G–16G 显存 + 32G 内存**<br>*(RTX 4060 Ti 16G / 5060 Ti 16G)* | **LingBot-Video-MoE 30B**<br>(`832×480` 25–73 帧 / 三镜头) | 实测 `30 GiB / 0 swap` 宿主峰值仅 `20.24 GiB`，不爆内存 |
| **单张 24G 显存 + 32G 内存**<br>*(RTX 3090 / 4090 24G)* | **LingBot-Video-MoE 30B 畅玩加速档** | 更多热门 MoE 专家常驻显存，生片速度更快（不建议 24G 强跑 MAGI-2 低清 `272p`） |
| **单卡 / 双卡 48G 显存** | **MAGI-2 114B `540p` 音画一体** | `540p` + 44.1kHz 立体声的实用画质门槛；冷尾裁剪后只需 `13G` 锁页内存 |

---

## 三、标准安装步骤

### 方式 A：Linux / 虚拟环境用户
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/OrientLuna/ComfyUI-OrbitX2V.git
cd ComfyUI-OrbitX2V
pip install -r requirements.txt
pip install git+https://github.com/Disty0/sdnq.git
```

### 方式 B：拖入预设工作流出片
重启 ComfyUI 后，直接把仓库里的 [`example_workflows/lingbot_30b_16g_t2v.json`](example_workflows/lingbot_30b_16g_t2v.json) 拖进画布，连线：
`OrbitX2VLingBotLoader` ──▶ `OrbitX2VLingBotSampler` ──▶ `VHS_VideoCombine`（即使没装 `VHS`，Sampler 打开 `save_mp4=True` 也会自动保存 MP4 到 `output/`）。

---

## 四、常见报错自查（FAQ）

| 报错提示 / 现象 | 原因 | 1 步解决办法 |
| :--- | :--- | :--- |
| 下载模型卡死或 `ConnectTimeout` | 无法直连 huggingface.co | 节点里把 `hf_mirror` 改成 `https://hf-mirror.com (China Mirror)`，或填本地模型文件夹路径 |
| `Missing 'orbit-x2v'` | 未安装核心加速库 | 确认是在 **ComfyUI 同一个 Python** 下运行 `pip install orbit-x2v` |
| 缺 `lingbot_video` 或 `sdnq` | 未安装 SDNQ 量化支持 | 运行 `pip install git+https://github.com/Disty0/sdnq.git` |
| 32G 电脑切分辨率后显存报错 | 上一个工作流未释放模型 | 在 `Sampler` 勾选 `release_after = True` 或点一次 ComfyUI 的 **Free** 释放显存 |
