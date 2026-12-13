#!/usr/bin/env bash
# Headless export script for RAMSES-II Waveshare Radio Base v1.2 + 3D Case
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PCB="$ROOT_DIR/hardware/ramses-waveshare-base-v1.2.kicad_pcb"
OUT="$ROOT_DIR/production/v1.2"
GERB="$OUT/gerbers"

mkdir -p "$GERB"
rm -f "$GERB"/* "$OUT/ramses-waveshare-base-v1.2-gerbers.zip"

echo "1) Exporting 2-layer Gerbers & Excellon drill files..."
kicad-cli pcb export gerbers \
  --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" \
  --use-drill-file-origin \
  -o "$GERB/" "$PCB"

kicad-cli pcb export drill \
  --format excellon --excellon-units mm --generate-map --map-format gerberx2 \
  -o "$GERB/" "$PCB"

(cd "$GERB" && zip -q ../ramses-waveshare-base-v1.2-gerbers.zip *)
rm -rf "$GERB"

echo "2) Running KiCad 8 DRC..."
kicad-cli pcb drc --format json -o "$OUT/drc.json" "$PCB" || true

echo "3) Exporting 3D STEP model..."
kicad-cli pcb export step --subst-models -o "$OUT/ramses-waveshare-base-v1.2.step" "$PCB"

echo "4) Rendering OpenSCAD 3D-printable case STLs..."
openscad -D 'part="bottom"' -o "$ROOT_DIR/case/ramses_case_bottom.stl" "$ROOT_DIR/case/ramses_case.scad"
openscad -D 'part="top"'    -o "$ROOT_DIR/case/ramses_case_top.stl"    "$ROOT_DIR/case/ramses_case.scad"

echo "Done! Production files are in $OUT and STLs are in $ROOT_DIR/case/."
