#!/usr/bin/env bash
# Check the bridge and nest schematics, then export their PDFs and parts lists. Stops at the first failed check.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -z "${IN_KICAD:-}" ]]; then exec tools/kicad.sh env IN_KICAD=1 bash tools/export_bridge.sh; fi
for b in bridge nest; do
  mkdir -p build/$b $b/review
  kicad-cli sch erc --severity-all --exit-code-violations -o build/$b/erc.rpt $b/$b.kicad_sch
  kicad-cli sch export pdf -o $b/review/schematic.pdf $b/$b.kicad_sch
  kicad-cli sch export netlist -o build/$b/$b.net $b/$b.kicad_sch
  kicad-cli sch export bom --fields 'Reference,Value,Footprint,MPN,LCSC,${QUANTITY}' --labels 'Ref,Value,Footprint,MPN,LCSC,Qty' --group-by Value,Footprint -o build/$b/bom.csv $b/$b.kicad_sch
done
