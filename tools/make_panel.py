"""Make the ordering panel: four earring boards in a 70 x 70 mm frame, for JLCPCB.

Each board hangs by one 5 mm mouse-bite tab (JLCPCB's minimum) on its straight bottom edge; the dome and
sides are routed clean (ER-13). Writes build/panel/panel.kicad_pcb, and JLCPCB's bom.csv and cpl.csv. The
panel is generated: change earring/earring.kicad_pcb and run this again. Runs in KiCad's Python:

    tools/kicad.sh python3 tools/make_panel.py
"""

import csv
import re
import subprocess
from pathlib import Path

import pcbnew as P

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "earring/earring"
OUT = ROOT / "build/panel"
SIZE = 70.0  # JLCPCB's minimum for Standard assembly
SLOT = 2.0  # routed gap round each board
TAB_W = 5.0
BITE_D, BITE_PITCH, BITES = 0.5, 0.75, 6
CELLS = [(26.0, 26.0), (44.0, 26.0), (26.0, 44.0), (44.0, 44.0)]  # each board's middle, from the top left corner
FIDUCIALS = [(10.0, 3.85), (60.0, 3.85), (10.0, SIZE - 3.85)]
TOOLING = [(3.5, 3.5), (SIZE - 3.5, 3.5), (3.5, SIZE - 3.5), (SIZE - 8.0, SIZE - 3.5)]  # one off its corner, so it only goes in one way
LX, LY = 50.0, 50.0  # the panel's top left corner on KiCad's sheet

mm = P.FromMM


def at(x, y):
    return P.VECTOR2I(mm(LX + x), mm(LY + y))


def edge(board, a, b):
    s = P.PCB_SHAPE(board, P.SHAPE_T_SEGMENT)
    s.SetStart(a)
    s.SetEnd(b)
    s.SetLayer(P.Edge_Cuts)
    s.SetWidth(mm(0.05))
    board.Add(s)


def rect(x0, y0, x1, y1):
    ps = P.SHAPE_POLY_SET()
    ps.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ps.Append(x, y)
    return ps


def npth(board, pos, d, name):
    f = P.FOOTPRINT(board)
    f.SetReference(name)
    f.Reference().SetVisible(False)
    f.SetAttributes(P.FP_EXCLUDE_FROM_BOM | P.FP_EXCLUDE_FROM_POS_FILES | P.FP_BOARD_ONLY)
    p = P.PAD(f)
    p.SetAttribute(P.PAD_ATTRIB_NPTH)
    p.SetShape(P.PAD_SHAPE_CIRCLE)
    p.SetSize(P.VECTOR2I(mm(d), mm(d)))
    p.SetDrillSize(P.VECTOR2I(mm(d), mm(d)))
    p.SetLayerSet(P.PAD.UnplatedHoleMask())
    f.Add(p)
    f.SetPosition(pos)
    board.Add(f)


def fiducial(board, pos, name):
    f = P.FOOTPRINT(board)
    f.SetReference(name)
    f.Reference().SetVisible(False)
    f.SetAttributes(P.FP_SMD | P.FP_EXCLUDE_FROM_BOM | P.FP_EXCLUDE_FROM_POS_FILES | P.FP_BOARD_ONLY)
    p = P.PAD(f)
    p.SetAttribute(P.PAD_ATTRIB_SMD)
    p.SetShape(P.PAD_SHAPE_CIRCLE)
    p.SetSize(P.VECTOR2I(mm(1), mm(1)))
    p.SetLocalSolderMaskMargin(mm(0.5))
    ls = P.LSET()
    ls.AddLayer(P.F_Cu)
    ls.AddLayer(P.F_Mask)
    p.SetLayerSet(ls)
    f.Add(p)
    f.SetPosition(pos)
    board.Add(f)


OUT.mkdir(parents=True, exist_ok=True)
pcb = OUT / "panel.kicad_pcb"
(OUT / "panel.kicad_pro").write_text(Path(f"{SRC}.kicad_pro").read_text())  # the same design rules
(OUT / "fp-lib-table").write_text(Path(f"{SRC.parent}/fp-lib-table").read_text().replace("${KIPRJMOD}", "${KIPRJMOD}/../../earring"))
Path(pcb).write_text(Path(f"{SRC}.kicad_pcb").read_text())
board = P.LoadBoard(str(pcb))

outline = P.SHAPE_POLY_SET()
assert board.GetBoardPolygonOutlines(outline), "the earring's outline isn't closed"
box = outline.BBox()
middle = box.Centre()
cuts = [d for d in board.GetDrawings() if d.GetLayer() == P.Edge_Cuts]
items = [*board.GetFootprints(), *board.GetTracks(), *board.Zones(),
         *(d for d in board.GetDrawings() if d.GetLayer() != P.Edge_Cuts)]
