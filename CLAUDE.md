# Working in pearl-electrical

Circuit boards for Pearl, an earring FIDO2 passkey. A hobby device for one person.

## Read first
- The board's own README (`earring/README.md`), especially its open items.
- `docs/decisions.md` before changing anything already decided.
- `docs/requirements/pcb-requirements.md` in pearl-mechanical. It issues the requirements (ER-xx, CB-xx, BR-xx); this repo doesn't change them.

## Conventions
- KiCad 9. The `.kicad_sch` and `.kicad_pcb` files are the source. Run KiCad through `tools/kicad.sh`.
- Board coordinates: millimetres, seen from the component side, +x right, +y up the bell, origin midway between the inner rivets. That's the drill origin, KiCad's (100, 100).
- The outline, rivet positions and limits come from pearl-mechanical, by way of `earring/mechanical/c-r4a.json`. Never move a rivet or the outline here without changing it there first: the titanium and the jig depend on them.
- Project symbols, footprints and 3D bodies go in `earring/lib/`.
- Generated files go in `build/`, which is gitignored. Only the pictures and schematic PDF in `earring/review/` are committed.
- Run `tools/export.sh` before every commit that touches a board. It must pass with no warnings. Look at the pictures too: a clean DRC isn't proof.
- Record decisions in `docs/decisions.md` (next free E-number).

## Accuracy
- Mark a fact you aren't sure of **(verify)**. Don't state guessed datasheet values as fact.
- Don't order boards while an open item marked *before ordering* stands.
