"""Which device Cycles renders on (owner request, 2026-11-29): the CPU, unless RENDER_GPU is set (the Kaggle
render page, tools/kaggle_render.py, sets it); then every GPU Blender finds, OptiX first, then CUDA, HIP, oneAPI
or Metal, and with none found it says so once and stays on the CPU. Called wherever a script sets up its render,
after any factory reset (render_buildings.new_scene's resets the preferences too)."""
import os

_said = []


def samples(n):
    """Cycles samples: n, or 8 for a draft (RENDER_DRAFT=1, PLAN's "A draft first", T97)."""
    return 8 if os.environ.get("RENDER_DRAFT") else n


def use(sc):
    """Sets sc's Cycles device; returns "CPU" or the GPU backend used."""
    import bpy
    sc.cycles.device = "CPU"
    if not os.environ.get("RENDER_GPU"):
        return "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
        except TypeError:          # not built into this Blender
            continue
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            if hasattr(sc.cycles, "denoising_use_gpu"):
                sc.cycles.denoising_use_gpu = True
            _say("Cycles on %s: %s" % (kind, ", ".join(d.name for d in gpus)))
            return kind
    _say("RENDER_GPU is set but Blender found no GPU: rendering on the CPU")
    return "CPU"


def _say(msg):
    if msg not in _said:
        _said.append(msg)
        print(msg, flush=True)