for d in cuts:
    board.Delete(d)

# the slot round one board, less its tab: the outline itself is untouched
slot = P.SHAPE_POLY_SET(outline)
slot.Inflate(mm(SLOT), P.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.005))
slot.BooleanSubtract(outline)
slot.BooleanSubtract(rect(middle.x - mm(TAB_W / 2), box.GetBottom() - mm(0.5), middle.x + mm(TAB_W / 2), box.GetBottom() + mm(SLOT + 1)))

placed = []
for k, cell in enumerate(CELLS, 1):
    move = at(*cell) - middle
    for it in items:
        new = it.Duplicate()
        if isinstance(new, P.FOOTPRINT):
            m = re.fullmatch(r"([A-Z]+)(\d+)", it.GetReference())
            new.SetReference(f"{m[1]}{k}{int(m[2]):02d}")  # U1 on the third board is U301
            placed.append((it.GetReference(), new))
        board.Add(new)
        new.Move(move)
        conns = new.Pads() if isinstance(new, P.FOOTPRINT) else [new] if hasattr(new, "SetNet") else []
        for c in conns:  # each board's nets are its own
            if c.GetNetname():
                name = f"B{k}_{c.GetNetname().lstrip('/')}"
                net = board.FindNet(name)
                if net is None:
                    net = P.NETINFO_ITEM(board, name)
                    board.Add(net)
                c.SetNet(net)
    for i in range(slot.OutlineCount()):
        c = slot.Outline(i)
        pts = [P.VECTOR2I(c.CPoint(j).x, c.CPoint(j).y) + move for j in range(c.PointCount())]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            edge(board, a, b)
    for i in range(BITES):
        dx = (i - (BITES - 1) / 2) * BITE_PITCH
        npth(board, P.VECTOR2I(middle.x + mm(dx), box.GetBottom() + mm(BITE_D / 2)) + move, BITE_D, f"MB{k}{i + 1:02d}")
for it in items:
    board.Delete(it)

corners = [at(0, 0), at(SIZE, 0), at(SIZE, SIZE), at(0, SIZE)]
for a, b in zip(corners, corners[1:] + corners[:1]):
    edge(board, a, b)
for i, p in enumerate(FIDUCIALS, 1):
    fiducial(board, at(*p), f"FID{i}")
for i, p in enumerate(TOOLING, 1):
    npth(board, at(*p), 2.0, f"H{i}")
t = P.PCB_TEXT(board)
t.SetText("PEARL EARRING A  C-r4a")
t.SetLayer(P.F_SilkS)
t.SetTextSize(P.VECTOR2I(mm(1.5), mm(1.5)))
t.SetTextThickness(mm(0.2))
t.SetPosition(at(SIZE / 2, 3.85))
board.Add(t)
board.GetDesignSettings().SetAuxOrigin(at(0, SIZE))
# The pours are the earring board's own, copied. Don't refill them here: KiCad sometimes leaves stray islands.
for z in board.Zones():
    assert z.GetFilledPolysList(P.B_Cu).OutlineCount() == 1, "the ground pour didn't copy whole"
P.SaveBoard(str(pcb), board)

# JLCPCB's BOM and placement files, in its own column names. Part numbers come from the schematic.
raw = OUT / "bom-raw.csv"
subprocess.run(["kicad-cli", "sch", "export", "bom", "--fields", "Reference,Value,Footprint,LCSC", "--labels",
                "Ref,Value,Footprint,LCSC", "--group-by", "", "-o", raw, f"{SRC}.kicad_sch"], check=True, stdout=subprocess.DEVNULL)
parts = {r["Ref"]: r for r in csv.DictReader(raw.open())}
raw.unlink()
groups = {}
for ref, fp in placed:
    if ref in parts:
        r = parts[ref]
        groups.setdefault((r["Value"], r["Footprint"].split(":")[-1], r["LCSC"]), []).append(fp.GetReference())
assert all(g[2] for g in groups), "a part has no LCSC number"
with (OUT / "bom.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #"])
    for (value, foot, lcsc), refs in groups.items():
        w.writerow([value, ",".join(sorted(refs)), foot, lcsc])
zero = at(0, SIZE)
with (OUT / "cpl.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for ref, fp in sorted(placed, key=lambda p: p[1].GetReference()):
        if ref in parts:
            q = fp.GetPosition()
            w.writerow([fp.GetReference(), f"{P.ToMM(q.x - zero.x):.4f}mm", f"{P.ToMM(zero.y - q.y):.4f}mm", "Top",
                        f"{fp.GetOrientationDegrees() % 360:g}"])
