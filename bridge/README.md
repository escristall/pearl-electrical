# Bridge board and nest board

The USB side of Pearl. The earring clicks face down into a printed nest (pearl-mechanical, [`concepts/dock`](https://github.com/escristall/pearl-mechanical/blob/claude/project-thread-6bpotc/concepts/dock/README.md), D-021), onto four spring pins on the **nest board**, which plugs into the **bridge board**.

**Status: draft A, schematics only.** Both pass KiCad's electrical rules check with no violations. There is no layout yet and nothing has been built.

- Bridge: [schematic](review/schematic.pdf)
- Nest: [schematic](../nest/review/schematic.pdf)

Check and export both with `tools/export_bridge.sh`.

## Bridge

| Block | Part | Notes |
|---|---|---|
| USB-C | 16-pin receptacle, 5.1 kΩ on each CC, USBLC6-2SC6 | USB 2.0 full speed |
| 3.3 V | AP2112K-3.3 | |
| Processor | STM32U575CIU6, 48-pin | No crystal: USB runs from the internal 48 MHz clock |
| Earring power | TPS2553, limit 110–150 mA (R7, 210 kΩ) | Off by default (R6). R9 empties the rail in a few milliseconds: power cycling is the earring's only reset (E-003) |
| I2C | 3.3 kΩ pull-ups on the switched rail, 47 Ω in series | BR-04. SCL on PB6, SDA on PB7 (I2C1) |
| People | One button (user presence), a green and a yellow LED | |
| Debug | Tag-Connect TC2030-NL | BOOT0 on a test pad |

**For the firmware:** keep PB6 and PB7 high-impedance while EAR_EN is low, or they power the earring through its ESD diodes. EAR_SENSE (PA4) reads the switched rail, to confirm it has emptied.

## Nest

Four Mill-Max 0906 pins, a TPD4E05U06 on SCL, SDA and VCC next to them (CB-04), two 2×3 1.27 mm headers down to the bridge, and a Qwiic socket. The Qwiic socket lets a Nucleo or Raspberry Pi talk to an earring **before the bridge exists**; that board must supply 3.3 V and the pull-ups. Don't use it while the nest is plugged into the bridge.

Pins, looking down at them with the bell's top away from you, from the piercing axis in mm: GND (−2.60, 0.21), VCC (−1.00, 1.86), SCL (1.00, 1.86), SDA (2.60, 0.21).

## Open, before ordering

- **Fit test** of the printed nest with a real C-r4a. It sets the nest board's outline and pin positions.
- **Pin lengths:** one 0906 length for three pins, and GND 0.3–0.5 mm taller (CB-02).
- **Header pair:** a real 1.27 mm header and socket, and their stacked height. The pins' solder tails need room underneath. In layout, check pin 1 meets pin 1 with the header on the nest's underside.
- **Stock and price** of every part. LCSC numbers are filled in only for U2, U3 and U4 here and U1 on the nest.
- **Datasheet check** of the STM32's capacitor values (**verify**; they come from ST's and third-party guides, not the datasheet) and the TPS2553's behaviour into the earring's 1.1 µF.
