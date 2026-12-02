#!/bin/bash
# Prepara Hunyuan3D-2.1 y Blender en la instancia, genera las piezas y las renderiza.
# Lo sube y ejecuta launch.ps1, que también fija el apagado a los 120 min.
#   bash bootstrap.sh [id-de-pieza]
set -o pipefail
W=/opt/work
SRC="$(cd "$(dirname "$0")" && pwd)"
BLENDER=blender-4.5.0-linux-x64
export OUT_DIR="$SRC/out" HY3D_DIR="$W/hy3d" HF_HOME="$W/hf" HF_HUB_ENABLE_HF_TRANSFER=1
mkdir -p "$OUT_DIR"
step() { echo "[bootstrap] $(date -u +%H:%M:%S) $*"; }
# DONE es la señal para fetch.ps1, también cuando algo falla.
die() { step "ERROR: $*"; echo "error: $*" >"$OUT_DIR/DONE"; exit 1; }

sudo mkdir -p "$W" && sudo chown "$USER" "$W" && cd "$W" || die "$W"
nvidia-smi --query-gpu=name,memory.total --format=csv || die "sin GPU"
[ -f /opt/pytorch/bin/activate ] && source /opt/pytorch/bin/activate
python -c "import torch; assert torch.cuda.is_available()" || die "torch sin CUDA"

step "Blender"
sudo apt-get -qq update && sudo apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 \
  libxkbcommon0 libsm6 libegl1 >/dev/null || die "apt"
[ -d "$BLENDER" ] || curl -fsSL "https://download.blender.org/release/Blender4.5/$BLENDER.tar.xz" | tar xJ || die "blender"
"$W/$BLENDER/blender" -b --version | head -1 || die "blender no arranca"

step "Hunyuan3D-2.1"
[ -d hy3d ] || git clone -q --depth 1 https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1.git hy3d || die "clone"
cd hy3d || die "hy3d"

# Uno a uno y tolerante: si la versión fijada no existe para este Python, se prueba sin fijar.
step "requisitos"
while read -r req; do
  req="$(echo "${req%%#*}" | xargs)"
  case "$req" in ""|--*|gradio*|fastapi*|uvicorn*|pythreejs*|deepspeed*|tb_nightly*|bpy*) continue ;; esac
  pip install -q "$req" >/tmp/pip.log 2>&1 || pip install -q "${req%%[=<>]*}" >/tmp/pip.log 2>&1 \
    || step "  falló $req: $(tail -n 1 /tmp/pip.log)"
done < requirements.txt
# setuptools<70: pytorch-lightning 1.9 necesita pkg_resources
pip install -q hf_transfer sentencepiece protobuf scipy rembg onnxruntime "setuptools<70" || die "pip"

# basicsr importa un módulo que torchvision ya quitó
DEG=$(python -c "import importlib.util as u; print(u.find_spec('basicsr').submodule_search_locations[0] + '/data/degradations.py')")
[ -f "$DEG" ] && sed -i 's/transforms.functional_tensor/transforms.functional/' "$DEG"

step "extensiones"
(cd hy3dpaint/custom_rasterizer && pip install -q --no-build-isolation -e .) || die "custom_rasterizer"
(cd hy3dpaint/DifferentiableRenderer && c++ -O3 -shared -std=c++11 -fPIC $(python -m pybind11 --includes) \
  mesh_inpaint_processor.cpp \
  -o "mesh_inpaint_processor$(python -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")") \
  || die "mesh_painter"
mkdir -p hy3dpaint/ckpt
wget -qnc -P hy3dpaint/ckpt \
  https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth || die "RealESRGAN"

step "pesos"
python - <<'PY' || die "pesos"
from huggingface_hub import snapshot_download
snapshot_download("stabilityai/stable-diffusion-xl-base-1.0", allow_patterns=["*.json", "*.txt", "*.fp16.safetensors"])
snapshot_download("facebook/dinov2-giant", allow_patterns=["*.json", "*.safetensors"])
snapshot_download("tencent/Hunyuan3D-2.1")
PY

step "generación"
python "$SRC/worker.py" ${1:+--only "$1"} || die "worker"
step "render"
"$W/$BLENDER/blender" -b --python-exit-code 1 -P "$SRC/render.py" -- "$OUT_DIR" || die "render"
echo ok >"$OUT_DIR/DONE"
step "listo"
