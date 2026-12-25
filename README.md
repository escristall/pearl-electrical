# pearl-electrical

Circuit boards for **Pearl**, an earring that is a FIDO2 passkey. The mechanical design, and the requirements these boards must meet, are in [pearl-mechanical](https://github.com/escristall/pearl-mechanical).

| Board | What it is | Status |
|---|---|---|
| [`earring/`](earring/README.md) | The board inside the earring: an NXP SE050 secure element, four gold-rivet contacts | **Draft A**, fits C-r4a. Not ready to order: see its open items |
| [`bridge/`](bridge/README.md) | The USB-C board that talks to the earring: STM32U5, switched earring supply | **Schematic draft A**, no layout yet |
| [`nest/`](bridge/README.md#nest) | The plug-in board with the four pogo pins, under the printed clip | **Schematic draft A**, no layout yet |

![The earring board in C-r4a's titanium, seen from the back](earring/review/in-c-r4a.png)

## Working with the boards

The KiCad 9 files are the source. The scripts run KiCad's command line in its official container, so they need only Docker (or set `KICAD_LOCAL=1` to use an installed KiCad 9).

```
tools/export.sh                          # all checks, then fab files to build/ and pictures to earring/review/
tools/export_bridge.sh                   # the bridge and nest schematics: checks, PDFs, parts lists
tools/kicad.sh kicad-cli version         # any one KiCad command
python tools/fit_check.py ../pearl-mechanical build/earring/earring.step   # the board in the titanium model
```

| Check | Covers |
|---|---|
| ERC, DRC (board and panel) | KiCad's electrical and design rules, set to JLCPCB's two-layer limits, and that board and schematic agree |
| `tools/check_earring.py` | The mechanical requirements: outline, rivet positions, keep-outs, heights, and the ground pour's distance to the edge, which KiCad's DRC doesn't test |
| `tools/fit_check.py` | Clearances in C-r4a's 3D model. Needs build123d 0.13 and a pearl-mechanical checkout with C-r4a |

Decisions are in [`docs/decisions.md`](docs/decisions.md).
