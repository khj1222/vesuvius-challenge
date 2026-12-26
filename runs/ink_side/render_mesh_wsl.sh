#!/usr/bin/env bash
# inside WSL: ink-sdk (main b33bdba) render of one mesh from a local CT band, no umbilicus, default --normal
set -u
export HOME=/root/dec_render_home VC3D_APPRUN=/opt/vc3d/squashfs-root/AppRun PYTHONPATH=/mnt/d/ink-sdk-main/src
mkdir -p $HOME
/root/inksdk-venv/bin/python -m ink_sdk.cli render -p ink_9um@reader-v3 --tifxyz "$1" --ct "$2" --out "$3" --threads 8 --json
