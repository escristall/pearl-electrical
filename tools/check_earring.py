"""Check the earring board against pearl-mechanical's requirements (ER-xx).

DRC covers the fab's rules. This covers what DRC doesn't know: the outline,
rivet positions, keep-outs, heights, and the ground pour's distance to the
edge (which KiCad's DRC does not test). Runs in KiCad's Python:

    tools/kicad.sh python3 tools/check_earring.py
"""

import json
import math
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "earring/mechanical/c-r4a.json").read_text())
LIM = SPEC["limits"]
#: Tallest each part can be above the board, mm. SE050: SOT1969-1's maximum. 0201 parts: 0.30 nominal + 0.03.
HEIGHTS = {"U1": 0.33, "C1": 0.33, "C2": 0.33, "D1": 0.33, "D2": 0.33}
#: Nominal bodies, mm.
BODIES = {"U1": (3.0, 3.0), "C1": (0.6, 0.3), "C2": (0.6, 0.3), "D1": (0.6, 0.3), "D2": (0.6, 0.3)}
EPS = 1e-3

board = pcbnew.LoadBoard(str(ROOT / "earring/earring.kicad_pcb"))
origin = board.GetDesignSettings().GetAuxOrigin()
failed = 0


def xy(v):
    return pcbnew.ToMM(v.x - origin.x), -pcbnew.ToMM(v.y - origin.y)


def check(req, what, ok, detail):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {req:6} {what}: {detail}")


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ll = dx * dx + dy * dy
    t = 0.0 if ll == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ll))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def ring_dist(p, ring):
    return min(seg_dist(p, a, b) for a, b in zip(ring, ring[1:] + ring[:1]))


def inside(p, ring):
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def margin(points, ring):
    """Smallest distance inside the ring; negative if any point is outside."""
    return min(ring_dist(p, ring) * (1 if inside(p, ring) else -1) for p in points)


def poly_points(ps):
    return [xy(ps.Outline(i).CPoint(k)) for i in range(ps.OutlineCount()) for k in range(ps.Outline(i).PointCount())]


def body_corners(fp):
    w, h = BODIES[fp.GetReference()]
    cx, cy = xy(fp.GetPosition())
    a = math.radians(fp.GetOrientationDegrees())
    return [
        (cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a))
        for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))
    ]


fps = {f.GetReference(): f for f in board.GetFootprints()}
rivets = {r: fps[r] for r in SPEC["rivets"] if r in fps}
parts = {r: f for r, f in fps.items() if r not in SPEC["rivets"]}

# outline
want = [tuple(p) for p in SPEC["outline"]]
edge = [xy(p) for d in board.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts for p in (d.GetStart(), d.GetEnd())]
off = max(max(ring_dist(p, want) for p in edge), max(min(math.dist(p, q) for q in edge) for p in want))
check("ER-07", "outline matches C-r4a's", off < 0.005, f"largest difference {off:.4f} mm")

# rivets
pads = {r: list(f.Pads())[0] for r, f in rivets.items()}
check("ER-01", "four contacts", len(rivets) == 4 and len(fps) == 4 + len(BODIES), f"{len(rivets)} rivets, {len(parts)} parts")
err = max(math.dist(xy(pads[r].GetPosition()), SPEC["rivets"][r]) for r in rivets)
check("ER-05", "rivet positions", err < EPS, f"largest error {err:.4f} mm")
nets = {r: pads[r].GetNetname() for r in rivets}
check("ER-02", "rivet signals", nets == SPEC["nets"], ", ".join(f"{r} {n.lstrip('/')}" for r, n in sorted(nets.items())))
drill = {pcbnew.ToMM(p.GetDrillSize().x) for p in pads.values()}
lo, hi = LIM["rivet_hole_d"]
check("ER-03", "finished hole", all(lo - EPS <= d <= hi + EPS for d in drill), f"{sorted(drill)} mm")
pad_d = min(pcbnew.ToMM(p.GetSize(l).x) for p in pads.values() for l in (pcbnew.F_Cu, pcbnew.B_Cu))
check("ER-04", "rivet pads", pad_d >= LIM["rivet_pad_d_min"] - EPS, f"{pad_d:.2f} mm")

# keep-outs, edges, heights
gap = {}
for ref, f in parts.items():
    c = body_corners(f)
    for r, p in pads.items():
        q = xy(p.GetPosition())
        gap[ref, r] = (0.0 if inside(q, c) else ring_dist(q, c)) - pad_d / 2
k = min(gap, key=gap.get)
check("ER-06", "parts to rivet pads", gap[k] >= LIM["keepout"] - EPS, f"{gap[k]:.3f} mm ({k[0]} to {k[1]})")
m = min((margin(body_corners(f), want), r) for r, f in parts.items())
check("ER-07", "parts to edge", m[0] >= LIM["part_edge_min"] - EPS, f"{m[0]:.3f} mm ({m[1]})")
m = min(ring_dist(xy(p.GetPosition()), want) for p in pads.values()) - pad_d / 2
check("ER-07", "rivet pads to edge", m >= LIM["pad_edge_min"] - EPS, f"{m:.3f} mm")
worst = []
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    ps = pcbnew.SHAPE_POLY_SET()
    board.ConvertBrdLayerToPolygonalContours(layer, ps)
    worst.append((margin(poly_points(ps), want), board.GetLayerName(layer)))
m = min(worst)
check("ER-07", "all copper to edge, pours included", m[0] >= LIM["copper_edge_min"] - 0.006, f"{m[0]:.3f} mm ({m[1]})")
t = pcbnew.ToMM(board.GetDesignSettings().GetBoardThickness())
check("ER-08", "board thickness", LIM["thickness"][0] <= t <= LIM["thickness"][1], f"{t:.2f} mm")
check("ER-09", "no parts on the contact side", not any(f.IsFlipped() for f in fps.values()), "all on F.Cu")
h = max(HEIGHTS[r] for r in parts)
check("ER-10", "part height", h <= LIM["component_height_max"], f"{h:.2f} mm")

sys.exit(1 if failed else 0)
