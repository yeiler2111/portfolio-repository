#!/usr/bin/env python3
"""
Genera las piezas 3D del portafolio: texto -> concepto (SDXL) -> malla densa y
textura PBR (Hunyuan3D-2.1). Después, `render.py` saca el render de estudio.

Corre en la instancia con GPU que prepara `bootstrap.sh`. No usa GitHub ni
credenciales: lee `pieces.json` y deja todo en OUT_DIR.

    python worker.py --dry-run            # valida pieces.json, sin GPU
    python worker.py --only hero-stack    # una sola pieza (piloto)
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(os.environ.get("OUT_DIR", HERE / "out"))
HY3D = Path(os.environ.get("HY3D_DIR", "/opt/work/hy3d"))

T2I_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"
# El prompt de la pieza va primero: CLIP corta a 77 tokens y se pierde el final.
STYLE = (
    "modern premium product design, photorealistic studio render, intricate detail, "
    "plain white background, centered, three-quarter view"
)
NEGATIVE = (
    "text, letters, logo, watermark, blurry, cartoon, toy, game asset, rusty, old, "
    "multiple objects, collection, scene, room, floor, pedestal, people, cropped, cut off"
)
CONCEPTS = 6


def log(msg: str) -> None:
    print(f"[worker {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load_pieces(only: str | None) -> list[dict]:
    pieces = json.loads((HERE / "pieces.json").read_text(encoding="utf-8"))
    for p in pieces:
        missing = {"id", "prompt", "faces"} - p.keys()
        if missing:
            raise SystemExit(f"{p.get('id', '?')}: faltan {sorted(missing)}")
    if only:
        pieces = [p for p in pieces if p["id"] == only]
        if not pieces:
            raise SystemExit(f"No existe la pieza {only}")
    return pieces


def free() -> None:
    import torch

    gc.collect()
    torch.cuda.empty_cache()


def cutout_score(rgba) -> float:
    """1 = una sola figura, entera, sin tocar los bordes. Hunyuan convierte en malla todo lo que ve."""
    import numpy as np
    from scipy import ndimage

    mask = np.asarray(rgba)[..., 3] > 127
    if mask.mean() < 0.05:
        return 0.0
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, range(1, n + 1))
    border = np.concatenate([mask[:8].ravel(), mask[-8:].ravel(), mask[:, :8].ravel(), mask[:, -8:].ravel()])
    return max(0.0, float(sizes.max() / sizes.sum()) - 4 * float(border.mean()))


def make_concepts(pieces: list[dict]) -> None:
    """Guarda todos los candidatos: si el elegido no convence, se repite usando otro como `reference`."""
    import torch
    from diffusers import StableDiffusionXLPipeline
    from rembg import new_session, remove

    pipe = StableDiffusionXLPipeline.from_pretrained(
        T2I_MODEL, torch_dtype=torch.float16, variant="fp16", use_safetensors=True
    ).to("cuda")
    session = new_session("u2net")
    for p in pieces:
        d = OUT / p["id"]
        d.mkdir(parents=True, exist_ok=True)
        if p.get("reference"):
            shutil.copy(HERE / p["reference"], d / "concept.png")
            continue
        best = -1.0
        for i in range(CONCEPTS):
            img = pipe(
                prompt=f"one single {p['prompt']}, {STYLE}",
                negative_prompt=NEGATIVE,
                num_inference_steps=45,
                guidance_scale=7.0,
                width=1024,
                height=1024,
                generator=torch.Generator("cuda").manual_seed(2026 + i),
            ).images[0]
            img.save(d / f"concept-{i}.png")
            score = cutout_score(remove(img, session=session))
            log(f"{p['id']} concepto {i}: {score:.2f}")
            if score > best:
                best = score
                img.save(d / "concept.png")
    del pipe
    free()


def make_shapes(pieces: list[dict]) -> None:
    import torch
    from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
    from hy3dshape.postprocessors import DegenerateFaceRemover, FaceReducer, FloaterRemover
    from hy3dshape.rembg import BackgroundRemover
    from PIL import Image

    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained("tencent/Hunyuan3D-2.1")
    rembg = BackgroundRemover()
    for p in pieces:
        d = OUT / p["id"]
        mesh = pipe(
            image=rembg(Image.open(d / "concept.png").convert("RGB")),
            num_inference_steps=50,
            octree_resolution=512,  # más resolución de malla que el valor por defecto
            generator=torch.manual_seed(2026),
        )[0]
        mesh = DegenerateFaceRemover()(FloaterRemover()(mesh))
        log(f"{p['id']} malla original: {len(mesh.faces)} caras")
        FaceReducer()(mesh, max_facenum=p["faces"]).export(str(d / "shape.glb"))
    del pipe
    free()


def pack_glb(obj: Path, out: Path) -> None:
    """Empaqueta OBJ + mapas en un GLB con metal y rugosidad.

    Convertir el OBJ directamente con trimesh pierde esos dos mapas, y la pieza
    queda con aspecto de plástico.
    """
    import numpy as np
    import trimesh
    from PIL import Image

    def tex(suffix: str):
        for ext in ("jpg", "png"):
            f = obj.with_name(f"{obj.stem}{suffix}.{ext}")
            if f.exists():
                return Image.open(f)
        return None

    albedo, metal, rough = tex(""), tex("_metallic"), tex("_roughness")
    if not (albedo and metal and rough):
        raise RuntimeError(f"faltan mapas PBR; hay: {sorted(f.name for f in obj.parent.iterdir())}")
    r = np.asarray(rough.convert("L"))
    m = np.asarray(metal.convert("L").resize(rough.size))
    mr = Image.fromarray(np.dstack([np.full_like(r, 255), r, m]))  # glTF: G = rugosidad, B = metal
    mesh = trimesh.load(str(obj), force="mesh")
    mesh.visual = trimesh.visual.TextureVisuals(
        uv=mesh.visual.uv,
        material=trimesh.visual.material.PBRMaterial(
            baseColorTexture=albedo.convert("RGB"),
            metallicRoughnessTexture=mr,
            metallicFactor=1.0,
            roughnessFactor=1.0,
        ),
    )
    mesh.export(str(out))


def paint(pieces: list[dict]) -> None:
    import types

    # Hunyuan importa bpy solo para pasar OBJ a GLB, y eso aquí lo hace pack_glb.
    sys.modules.setdefault("bpy", types.ModuleType("bpy"))
    from textureGenPipeline import Hunyuan3DPaintConfig, Hunyuan3DPaintPipeline

    conf = Hunyuan3DPaintConfig(max_num_view=9, resolution=768)
    conf.realesrgan_ckpt_path = str(HY3D / "hy3dpaint/ckpt/RealESRGAN_x4plus.pth")
    conf.multiview_cfg_path = str(HY3D / "hy3dpaint/cfgs/hunyuan-paint-pbr.yaml")
    conf.custom_pipeline = str(HY3D / "hy3dpaint/hunyuanpaintpbr")
    pipe = Hunyuan3DPaintPipeline(conf)
    for p in pieces:
        d = OUT / p["id"]
        obj = d / "textured.obj"
        pipe(
            mesh_path=str(d / "shape.glb"),
            image_path=str(d / "concept.png"),
            output_mesh_path=str(obj),
            use_remesh=False,  # su remallado volvería a simplificar la pieza
            save_glb=False,
        )
        pack_glb(obj, d / "model.glb")
        log(f"{p['id']} texturizada")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    pieces = load_pieces(args.only)
    for p in pieces:
        log(f"{p['id']}: {p['faces']} caras - {p['prompt']}")
    if args.dry_run:
        return
    sys.path[:0] = [str(HY3D / "hy3dpaint"), str(HY3D / "hy3dshape"), str(HY3D)]
    make_concepts(pieces)
    make_shapes(pieces)
    paint(pieces)


if __name__ == "__main__":
    main()
