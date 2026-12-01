"""Offline CPU tests for standalone ComfyUI-OrbitX2V node pack."""

from __future__ import annotations

import json
import os
import sys
import types
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

# Load package via directory package name cleanly regardless of cwd
import importlib

pkg = importlib.import_module("ComfyUI-OrbitX2V") if "ComfyUI-OrbitX2V" in sys.modules else None
if pkg is None:
    # Standard import when PYTHONPATH points to ComfyUI-OrbitX2V parent or symlinked as ComfyUI_OrbitX2V
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "comfyui_orbitx2v_standalone",
        ROOT / "__init__.py",
        submodule_search_locations=[str(ROOT)],
    )
    assert spec is not None and spec.loader is not None
    pkg = importlib.util.module_from_spec(spec)
    sys.modules["comfyui_orbitx2v_standalone"] = pkg
    spec.loader.exec_module(pkg)

NODE_CLASS_MAPPINGS = pkg.NODE_CLASS_MAPPINGS
NODE_DISPLAY_NAME_MAPPINGS = pkg.NODE_DISPLAY_NAME_MAPPINGS
OrbitLingBotHandle = pkg.OrbitLingBotHandle
OrbitX2VHardwareProbe = pkg.OrbitX2VHardwareProbe
OrbitX2VLingBotLoader = pkg.OrbitX2VLingBotLoader
OrbitX2VLingBotSampler = pkg.OrbitX2VLingBotSampler
OrbitX2VMagi2Planner = pkg.OrbitX2VMagi2Planner


def test_node_mappings_and_hf_mirror_schema() -> None:
    expected = {
        "OrbitX2VLingBotLoader",
        "OrbitX2VLingBotSampler",
        "OrbitX2VMagi2Planner",
        "OrbitX2VHardwareProbe",
    }
    assert set(NODE_CLASS_MAPPINGS.keys()) == expected
    assert set(NODE_DISPLAY_NAME_MAPPINGS.keys()) == expected

    loader_inputs = OrbitX2VLingBotLoader.INPUT_TYPES()["required"]
    assert "hf_mirror" in loader_inputs
    assert any("hf-mirror.com" in opt for opt in loader_inputs["hf_mirror"][0])

    for name, cls in NODE_CLASS_MAPPINGS.items():
        assert cls.CATEGORY == "OrbitX2V"
        assert "required" in cls.INPUT_TYPES()
        assert hasattr(cls, cls.FUNCTION), f"{name} missing function {cls.FUNCTION}"


def test_resolve_model_root_local_skips_network(tmp_path: Path, monkeypatch) -> None:
    nodes_mod = sys.modules[OrbitX2VLingBotLoader.__module__]
    monkeypatch.delenv("HF_ENDPOINT", raising=False)
    res = nodes_mod._apply_hf_mirror("https://hf-mirror.com (China Mirror)")
    assert res == "https://hf-mirror.com"
    assert os.environ.get("HF_ENDPOINT") == "https://hf-mirror.com"

    local_dir = tmp_path / "local_model"
    local_dir.mkdir()
    assert nodes_mod._resolve_model_root(str(local_dir), "auto (follow env)") == local_dir.resolve()


def test_magi2_planner_and_hardware_probe_cpu() -> None:
    planner = OrbitX2VMagi2Planner()
    plan_json, k_single, tier2_gb = planner.plan_capacity(
        paradigm="single",
        vram_budget_gb=44.0,
        vram_budget_gb_gpu1=44.0,
        split_layer=22,
        activation_reserve_gb=12.0,
    )
    data = json.loads(plan_json)
    assert data["paradigm"] == "single"
    assert k_single > 0 and tier2_gb >= 0.0

    (telemetry,) = OrbitX2VHardwareProbe().probe(gpu_index=0)
    tele = json.loads(telemetry)
    assert tele["host_total_gb"] > 0
    assert "hf_endpoint" in tele


def test_lingbot_sampler_mocked_cpu(monkeypatch) -> None:
    class _FakeStagePipe:
        device = torch.device("cpu")

        def encode_prompts(self, prompt: str, neg: str, keep_text_encoder_on_cpu: bool = True):
            return (
                torch.zeros((1, 4, 8)),
                torch.ones((1, 4), dtype=torch.long),
                torch.zeros((1, 4, 8)),
                torch.ones((1, 4), dtype=torch.long),
            )

        def decode_latents(self, latents: torch.Tensor, offload_vae_after: bool = True):
            return np.full((1, 5, 16, 16, 3), 128, dtype=np.uint8)

    class _FakeAdapter:
        engine = types.SimpleNamespace(stats={"h2d_ms": 0.0})
        step_cache = types.SimpleNamespace(stats={"skipped_steps": 1})

        def close(self) -> None:
            pass

    class _FakeRunner:
        def __init__(self, scheduler):
            self.scheduler = scheduler

        def run(self, **kwargs):
            return kwargs["latents"], {"moe_steps": kwargs["num_inference_steps"]}

    fake_lingbot_video = types.ModuleType("lingbot_video")
    fake_pipeline_mod = types.ModuleType("lingbot_video.pipeline_lingbot_video")
    fake_pipeline_mod.DEFAULT_NEGATIVE_PROMPT = "bad quality"
    fake_pipeline_mod._module_dtype = lambda m: torch.bfloat16
    fake_pipeline_mod._transformer_autocast = lambda d, dt: None
    fake_pipeline_mod._transformer_timestep = lambda t, dt: t
    monkeypatch.setitem(sys.modules, "lingbot_video", fake_lingbot_video)
    monkeypatch.setitem(sys.modules, "lingbot_video.pipeline_lingbot_video", fake_pipeline_mod)

    import orbit_x2v.scheduler as sched_mod

    monkeypatch.setattr(sched_mod, "MoEDenoiseRunner", _FakeRunner)

    handle = OrbitLingBotHandle(
        stage_pipe=_FakeStagePipe(),
        adapter=_FakeAdapter(),
        scheduler=object(),
        model_root="dummy",
    )
    images, mp4_path, metrics_json = OrbitX2VLingBotSampler().generate(
        orbit_pipe=handle,
        prompt="test prompt",
        negative_prompt="",
        width=64,
        height=64,
        num_frames=5,
        steps=4,
        guidance_scale=3.0,
        shift=3.0,
        seed=42,
        batch_cfg=False,
        save_mp4=False,
        output_filename_prefix="test",
        fps=24,
        release_after=False,
    )
    assert isinstance(images, torch.Tensor)
    assert images.dtype == torch.float32
    assert images.shape == (5, 16, 16, 3)
    assert mp4_path == ""
    assert json.loads(metrics_json)["step_counts"]["moe_steps"] == 4


def test_example_workflow_json_valid() -> None:
    wf_path = ROOT / "example_workflows" / "lingbot_30b_16g_t2v.json"
    data = json.loads(wf_path.read_text(encoding="utf-8"))
    types_in_wf = {n["type"] for n in data["nodes"]}
    assert {"OrbitX2VLingBotLoader", "OrbitX2VLingBotSampler", "OrbitX2VHardwareProbe"} <= types_in_wf
    loader_node = next(n for n in data["nodes"] if n["type"] == "OrbitX2VLingBotLoader")
    assert len(loader_node["widgets_values"]) == 11
