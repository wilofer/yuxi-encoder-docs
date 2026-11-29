---
description: "Build order and what to have ready before you start assembling the encoder."
icon: screwdriver-wrench
---

# Assembly guide

Assembly has two parts. First you prepare and wire the **AS5600 breakout** (soldering). Then you build the **housing** around it (screwdriver only). The order is **solder → fix → crimp**: the bare wires pass through the floor of the lower part, the board is screwed in, and only then does the XH connector go on. The connector housing doesn't fit through the floor window.

<figure><img src="../.gitbook/assets/ov_exploded.png" alt="Exploded view of the YUXI Encoder"><figcaption><p>Everything that goes into one encoder.</p></figcaption></figure>

## Before you start

{% hint style="success" %}
**Printed parts ready?** The [printing pauses](../printing-guide.md) should already have captured the four square nuts in the lower part, the nut in the 24-tooth gear, and the magnet and bearing in the 12-tooth gear. Remove the support ring from the 12-tooth gear.
{% endhint %}

Have the parts from the [Bill of materials](../bill-of-materials.md) laid out:

| Electronics | Mechanics |
| --- | --- |
| AS5600 breakout | 4 × M3 square nut (for the PCB screws) |
| 3 wires, 10–30 cm (red, yellow, black) | 4 × M3 × 12 button-head screw |
| XH 3-pin female housing + 3 contacts | 2 × MR106ZZ bearing (the third is already in the magnet gear) |
| Heat-shrink tubing | 4 × M3 × 20 countersunk screw |
| | 1 × M3 set screw, 5–6 mm + the 6 mm wheel axle |
| | Printed parts: lower, upper, spacers, both gears |

## The two parts

<table data-view="cards"><thead><tr><th></th><th></th><th data-hidden data-card-cover data-type="files"></th><th data-hidden data-card-target data-type="content-ref"></th></tr></thead><tbody><tr><td><strong>1 · Electronics</strong></td><td>Remove R4, tie DIR to GND, solder three wires. Steps E1–E3, plus wiring to a microcontroller.</td><td><a href="../.gitbook/assets/cover-electronics.png">cover-electronics.png</a></td><td><a href="electronics.md">electronics.md</a></td></tr><tr><td><strong>2 · Mechanical</strong></td><td>Board, XH connector, gears and bearings, spacers, upper part and the axle. Steps M1–M8.</td><td><a href="../.gitbook/assets/cover-mechanical.png">cover-mechanical.png</a></td><td><a href="mechanical.md">mechanical.md</a></td></tr></tbody></table>

## How to read the drawings

* **Full colour** — parts you add in this step.
* **Pale** — parts already assembled in earlier steps.
* **Orange arrows** — where a part goes. **Dashed orange lines** — the axis it slides along.
* The **"You need"** box at the top left lists the parts for that step.
