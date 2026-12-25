# Earring board, draft A

An NXP SE050 secure element with its capacitors and ESD diodes, on a 6.8 × 5.2 mm bell-shaped board that fits **C-r4a**. Four Ø0.6 mm gold wires go through it as its only contacts.

| Component side | Contact side |
|---|---|
| ![Component side](review/component-side.png) | ![Contact side](review/contact-side.png) |

Schematic: [`review/schematic.pdf`](review/schematic.pdf). In the titanium: [from the back](review/in-c-r4a.png), [at an angle](review/in-c-r4a-angled.png).

## Before ordering

1. **Tell the assembler the chip's pads are short.** Pad width, centre pad and stencil follow NXP's SOT1969-1 drawing, but NXP suggests pads that reach 0.4 mm past the chip and there's only room for 0.05 mm (top and bottom rows) or 0.125 mm (sides). NXP calls its pattern a guideline. Expect small solder fillets, so ask for an X-ray or electrical check.
2. **Test the fit with bare boards.** The board leaves 0.3 mm all round in the model. The print is ±0.2 mm and a routed board edge ±0.2 mm (±0.1 mm as high precision), so the gap could shrink to almost nothing. Order bare panels first and try one in the printed top, with 0.6 mm wire through all four holes. Or measure the top: the cavity is **7.40 × 5.79 mm** in the model, the dot holes **2.00 mm** (inner pair) and **5.20 mm** (outer pair) apart.

## Ordering

`tools/export.sh` writes JLCPCB's three files to `build/panel/`: `gerbers.zip`, `bom.csv` and `cpl.csv`. The [panel](review/panel.png) is 70 × 70 mm with four boards, made by `tools/make_panel.py`. The same panel serves for bare and assembled orders. Each board hangs by one 5 mm tab on its flat bottom edge, close to the chip: **nip the tab with flush cutters, don't snap it**, then sand the edge flush.

## Contacts

Coordinates in mm, seen from the component side, +y up the bell. Seen from the gold-dot face, left and right swap.

| Rivet | Position | Signal |
|---|---|---|
| J1 | (−2.6, −1.65) | GND |
| J2 | (−1.0, 0) | VCC |
| J3 | (1.0, 0) | SCL |
| J4 | (2.6, −1.65) | SDA |

Finished holes are Ø0.70 mm. JLCPCB's tolerance is +0.13/−0.08 mm, so the smallest is 0.62 mm and the wire still passes.

## What it needs from the bridge

- A switched, current-limited supply: 3.3 V nominal, 1.62 to 3.6 V. It charges about 1.1 µF at switch-on.
- I2C pull-ups on that switched rail. The earring has none. NXP's evaluation board uses 3.3 kΩ.
- Series resistors on SDA and SCL, and GND making contact first.

## Parts

| Ref | Part | Note |
|---|---|---|
| U1 | SE050E2HQ1/Z01Z3Z | LCSC C5190917, from the build plan |
| C1 | 100 nF, 0201 | GRM033R61A104KE15D, LCSC C76934 |
| C2 | 1 µF, 0201 | GRM033R60J105MEA2D, LCSC C76930; height assumed 0.33 mm at most **(verify)** |
| D1, D2 | PESD5V0C1BSF | LCSC C477955. 5 V standoff, 0.2 pF, ±20 kV (IEC 61000-4-2) |
| J1–J4 | Ø0.6 mm 18k yellow gold wire | Soldered by hand after assembly |

## How the chip is wired

From Table 5 of NXP's SE050 datasheet. The pin order round the chip was checked against the pin figure for the same package in NXP's [SE051 datasheet](https://www.nxp.com/docs/en/data-sheet/SE051.pdf), and the pads against [SOT1969-1](https://www.nxp.com/docs/en/package-information/SOT1969-1.pdf):

| Pins | Connection | Datasheet |
|---|---|---|
| VIN, VCC, ENA | VCC | ENA goes to VCC when Deep Power-down isn't used |
| VOUT | Open | Not connected when Deep Power-down isn't used |
| LA, LB (contactless) | GND | VSS when unused |
| RST_N | GND | VCC or VSS when unused; it has no effect with I2C only |
| IO1, IO2, CLK | Open | Recommended when unused |
| Centre pad | GND | Not connected inside; ground is recommended |

## Results, 2026-12-25

ERC, DRC and the requirement checks pass with no warnings. In C-r4a's model:

| Gap | Measured | Needed |
|---|---|---|
| Board to titanium | 0.30 mm | 0.3 mm |
| Parts to the threadless end's disc | 0.38 mm | 0.3 mm |
| Rivets to titanium | 0.30 mm | 0.3 mm |

This is geometry only. Nothing has been built or powered.
