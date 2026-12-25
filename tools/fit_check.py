"""Put the assembled board's STEP inside C-r4a's titanium model and measure what's left.

Needs a pearl-mechanical checkout with C-r4a (commit in earring/mechanical/c-r4a.json) and build123d 0.13:

    python tools/fit_check.py ../pearl-mechanical build/earring/earring.step
"""

import sys
from pathlib import Path

mech, step = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(mech))

from build123d import Compound, Location, export_step, import_step  # noqa: E402
from concepts.c_stud_top.model import fit_r4, jellyfish, r4_params  # noqa: E402
from pearl.stud import Contacts, stud  # noqa: E402

params = r4_params()
fit = fit_r4("bedded", params)
top = stud(jellyfish(fit.jelly), fit.top, Contacts("front", fit.layout, fit.centre), params)
parts = {p.name: p.shape for p in top.parts}
print("model parts:", ", ".join(parts))
body = next(s for n, s in parts.items() if n in ("body", "top", "jellyfish"))
end = parts["threadless_end"]
em = params.stackup.epoxy_min

# STEP z = 0 is the underside of the board; it sits one contact-epoxy layer behind the front wall
seat = top.board_location * Location((0, 0, params.stackup.epoxy_contact))
board = import_step(step).moved(seat)
rivets = Compound(children=[s for n, s in parts.items() if n.startswith("rivet")])

ok = True
for what, a, b, need in (
    ("board and parts to titanium", board, body, em),
    ("parts to the threadless end's disc", board, end, em),
    ("rivets to titanium", rivets, body, params.stackup.rivet_to_metal),
):
    d = a.distance_to(b)
    good = d >= need - 0.005
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {what}: {d:.3f} mm (needs {need:g})")
hits = [s.intersect(r) for s in board.solids() for r in rivets.solids()]
v = sum(getattr(x, "volume", 0) or 0 for h in hits if h is not None for x in (h if isinstance(h, (list, tuple)) else [h]))
good = v < 1e-6
ok &= good
print(f"{'ok  ' if good else 'FAIL'} rivets pass through the board's holes: {v:.4f} mm3 of overlap")

if len(sys.argv) > 3:  # the titanium in board coordinates, for a picture of the board in it
    export_step(body.moved(seat.inverse()), sys.argv[3])
sys.exit(0 if ok else 1)
