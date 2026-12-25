#!/usr/bin/env bash
# Check the earring board, then export everything: fab files to build/ (gitignored), review images to earring/review/.
# Stops at the first failed check.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -z "${IN_KICAD:-}" ]]; then exec tools/kicad.sh env IN_KICAD=1 bash tools/export.sh; fi

b=earring/earring; out=build/earring; rev=earring/review
mkdir -p $out/gerbers $rev
kicad-cli sch erc --severity-all --exit-code-violations -o $out/erc.rpt $b.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity --exit-code-violations -o $out/drc.rpt $b.kicad_pcb
python3 tools/check_earring.py 2>/dev/null | tee $out/requirements.txt

kicad-cli pcb export gerbers --use-drill-file-origin -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,Edge.Cuts -o $out/gerbers/ $b.kicad_pcb
kicad-cli pcb export drill --drill-origin plot --excellon-separate-th -o $out/gerbers/ $b.kicad_pcb
kicad-cli pcb export pos --use-drill-file-origin --units mm --format csv -o $out/positions.csv $b.kicad_pcb
kicad-cli sch export bom --fields 'Reference,Value,Footprint,MPN,LCSC,${QUANTITY}' --labels 'Ref,Value,Footprint,MPN,LCSC,Qty' --group-by Value -o $out/bom.csv $b.kicad_sch
kicad-cli pcb export dxf --use-drill-origin --output-units mm -l Edge.Cuts -o $out/ $b.kicad_pcb
kicad-cli pcb export step --force --subst-models --user-origin 100x100mm -o $out/earring.step $b.kicad_pcb

kicad-cli sch export pdf -o $rev/schematic.pdf $b.kicad_sch
kicad-cli pcb render --side top --background opaque -w 1400 --height 1100 -o $rev/component-side.png $b.kicad_pcb
kicad-cli pcb render --side bottom --background opaque -w 1400 --height 1100 -o $rev/contact-side.png $b.kicad_pcb

# The ordering panel, and the three files JLCPCB takes: gerbers.zip, bom.csv, cpl.csv.
p=build/panel
python3 tools/make_panel.py 2>/dev/null
kicad-cli pcb drc --severity-all --exit-code-violations -o $p/drc.rpt $p/panel.kicad_pcb
rm -rf $p/gerbers $p/gerbers.zip; mkdir -p $p/gerbers
kicad-cli pcb export gerbers --use-drill-file-origin -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,Edge.Cuts -o $p/gerbers/ $p/panel.kicad_pcb
kicad-cli pcb export drill --drill-origin plot --excellon-separate-th -o $p/gerbers/ $p/panel.kicad_pcb
python3 -c "import shutil; shutil.make_archive('$p/gerbers', 'zip', '$p/gerbers')"
kicad-cli pcb render --side top --background opaque -w 1400 --height 1400 -o $rev/panel.png $p/panel.kicad_pcb
