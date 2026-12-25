# Decision log

Add new entries at the bottom with the next free number. To reverse one, mark it **Superseded by E-xxx**.

| ID | Date | Decision | Why | Status |
|---|---|---|---|---|
| E-001 | 2026-12-25 | **The first board fits C-r4a**, the titanium top you had made, with wire rivets through the board. | You asked for it. Rounds 5 and 6 in pearl-mechanical explore a smaller board with gold slugs under the chip; that would be a new layout. | Decided |
| E-002 | 2026-12-25 | **Rivet signals (ER-02):** GND (−2.6, −1.65), VCC (−1.0, 0), SCL (1.0, 0), SDA (2.6, −1.65). | It routes without the signals or VCC crossing under the chip, and suits the jig, whose outer pins touch first (GND should). | Proposed; the jig design uses it |
| E-003 | 2026-12-25 | **Deep Power-down isn't used.** VIN, VCC and ENA are tied together and VOUT is open. | The bridge switches the earring's supply, so the chip never idles on power. It needs no extra parts. The cost: power cycling is the only reset. | Proposed |
| E-004 | 2026-12-25 | **0.6 mm board, two layers,** not the 0.5 mm the models assume. | JLCPCB offers 0.4 and 0.6 mm, not 0.5, and reviews anything thinner than 0.6 by hand. Board and parts come to 0.93 mm, inside the model's 1.0 mm. | Proposed |
| E-005 | 2026-12-25 | **ESD diodes on SDA and SCL, none on VCC (ER-15).** | They fit beside the chip in 0201 size. The 1.1 µF on VCC absorbs a discharge there. | Proposed |
| E-006 | 2026-12-25 | **The chip sits 0.05 mm higher** than ER-05's placeholder, at (0, −2.55), turned 90°. | It makes room for the lower row of pads to pass the chip's edge and stay 0.2 mm from the board's, and the rivet keep-out is still exactly 0.5 mm. The turn puts each used pin next to its rivet. | Proposed |
| E-007 | 2026-12-25 | **The chip's pads are shorter than NXP suggests:** 0.05 to 0.125 mm past the body, not 0.4 mm. | NXP's full pattern is 3.8 mm across and would run off the board's lower edge and into the rivet pads' clearance. The metal under the chip is fully covered. | Proposed; confirm with the assembler |
| E-008 | 2026-12-25 | **Order in two steps on one panel:** bare boards first as a fit test, then assembled ones. Four boards on 70 × 70 mm, each on one 5 mm bottom tab. | Bare boards settle the fit without calipers, and Phase 3 needs some anyway (ER-18). JLCPCB's Standard assembly needs 70 × 70 mm, its precise outline at least 50 × 50 mm, and its mouse-bite tabs at least 5 mm, which only fits the bottom edge. | Proposed |
| E-009 | 2026-12-25 | **Two boards for the bridge:** a USB bridge, and a small nest board with the pogo pins that plugs into it. | A smaller earring (Rounds 5 and 6) would change the pins and pocket, not the bridge. The cost is a pair of headers. | Proposed |
| E-010 | 2026-12-25 | **The earring's supply is a TPS2553** with a 110–150 mA limit and a 1 kΩ bleed. | BR-04 asks for a current-limited switch. It also reports faults, which a misplaced earring could cause. It has no built-in discharge, hence the bleed: the earring only resets when its supply empties. | Proposed |
| E-011 | 2026-12-25 | **A green and a yellow LED,** not the RGB LED in the overall plan. | Simpler: two states are enough, ready and "press the button". | Proposed |
| E-012 | 2026-12-25 | **A Qwiic socket on the nest board.** | An earring can be tested from a Nucleo or Raspberry Pi before the bridge is built. | Proposed |
