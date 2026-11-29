# YUXI Encoder documentation — figures

All schematics and supporting images for the YUXI Encoder GitBook.

```
figures/
  tex/        LaTeX sources (one standalone .tex per figure) + yuxi-style.tex (shared colours/styles)
  render/     raster fill layers (*_fill.png) used by the 3D figures (generated)
  src/        Python generators (geometry -> TikZ). Re-run to regenerate tex/ and render/
  out/pdf/    compiled vector PDFs
  out/png/    200 dpi PNGs (use these in GitBook)
  out/svg/    SVG exports
images/printing/   slicer screenshots copied from the YUXI Odometry hardware repo
```

## How the 3D figures are made
`src/yxr.py` is a small hidden-surface renderer. It reads the encoder STLs from the
YUXI Odometry hardware repository (exact geometry) and generates purchased parts
(DIN 562 nuts, DIN 965 / ISO 7380-2 screws, MR106ZZ bearings, AS5600 breakout, XH
connector, wires) from their standard dimensions, placed at the positions of the
STEP assembly `Full sensor assembly.step`. Each figure becomes a TikZ picture:
a shaded fill layer (PNG) plus vector outlines and vector annotations.

## Rebuild
Requirements: TeX Live with `xelatex`, TikZ, pgfplots; the Inter font; Python 3 with
numpy, scipy, pillow, opencv.

```bash
cd figures/src
python3 fig_icons_bom.py   # component icons + BOM plate
python3 fig_overview.py    # hero, exploded view, cutaway
python3 fig_2d.py          # AS5600 diagrams, signal chain, steps E1–E2, MCU pinout, applications (2D)
python3 fig_print.py       # print plate + pause figures
python3 fig_asm.py         # assembly steps E3, M1–M8
python3 fig_spec_app.py    # odometry pod, dimensions, max-rpm chart
cd .. && ./build.sh        # compile everything -> out/pdf, out/png, out/svg
```
`./build.sh name1 name2` rebuilds selected figures only. The STL path is set in
`src/parts.py` (`REPO`).

## Figure index

| Section | Figure | Content |
|---|---|---|
| 1 Overview | `ov_hero` | assembled encoder with cable and XH plug, main parts labelled |
| | `ov_exploded` | complete exploded view, 11 numbered parts |
| | `ov_cutaway` | section through both axes: magnet over AS5600, 2.3 mm air gap, gears, bearings |
| | `ov_signal_chain` | wheel → 24 T → 12 T + magnet → AS5600 → ADC → distance |
| 2 Bill of materials | `bom_plate` | all purchased parts at true relative scale with quantities |
| | `icon_*` | single-part icons (purchased and printed) for BOM tables |
| 3 AS5600 | `as_chip_pinout` | SOIC-8 pinout, pins used by the encoder highlighted |
| | `as_breakout_top` | breakout board top view with dimensions and pad names |
| | `as_magnet_principle` | diametric magnet over the Hall array, air gap |
| | `as_output_curve` | analog OUT vs wheel angle (2 magnet turns per wheel turn) |
| | `as_block_diagram` | simplified internal signal path |
| 4 Printing guide | `pr_plate` | all printed parts in print orientation |
| | `pr_pause_lower` | pause 9.15 mm / L91 — 4 square nuts |
| | `pr_pause_gear24` | pause 5.95 mm / L59 — 1 square nut |
| | `pr_pause_gear12_magnet` | pause 3.35 mm / L33 — magnet |
| | `pr_pause_gear12_bearing` | pause 9.35 mm / L93 — bearing |
| | `images/printing/*.png` | slicer screenshots from the hardware repo |
| 5 Assembly — electronics | `asm_e1_remove_r4` | remove R4 |
| | `asm_e2_dir_gnd` | DIR → GND jumper (bottom view) |
| | `asm_e3_wires` | solder VCC / OUT / GND wires |
| | `asm_mcu_pinout` | general pinout to a microcontroller + wiring rules 1–4 |
| 5 Assembly — mechanical | `asm_m1_pcb_nuts` | 4 square nuts into the underside pockets |
| | `asm_m2_pcb` | board + 4× M3×12, bare wires through the floor window |
| | `asm_m3_connector` | crimp contacts into the XH housing below the housing, multimeter check |
| | `asm_m4_axle` | lower axle bearing + 24 T gear |
| | `asm_m5_gear12` | 12 T gear + upper axle bearing into the upper part (turned over) |
| | `asm_m6_spacers` | spacer 1 + 2× spacer 2 |
| | `asm_m7_upper` | upper part with gear + bearing onto the lower part, 4× M3×20 |
| | `asm_m8_done` | 6 mm axle through both bearings + gear, M3 set screw, check |
| 6 Applications | `app_pod` | encoder inside the odometry pod (repo pod assembly) |
| | `app_robot_layout` | X and Y pods on a robot, Pinpoint computer |
| | `app_wiring` | two encoders to the Pinpoint computer (3V3 / ADC X / ADC Y / GND) |
| 7 Specifications | `spec_dimensions` | top / front / right views with main dimensions |
| | `spec_max_rpm` | max. wheel speed without skipping vs. reading interval |

## Assumptions to confirm
- Breakout pad order drawn as VCC–OUT–GND–DIR / SCL–SDA–GPO (most common layout); the figures say to follow the silkscreen.
- R4 is shown in a magnifier only — its position differs between suppliers.
- Hex key for ISO 7380 M3 button heads is 2 mm (standard); the odometry README lists a 1.5 mm key.
