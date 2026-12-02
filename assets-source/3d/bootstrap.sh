#!/bin/bash
# Instala Blender en la instancia y renderiza las piezas. Lo ejecuta launch.ps1.
#   bash bootstrap.sh [argumentos de scene.py]
set -o pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
OUT="$SRC/out"
mkdir -p "$OUT" && rm -f "$OUT/DONE"
die() { echo "ERROR: $*"; echo "error: $*" >"$OUT/DONE"; exit 1; }

# Snap oficial de la Blender Foundation: download.blender.org rechaza descargas desde AWS.
# Librerías gráficas que Blender carga aunque no haya pantalla (apt puede estar ocupado al arrancar).
sudo apt-get -qq -o DPkg::Lock::Timeout=300 update
sudo apt-get -qq -o DPkg::Lock::Timeout=300 install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1   libxkbcommon0 libsm6 libegl1 >/dev/null || die "apt"
if [ ! -x /snap/bin/blender ]; then
  sudo snap wait system seed.loaded
  sudo snap install blender --channel=4.5lts/stable --classic || die "snap"
fi
/snap/bin/blender -b --python-exit-code 1 -P "$SRC/scene.py" -- "$OUT" "$@" || die "render"
echo ok >"$OUT/DONE"
